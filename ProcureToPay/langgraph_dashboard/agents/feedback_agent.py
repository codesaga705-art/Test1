# langgraph_dashboard/agents/feedback_agent.py
import asyncio
from httpx import HTTPStatusError
from langchain_core.messages import AIMessage
from langgraph_dashboard import prompts
import llm_calling

MAX_FEEDBACK_ATTEMPTS = 3  # max times user can give feedback


async def feedback_node(state):
    """
    Process user feedback from the state.
    If no feedback provided yet, mark as satisfied to end the workflow.
    If feedback exists, interpret it with LLM.
    """
    
    # Get user feedback from state
    user_input = state.user_feedback
    
    # If no feedback provided (first run), mark as not satisfied but allow completion
    # This prevents infinite loops on initial analysis
    if not user_input:
        return {
            "user_feedback": None,
            "satisfied": True,  # End workflow after first analysis
            "messages": [
                AIMessage(content="Initial analysis complete. Awaiting user feedback.")
            ]
        }
    
    # Check feedback attempt limit
    if state.feedback_count >= MAX_FEEDBACK_ATTEMPTS:
        return {
            "user_feedback": user_input,
            "satisfied": True,  # Force end to prevent infinite loop
            "messages": [
                AIMessage(content="[SYSTEM] Maximum feedback attempts reached.")
            ]
        }
    
    # Process the feedback with LLM
    prompt = prompts.feedback_prompt.format(user_input=user_input)
    llm = llm_calling.get_llm()

    attempt = 0
    satisfied = False
    intent_text = ""
    
    while attempt < 3:
        try:
            response = await llm.ainvoke([{"role": "user", "content": prompt}])
            intent_text = response.content.strip()
            first_line = intent_text.splitlines()[0] if intent_text else ""
            satisfied = "True" in first_line
            break
        except HTTPStatusError as e:
            if e.response.status_code == 429:  # Rate limit
                attempt += 1
                wait_time = 2 ** attempt  # exponential backoff
                await asyncio.sleep(wait_time)
            else:
                raise
        except Exception as e:
            intent_text = f"[ERROR] LLM call failed: {e}"
            satisfied = False
            break

    return {
        "user_feedback": user_input,
        "satisfied": satisfied,
        "feedback_count": state.feedback_count + 1,
        "messages": [
            AIMessage(content=f"User Feedback Interpretation:\n{intent_text}")
        ]
    }