import json
import os
import re
from typing import Dict, List, Optional
import requests

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

def get_api_key() -> str:
    """Get DeepSeek API key from environment."""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        raise ValueError("DEEPSEEK_API_KEY environment variable not set")
    return key

def generate_questions(
    subject: str,
    topic: str,
    difficulty: str,
    language: str,
    output_format: str,
    system_prompt_base: str,
    question_count: int = 5,
    file_content: Optional[str] = None
) -> Dict:
    """Generate questions using DeepSeek API."""

    combined_prompt = topic
    if file_content:
        combined_prompt += f"\n\n--- Reference Material ---\n{file_content}"

    system_prompt = f"""{system_prompt_base}

Additional constraints:
- Difficulty level: {difficulty}
- Language: {language}
- Output format: {output_format}
- Generate exactly {question_count} questions

Return ONLY valid JSON with this structure:
{{
  "questions": [
    {{
      "question": "question text",
      "answer": "answer text",
      "explanation": "detailed explanation"
    }}
  ]
}}

Never include HTML, markdown code blocks, or any text outside the JSON object."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": combined_prompt}
    ]

    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {get_api_key()}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 4000
            },
            timeout=30
        )
        response.raise_for_status()

        result = response.json()
        content = result["choices"][0]["message"]["content"]

        # Extract JSON from response, handling potential markdown code blocks
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            json_str = json_match.group()
            parsed = json.loads(json_str)
            return parsed
        else:
            raise ValueError("No JSON found in response")

    except requests.RequestException as e:
        raise Exception(f"API request failed: {str(e)}")
    except json.JSONDecodeError as e:
        raise Exception(f"Invalid JSON in API response: {str(e)}")

def get_followup_response(
    question: str,
    answer: str,
    explanation: str,
    user_message: str,
    conversation_history: List[Dict]
) -> str:
    """Get AI response for follow-up question about a specific question."""

    system_prompt = f"""You are a patient tutor helping a student understand a specific question.

The student is working on this question:
{question}

The official answer is:
{answer}

The explanation provided was:
{explanation}

Help the student by answering their follow-up questions clearly and pedagogically. Be concise but thorough."""

    messages = [{"role": "system", "content": system_prompt}]

    # Add conversation history
    for msg in conversation_history:
        messages.append(msg)

    # Add current user message
    messages.append({"role": "user", "content": user_message})

    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {get_api_key()}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1500
            },
            timeout=30
        )
        response.raise_for_status()

        result = response.json()
        return result["choices"][0]["message"]["content"]

    except requests.RequestException as e:
        raise Exception(f"API request failed: {str(e)}")
