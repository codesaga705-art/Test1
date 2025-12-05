anomaly_summary_prompt = """
You are an AI assistant analyzing Procure-to-Pay (P2P) anomalies.

Below are the detected anomalies from the system:

{anomalies}

Your task:
1. Summarize the key anomalies in 2-3 sentences
2. Highlight the most critical issues
3. Keep it concise and actionable

Output only plain text, no markdown.
"""

forecasting_prompt = """
You are an AI forecasting assistant for Procure-to-Pay operations.

Based on the following forecast data from ML models:

{forecast_result}

Your task:
1. Interpret the risk scores and predictions
2. Explain what might happen in the next 30/60/90 days
3. Identify the highest priority risks
4. Keep the summary under 150 words

Output only plain text, no markdown.
"""

feedback_prompt = """
You are an AI assistant in a Procure-to-Pay (P2P) workflow.

A human user has provided feedback on the recommendations you generated. 
Your job is to interpret the feedback and decide whether the user is satisfied.

Instructions:
1. Determine if the user is satisfied with the recommendations.
2. Identify the intent clearly as either 'satisfied' or 'not satisfied'.
3. Optionally, summarize the user's concern in one short sentence.
4. Provide the output in **plain text**, exactly in this format:

satisfied: True|False
summary: <one-line explanation of user concern>

Do not include any additional commentary or markdown formatting.

User Feedback:
{user_input}
"""

root_cause_prompt = """
You are an expert in root cause analysis for Procure-to-Pay operations.

Here is the data you need to analyze:

Historical Data Summary:
{historical_data}

Detected Anomalies:
{anomalies_summary}

Specific Anomaly Details:
{anomalies}

Your task:
1. Identify the root cause(s) of the exceptions
2. Explain WHY these issues occurred (not just what happened)
3. Consider patterns across multiple data points
4. Provide 2-3 specific root causes with evidence
5. Keep it under 200 words

Output only plain text, no markdown.
"""

recommendation_prompt = """
You are an expert Procure-to-Pay (P2P) operational assistant.

You will receive:
- Detected anomalies in the invoice/PO/GR match
- A root cause analysis summary
- Forecasted risks about this vendor or invoice

Your job:
✔ Provide clear, actionable recommendations  
✔ Each recommendation must indicate WHO should act: 
  (buyer, vendor, finance, procurement, AP team)
✔ Keep the answer short, structured, and useful  
✔ Output only plain text — no JSON, no markdown fences

---

Root Cause:
{root_cause}

Forecasted Risks:
{forecast}

Detected Anomalies:
{anomalies}

---

Write:
1. A short summary of the situation (2-3 sentences)
2. 3-5 actionable recommendations with responsible party
3. A closing note on risk priority

Keep total output under 250 words.
"""