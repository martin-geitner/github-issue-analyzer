import json
import os

import requests

from github_issue_analyzer.schemas import IssueCategory, IssueResponse, Priority

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

FEW_SHOT_EXAMPLES = """
Example 1:
Issue: The application crashes with a 500 error when a user uploads a file larger than 10 MB.
Answer: {"category": "bug", "priority": "high", "summary": "Application crashes for files larger than 10 MB", "confidence": 0.95}

Example 2:
Issue: Add an option to export the issue report as a CSV file.
Answer: {"category": "feature", "priority": "medium", "summary": "Add CSV export for issue reports", "confidence": 0.98}

Example 3:
Issue: How can I configure the service to use a different Ollama model?
Answer: {"category": "question", "priority": "low", "summary": "Configure a different Ollama model", "confidence": 0.97}
""".strip()
# No example for category "other" to avoid biasing the model towards that category.

REASONING_INSTRUCTIONS = """
Analyze the issue in the following order before producing the final answer:
1. Identify the issue's primary intent and the concrete user impact.
2. Extract evidence from the issue that supports the classification.
3. Select the most appropriate category and priority based on that evidence.
4. Write a concise summary and assign a confidence between 0 and 1.
Use this reasoning internally. Do not output the analysis or any additional fields.
Return only the final JSON object that matches the schema.
""".strip()


def analyze_issue(text: str) -> IssueResponse:
    """Analyzes a GitHub issue and extracts structured data using LLM.

    Sends the issue text to Ollama (Mistral) and extracts category,
    priority, summary, and confidence score.

    :param text: GitHub issue text to analyze
    :type text: str
    :return: Structured issue data (category, priority, summary, confidence)
    :rtype: IssueResponse
    :raises requests.exceptions.RequestException: On API request errors
    :raises json.JSONDecodeError: On invalid JSON response

    """

    schema = IssueResponse.model_json_schema()

    category_values = ", ".join(item.value for item in IssueCategory)
    priority_values = ", ".join(item.value for item in Priority)

    system_prompt = (
        "You are a professional software-architect and classify GitHub issues. "
        "Return only data that matches the provided JSON schema. "
        "Reason step by step internally, but do not reveal your chain of thought."
    )

    user_prompt = f"""
Classify and summarize this GitHub issue.

Rules:
- Category must be one of: {category_values}
- Priority must be one of: {priority_values}
- Summary must be short and specific
- Confidence must be between 0 and 1
- Only valid return format is JSON

Reasoning process:
{REASONING_INSTRUCTIONS}

Here are examples of the expected classification style:
{FEW_SHOT_EXAMPLES}

Issue:
{text}
""".strip()

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "mistral",
            "system": system_prompt,
            "prompt": user_prompt,
            "format": schema,
            "stream": False,
            "options": {"temperature": 0.1},
        },
        timeout=120,
    )
    response.raise_for_status()

    payload = response.json()
    raw_output = payload["response"]

    data = json.loads(raw_output)
    return IssueResponse.model_validate(data)