# src/app/langgraph_mcp_llm.py
from typing import Annotated, Optional, Dict, List
from langgraph_dashboard.agents.anomaly_detection_agent import anomaly_node
from langgraph_dashboard.agents.feedback_agent import feedback_node
from langgraph_dashboard.agents.forecasting_agent import forecast_node
from langgraph_dashboard.agents.ingestion_agent import ingestion_node
from langgraph_dashboard.agents.recommendation_agent import recommendation_node
from langgraph_dashboard.agents.root_cause_agent import root_cause_agent_node
from pydantic import BaseModel
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import MemorySaver

# REMOVED: These imports don't exist and cause failures
# from mcp import fetch_po, fetch_gr, fetch_invoice, detect_anomalies, root_cause_analysis, forecast_risk, generate_recommendations
# from llm_client import llm_run

# --------------------
# Global State
# --------------------
class P2PState(BaseModel):
    invoice_id: str
    po_data: Optional[Dict] = None
    gr_data: Optional[Dict] = None
    invoice_data: Optional[Dict] = None
    historical_data: Optional[Dict] = None
    anomalies: Optional[List[Dict]] = None
    anomalies_summary: str = ""
    # FIXED: Changed from Optional[Dict] to Optional[str]
    root_cause: Optional[str] = None
    
    # FIXED: Changed from Optional[Dict] to Optional[str]
    forecast: Optional[str] = None
    
    # FIXED: Changed from Optional[List[str]] to Optional[str]
    recommendations: Optional[str] = None
    
    user_feedback: Optional[str] = None
    satisfied: bool = False
    feedback_count: int = 0
    messages: Annotated[list[AnyMessage], add_messages] = []


# --------------------
# Build LangGraph Workflow
# --------------------
workflow = StateGraph(P2PState)

workflow.add_node("ingest", ingestion_node)
workflow.add_node("anomaly", anomaly_node)
workflow.add_node("rca", root_cause_agent_node)
workflow.add_node("forecast", forecast_node)
workflow.add_node("recommend", recommendation_node)
workflow.add_node("feedback", feedback_node)

workflow.set_entry_point("ingest")
workflow.add_edge("ingest", "anomaly")
workflow.add_edge("anomaly", "rca")
workflow.add_edge("rca", "forecast")
workflow.add_edge("forecast", "recommend")
workflow.add_edge("recommend", "feedback")

workflow.add_conditional_edges(
    "feedback",
    lambda state: "end" if state.satisfied else "ingest",
    {"end": END, "ingest": "ingest"}
)

memory = MemorySaver()

compiled_workflow = workflow.compile(checkpointer=memory)