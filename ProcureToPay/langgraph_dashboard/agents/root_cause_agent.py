from langgraph_dashboard import prompts
# from langgraph_dashboard.langgraph import P2PState
import llm_calling
from langchain_core.messages import AIMessage


async def root_cause_agent_node(state):
    # LLM interprets anomalies + data
    historical_data = state.historical_data
    anomalies_summary = state.anomalies_summary
    anomalies = state.anomalies

    prompt = prompts.root_cause_prompt.format(
        historical_data=historical_data,
        anomalies_summary=anomalies_summary,
        anomalies=anomalies
    )

    llm = llm_calling.get_llm()

    response = await llm.ainvoke([
        {"role": "user", "content": prompt}
    ])

    rca_result = response.content.strip()

    return {
        "root_cause": rca_result,
        "messages": [
            AIMessage(content=f"Root Cause Analysis:\n{rca_result}")
        ]
    }