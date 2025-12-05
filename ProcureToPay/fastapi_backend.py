from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import json
from datetime import datetime
import traceback

app = FastAPI(title="P2P Root Cause Analysis API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import the LangGraph workflow
try:
    from langgraph_dashboard.langgraph import compiled_workflow, P2PState
    print("✅ Successfully imported compiled_workflow and P2PState")
except ImportError as e:
    compiled_workflow = None
    print(f"❌ Could not import compiled_workflow: {e}")
    traceback.print_exc()


# Request/Response Models
class AnalysisRequest(BaseModel):
    invoice_number: Optional[str] = None
    po_number: Optional[str] = None
    vendor_id: Optional[str] = None
    user_feedback: Optional[str] = None


class AnalysisResponse(BaseModel):
    status: str
    data: Dict[str, Any]
    messages: list
    timestamp: str


class FeedbackRequest(BaseModel):
    session_id: str
    feedback: str


# In-memory session storage (use Redis in production)
sessions = {}


@app.get("/")
async def root():
    return {
        "message": "P2P Root Cause Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "POST /api/analyze": "Start new analysis",
            "POST /api/feedback": "Submit user feedback",
            "GET /api/session/{session_id}": "Get session state",
            "GET /api/health": "Health check"
        }
    }


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "workflow_loaded": compiled_workflow is not None
    }


@app.post("/api/analyze", response_model=AnalysisResponse)
async def start_analysis(request: AnalysisRequest):
    try:
        if compiled_workflow is None:
            raise HTTPException(
                status_code=500, 
                detail="Workflow not loaded. Check that langgraph_dashboard package is properly installed."
            )
        
        session_id = f"session_{datetime.now().timestamp()}"
        
        print(f"\n{'='*70}")
        print(f"Starting analysis for session: {session_id}")
        print(f"Request: {request}")
        print(f"{'='*70}\n")
        
        initial_state = {
            "invoice_id": request.invoice_number or "AUTO_GEN",
            "po_data": None,
            "gr_data": None,
            "invoice_data": None,
            "historical_data": None,
            "anomalies": None,
            "anomalies_summary": "",
            "root_cause": None,
            "forecast": None,
            "recommendations": None,
            "user_feedback": None,
            "satisfied": False,
            "feedback_count": 0,
            "messages": []
        }
        
        config = {"configurable": {"thread_id": session_id}}
        
        # Execute workflow - collect all intermediate states
        final_state = None
        step_count = 0
        
        try:
            print("Starting workflow execution...")
            async for state_update in compiled_workflow.astream(initial_state, config):
                step_count += 1
                node_name = list(state_update.keys())[0] if state_update else "unknown"
                print(f"Step {step_count}: Node '{node_name}' completed")
                
                # FIXED: Store the node's output, not the wrapper
                node_output = state_update.get(node_name, {})
                
                # Merge this update into final_state
                if final_state is None:
                    final_state = dict(initial_state)
                
                # Update final_state with new values from this node
                final_state.update(node_output)
                
                print(f"  Updated keys: {list(node_output.keys())}")
                
        except Exception as workflow_error:
            print(f"\n❌ Workflow execution failed at step {step_count}")
            print(f"Error type: {type(workflow_error).__name__}")
            print(f"Error message: {str(workflow_error)}")
            print("\nFull traceback:")
            traceback.print_exc()
            
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "Workflow execution failed",
                    "step": step_count,
                    "error_type": type(workflow_error).__name__,
                    "error_message": str(workflow_error),
                    "traceback": traceback.format_exc()
                }
            )
        
        if final_state is None:
            raise HTTPException(
                status_code=500,
                detail="Workflow did not produce any state"
            )
        
        print(f"\n✅ Workflow completed successfully after {step_count} steps")
        print(f"Final state keys: {list(final_state.keys())}")
        print(f"\nFinal state summary:")
        print(f"  - Anomalies: {len(final_state.get('anomalies', []))} detected")
        print(f"  - Root cause: {bool(final_state.get('root_cause'))}")
        print(f"  - Forecast: {bool(final_state.get('forecast'))}")
        print(f"  - Recommendations: {bool(final_state.get('recommendations'))}")
        
        # Store session
        sessions[session_id] = {
            "state": final_state,
            "created_at": datetime.now().isoformat()
        }
        
        # Prepare response
        return AnalysisResponse(
            status="completed",
            data={
                "session_id": session_id,
                "anomalies": final_state.get("anomalies", []),
                "anomalies_summary": final_state.get("anomalies_summary", ""),
                "root_cause": final_state.get("root_cause", ""),
                "forecast": final_state.get("forecast", ""),
                "recommendations": final_state.get("recommendations", "")
            },
            messages=[str(m) for m in final_state.get("messages", [])],
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"\n❌ Unexpected error in start_analysis:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        traceback.print_exc()
        
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Analysis failed",
                "error_type": type(e).__name__,
                "error_message": str(e),
                "traceback": traceback.format_exc()
            }
        )


