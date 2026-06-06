import json
import os
import uuid
from collections.abc import Generator

import streamlit as st
from openai import OpenAI

from tools.prompts import (
    followup_system_prompt,
    generation_system_prompt,
    generation_user_content,
)


def get_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("DEEPSEEK_API_KEY not found. Set it in your .env file.")
        st.stop()
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def build_generation_messages(
    subject: dict,
    topic: str,
    file_content: str | None,
    language: str,
    num_questions: int,
    difficulty_override: str | None = None,
) -> tuple[str, str]:
    difficulty = difficulty_override or subject.get("difficulty_string", "appropriate level")
    system = generation_system_prompt(subject, language, num_questions, difficulty)
    user_content = generation_user_content(subject, topic, file_content, num_questions)
    return system, user_content


def build_followup_messages(
    question_data: dict,
    history: list[dict],
    user_message: str,
    output_format: str = "plain",
    subject_name: str = "",
    difficulty: str = "",
) -> tuple[str, list[dict]]:
    system = followup_system_prompt(question_data, output_format, subject_name, difficulty)
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": user_message})
    return system, messages


def stream_generate(
    system: str,
    user_content: str,
    model: str,
) -> Generator[tuple[str, str], None, None]:
    """Yields ('reasoning', chunk) or ('content', chunk) as tokens arrive."""
    client = get_client()
    stream = client.chat.completions.create(  # type: ignore[call-overload, arg-type]
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ],
        response_format={"type": "json_object"},
        max_tokens=16384,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta
        r = getattr(delta, "reasoning_content", None) or ""
        c = delta.content or ""
        if r:
            yield ("reasoning", r)
        if c:
            yield ("content", c)


def parse_questions(content: str) -> list[dict]:
    data = json.loads(content)
    questions = data.get("questions", [])
    for q in questions:
        q.setdefault("id", str(uuid.uuid4())[:8])
    return questions


def stream_followup(
    system: str,
    messages: list[dict],
    model: str,
) -> Generator[tuple[str, str], None, None]:
    """Yields ('reasoning', chunk) or ('content', chunk) as tokens arrive."""
    client = get_client()
    all_messages = [{"role": "system", "content": system}] + messages
    stream = client.chat.completions.create(  # type: ignore[call-overload, arg-type]
        model=model,
        messages=all_messages,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta
        r = getattr(delta, "reasoning_content", None) or ""
        c = delta.content or ""
        if r:
            yield ("reasoning", r)
        if c:
            yield ("content", c)
