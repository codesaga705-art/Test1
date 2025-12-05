from langgraph_dashboard import prompts
from langchain_core.messages import AIMessage
import llm_calling
from ..const import mcp_run_ml_tools_server_url
from ..get_mcp_tools import get_data_fetch_tools


async def anomaly_node(state):
    mcp_url = mcp_run_ml_tools_server_url
    tools = await get_data_fetch_tools(mcp_url)

    tool_to_invoke = None
    for tool in tools:
        if tool.name == "run_anomalies_detection":
            tool_to_invoke = tool
            break

    if not tool_to_invoke:
        return {
            "anomalies": [],
            "anomalies_summary": "No anomaly detection tool found",
            "messages": [AIMessage(content="Error: Anomaly detection tool not available")]
        }

    # Ensure data is dict, not None
    po_data = state.po_data if state.po_data else {}
    gr_data = state.gr_data if state.gr_data else {}
    invoice_data = state.invoice_data if state.invoice_data else {}
    historical_data = state.historical_data if state.historical_data else {}

    # Check if we have actual data
    if not invoice_data:
        return {
            "anomalies": [{
                "type": "no_data",
                "severity": "info",
                "description": "No invoice data available for analysis"
            }],
            "anomalies_summary": "No invoice data found for the specified invoice ID",
            "messages": [AIMessage(content="No invoice data available for analysis")]
        }

    try:
        # Pass the data as a dict
        anomalies = await tool_to_invoke.ainvoke({
            "po_data": po_data,
            "gr_data": gr_data,
            "invoice_data": invoice_data,
            "historical_data": historical_data
        })
        
        # Handle string response (convert to list if needed)
        if isinstance(anomalies, str):
            try:
                import json
                anomalies = json.loads(anomalies)
            except:
                anomalies = [{
                    "type": "parse_error",
                    "severity": "low",
                    "description": str(anomalies)
                }]
        
        # Ensure anomalies is a list
        if not isinstance(anomalies, list):
            anomalies = [anomalies]
            
    except Exception as e:
        print(f"Error in anomaly detection: {e}")
        anomalies = [{
            "type": "detection_error",
            "severity": "medium",
            "description": f"Anomaly detection failed: {str(e)}"
        }]

    # Generate summary using LLM
    prompt = prompts.anomaly_summary_prompt.format(
        anomalies=anomalies
    )

    try:
        llm = llm_calling.get_llm()
        response = await llm.ainvoke([
            {"role": "user", "content": prompt}
        ])
        summary = response.content.strip()
    except Exception as e:
        print(f"Error generating summary: {e}")
        summary = f"Found {len(anomalies)} anomalies. LLM summary generation failed: {str(e)}"
    
    return {
        "anomalies": anomalies,
        "anomalies_summary": summary,
        "messages": [
            AIMessage(content=f"Anomalies Summary:\n{summary}")
        ]
    }