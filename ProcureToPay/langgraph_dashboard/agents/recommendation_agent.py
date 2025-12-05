# langgraph_dashboard/agents/recommendation_agent.py
from langgraph_dashboard import prompts
import llm_calling
from langchain_core.messages import AIMessage


async def recommendation_node(state):
    """
    Generate recommendations based on root cause, forecast, and anomalies.
    If user feedback exists, incorporate it into the recommendations.
    """
    root_cause = state.root_cause
    forecast = state.forecast
    anomalies = state.anomalies
    user_feedback = state.user_feedback
    
    # Base prompt
    prompt = prompts.recommendation_prompt.format(
        root_cause=root_cause,
        forecast=forecast,
        anomalies=anomalies
    )
    
    # If user provided feedback, add it to the prompt
    if user_feedback:
        prompt += f"\n\n---\nUSER FEEDBACK/REQUEST:\n{user_feedback}\n\nPlease address the user's specific request or concern in your recommendations."

    llm = llm_calling.get_llm()

    response = await llm.ainvoke([
        {"role": "user", "content": prompt}
    ])

    final_recos = response.content.strip()

    return {
        "recommendations": final_recos,
        "messages": [
            AIMessage(content=f"Recommendations:\n{final_recos}")
        ]
    }