@app.post("/api/feedback")
async def submit_feedback(request: FeedbackRequest):
    """
    Submit user feedback and re-run analysis with the feedback incorporated
    """
    try:
        if request.session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        print(f"\n{'='*70}")
        print(f"Processing feedback for session: {request.session_id}")
        print(f"Feedback: {request.feedback}")
        print(f"{'='*70}\n")
        
        session = sessions[request.session_id]
        current_state = session["state"]
        
        # Add feedback to state and mark as not satisfied to trigger re-analysis
        current_state["user_feedback"] = request.feedback
        current_state["satisfied"] = False
        
        # Re-run workflow with feedback
        config = {"configurable": {"thread_id": request.session_id}}
        
        final_state = None
        step_count = 0
        
        print("Re-running workflow with user feedback...")
        async for state_update in compiled_workflow.astream(current_state, config):
            step_count += 1
            node_name = list(state_update.keys())[0]
            node_output = state_update.get(node_name, {})
            
            print(f"Step {step_count}: Node '{node_name}' completed")
            
            if final_state is None:
                final_state = dict(current_state)
            final_state.update(node_output)
        
        print(f"\n✅ Feedback processing completed after {step_count} steps")
        print(f"Satisfied: {final_state.get('satisfied', False)}")
        print(f"Feedback count: {final_state.get('feedback_count', 0)}")
        
        # Update session
        sessions[request.session_id]["state"] = final_state
        
        return {
            "status": "processed",
            "satisfied": final_state.get("satisfied", False),
            "data": {
                "anomalies": final_state.get("anomalies", []),
                "anomalies_summary": final_state.get("anomalies_summary", ""),
                "root_cause": final_state.get("root_cause", ""),
                "forecast": final_state.get("forecast", ""),
                "recommendations": final_state.get("recommendations", "")
            },
            "messages": [str(m) for m in final_state.get("messages", [])],
            "feedback_count": final_state.get("feedback_count", 0)
        }
        
    except Exception as e:
        print(f"❌ Feedback processing error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Feedback processing failed: {str(e)}")

@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    """
    Retrieve session state
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    state = session["state"]
    
    return {
        "session_id": session_id,
        "created_at": session["created_at"],
        "state": {
            "anomalies": state.get("anomalies"),
            "anomalies_summary": state.get("anomalies_summary"),
            "root_cause": state.get("root_cause"),
            "forecast": state.get("forecast"),
            "recommendations": state.get("recommendations"),
            "satisfied": state.get("satisfied"),
            "feedback_count": state.get("feedback_count", 0)
        }
    }


@app.get("/api/sessions")
async def list_sessions():
    """
    List all active sessions
    """
    return {
        "total_sessions": len(sessions),
        "sessions": [
            {
                "session_id": sid,
                "created_at": data["created_at"],
                "satisfied": data["state"].get("satisfied", False)
            }
            for sid, data in sessions.items()
        ]
    }


@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a session
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del sessions[session_id]
    return {"status": "deleted", "session_id": session_id}


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*70)
    print("Starting P2P Root Cause Analysis API")
    print("="*70 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)