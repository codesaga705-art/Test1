from langgraph_dashboard import prompts
# from langgraph_dashboard.langgraph import P2PState
import llm_calling
from langchain_core.messages import AIMessage
from ..const import mcp_run_ml_tools_server_url
from ..get_mcp_tools import get_data_fetch_tools


async def forecast_node(state):
    mcp_url = mcp_run_ml_tools_server_url
    tools = await get_data_fetch_tools(mcp_url)
    
    tool_to_invoke = None
    for tool in tools:
        if tool.name == "run_risk_forecasting":
            tool_to_invoke = tool
            break

    if not tool_to_invoke:
        return {
            "forecast": "No forecasting tool available",
            "messages": [AIMessage(content="Error: Forecasting tool not available")]
        }

    forecast_result = await tool_to_invoke.ainvoke({
        "root_cause": state.root_cause,
        "anomalies": state.anomalies,
        "historical_data": state.historical_data
    })

    prompt = prompts.forecasting_prompt.format(
        forecast_result=forecast_result
    )

    llm = llm_calling.get_llm()

    response = await llm.ainvoke([
        {"role": "user", "content": prompt}
    ])
    
    forecast_summary = response.content.strip()

    return {
        "forecast": forecast_summary,
        "messages": [
            AIMessage(content=f"Forecast Summary:\n{forecast_summary}")
        ]
    }