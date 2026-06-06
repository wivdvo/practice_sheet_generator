# DeepSeek API — Coding Agent Reference Guide

> Last updated from official docs: **June 2026**
> Official docs: https://api-docs.deepseek.com

---

## Table of Contents

1. [Models & Endpoints](#1-models--endpoints)
2. [Authentication & Base URLs](#2-authentication--base-urls)
3. [First API Call](#3-first-api-call)
4. [Thinking Mode](#4-thinking-mode)
5. [Multi-turn Conversations](#5-multi-turn-conversations)
6. [Tool Calls (Function Calling)](#6-tool-calls-function-calling)
7. [JSON Output](#7-json-output)
8. [Context Caching](#8-context-caching)
9. [Streaming](#9-streaming)
10. [Pricing](#10-pricing)
11. [Error Codes](#11-error-codes)
12. [Key Gotchas & Best Practices](#12-key-gotchas--best-practices)

---

## 1. Models & Endpoints

| Model ID | Description | Context | Max Output |
|---|---|---|---|
| `deepseek-v4-flash` | Fast, cost-efficient. Default thinking mode **on**. | 1M tokens | 384K tokens |
| `deepseek-v4-pro` | Stronger reasoning, multi-step tool use, complex agent tasks. | 1M tokens | 384K tokens |
| `deepseek-chat` ⚠️ | **Deprecated 2026-07-24** — maps to `deepseek-v4-flash` non-thinking | — | — |
| `deepseek-reasoner` ⚠️ | **Deprecated 2026-07-24** — maps to `deepseek-v4-flash` thinking | — | — |

**Recommendation:** Migrate all code to `deepseek-v4-flash` or `deepseek-v4-pro` now. The deprecation on 2026-07-24 will cause errors with no fallback — it is a single line change in your config.

**When to pick which:**
- `deepseek-v4-pro` → complex/agentic coding, multi-step tool use, long-context analysis
- `deepseek-v4-flash` → classification, extraction, templated generation, simple Q&A, latency-sensitive tasks

---

## 2. Authentication & Base URLs

```
API Key:        Get from https://platform.deepseek.com/api_keys
Base URL (OpenAI format):    https://api.deepseek.com
Base URL (Anthropic format): https://api.deepseek.com/anthropic
Base URL (Beta features):    https://api.deepseek.com/beta   ← required for strict tool mode
```

Set your key as an environment variable:

```bash
export DEEPSEEK_API_KEY="your-key-here"
```

The API is **OpenAI and Anthropic SDK compatible** — swap the base URL and key, keep everything else.

---

## 3. First API Call

### Python (OpenAI SDK)

```python
from openai import OpenAI

client = OpenAI(
    api_key="<DEEPSEEK_API_KEY>",
    base_url="https://api.deepseek.com",
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"},
    ],
    stream=False,
)

print(response.choices[0].message.content)
```

### cURL

```bash
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${DEEPSEEK_API_KEY}" \
  -d '{
        "model": "deepseek-v4-pro",
        "messages": [
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": "Hello!"}
        ],
        "stream": false
      }'
```

---

## 4. Thinking Mode

Both models support an embedded chain-of-thought reasoning step before the final answer. It is **enabled by default**.

### Toggle & Effort Control

| Setting | OpenAI Format | Anthropic Format |
|---|---|---|
| Enable/disable thinking | `{"thinking": {"type": "enabled"}}` in `extra_body` | — |
| Reasoning effort | `reasoning_effort: "high"` or `"max"` | `{"output_config": {"effort": "high"}}` |

> `low` and `medium` are silently mapped to `high`; `xhigh` is mapped to `max`.
> For agent tools like Claude Code or OpenCode, effort is automatically set to `max`.

### Python Example

```python
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
)

# Access the chain-of-thought
reasoning = response.choices[0].message.reasoning_content
answer    = response.choices[0].message.content
```

### Constraints in Thinking Mode

- `temperature`, `top_p`, `presence_penalty`, `frequency_penalty` are **ignored** (no error, no effect).
- `reasoning_content` is returned alongside `content` at the same level.
- In multi-turn without tool calls: previous `reasoning_content` is **ignored** by the API — you don't need to send it.
- In multi-turn with tool calls: previous `reasoning_content` **must** be sent back or you get a `400` error.

---

## 5. Multi-turn Conversations

Always maintain the full message history and append to it each turn.

```python
client = OpenAI(api_key="<key>", base_url="https://api.deepseek.com")

messages = [{"role": "user", "content": "9.11 and 9.8, which is greater?"}]

# Turn 1
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
)
messages.append(response.choices[0].message)   # append full assistant message

# Turn 2
messages.append({"role": "user", "content": "How many Rs are in 'strawberry'?"})
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
)
```

> The `response.choices[0].message` object already contains `content`, `reasoning_content`, and `tool_calls` — appending it directly is the cleanest pattern.

---

## 6. Tool Calls (Function Calling)

### Basic Tool Call (Non-thinking Mode)

```python
from openai import OpenAI

client = OpenAI(api_key="<key>", base_url="https://api.deepseek.com")

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather of a location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City and state, e.g. 'Vienna, AT'",
                    }
                },
                "required": ["location"],
            },
        },
    }
]

def send_messages(messages):
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        tools=tools,
    )
    return response.choices[0].message

messages = [{"role": "user", "content": "What's the weather in Vienna?"}]
message = send_messages(messages)
messages.append(message)

# Execute tool, append result
tool = message.tool_calls[0]
messages.append({"role": "tool", "tool_call_id": tool.id, "content": "12°C, partly cloudy"})
final = send_messages(messages)
print(final.content)
```

### Thinking Mode + Tool Calls

In thinking mode with tools, `reasoning_content` **must** be passed back in every subsequent request within the same turn.

```python
while True:
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=messages,
        tools=tools,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}},
    )
    messages.append(response.choices[0].message)  # includes reasoning_content
    tool_calls = response.choices[0].message.tool_calls

    if tool_calls is None:
        break  # model has a final answer

    for tool in tool_calls:
        result = call_your_tool(tool.function.name, tool.function.arguments)
        messages.append({
            "role": "tool",
            "tool_call_id": tool.id,
            "content": result,
        })
```

### Strict Mode (Beta) — Guaranteed Schema Adherence

Use `base_url="https://api.deepseek.com/beta"` and add `"strict": true` to function definitions.

```python
client = OpenAI(api_key="<key>", base_url="https://api.deepseek.com/beta")

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "strict": True,                          # ← enable strict
            "description": "Get weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "City name"}
                },
                "required": ["location"],
                "additionalProperties": False,       # ← required in strict mode
            },
        },
    }
]
```

**Strict mode supported JSON Schema types:** `object`, `string`, `number`, `integer`, `boolean`, `array`, `enum`, `anyOf`, `$ref`/`$def`

**Strict mode rules:**
- Every `object` must have `"additionalProperties": false`
- All properties in every `object` must be listed in `"required"`
- `string` supports `pattern` and `format` (`email`, `hostname`, `ipv4`, `ipv6`, `uuid`)
- `array` does **not** support `minItems`/`maxItems`
- `string` does **not** support `minLength`/`maxLength`

---

## 7. JSON Output

Force the model to return valid JSON by setting `response_format` and mentioning "json" in the prompt.

```python
import json
from openai import OpenAI

client = OpenAI(api_key="<key>", base_url="https://api.deepseek.com")

system_prompt = """
Parse the user's text into question and answer. Output JSON only.

EXAMPLE OUTPUT:
{
  "question": "...",
  "answer": "..."
}
"""

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "What is the capital of France? Paris."},
    ],
    response_format={"type": "json_object"},
    max_tokens=1000,   # set this to prevent truncated JSON
)

result = json.loads(response.choices[0].message.content)
```

**Rules for JSON Output:**
1. Set `response_format` to `{"type": "json_object"}`
2. Include the word `"json"` in your system or user prompt
3. Always set a reasonable `max_tokens` to avoid truncation
4. The API can occasionally return empty content — prompt adjustment usually fixes this

---

## 8. Context Caching

Caching is **automatic and free to configure** — no code changes needed. You pay a fraction of the normal input price on cache hits.

### How it Works

- Cache hits require the request to **fully match** a stored cache prefix unit.
- Cache prefix units are created at: request boundaries (end of user input / model output), common prefix detection across requests, and fixed token intervals for long inputs.
- Cache takes seconds to build and is cleared after a few hours to days of inactivity.

### Cache Hit Example (Multi-turn)

```
Request 1: [system] + [user: Q1]                      → miss (cache built)
Request 2: [system] + [user: Q1] + [assistant: A1] + [user: Q2]  → HIT on prefix
```

### Cache Hit Example (Same System Prompt, Different Questions)

```
Request 1: [system + doc] + [user: Q1]  → miss
Request 2: [system + doc] + [user: Q2]  → miss (but common prefix detected)
Request 3: [system + doc] + [user: Q3]  → HIT on [system + doc]
```

### Checking Cache Status in Response

```python
usage = response.usage
print(usage.prompt_cache_hit_tokens)   # tokens served from cache
print(usage.prompt_cache_miss_tokens)  # tokens computed fresh
```

### Tips to Maximise Cache Hits

- Keep system prompts **byte-identical** across calls (any change breaks the match)
- Front-load static context (documents, schemas, instructions) before variable user input
- Batch multiple questions about the same document into one session rather than repeating context

---

## 9. Streaming

Add `stream=True` to get Server-Sent Events (SSE) chunks.

```python
response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=messages,
    stream=True,
)

for chunk in response:
    delta = chunk.choices[0].delta
    if delta.content:
        print(delta.content, end="", flush=True)
    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
        print(f"[thinking: {delta.reasoning_content}]", end="", flush=True)
```

---

## 10. Pricing

> Prices in USD per 1M tokens. Always verify at https://api-docs.deepseek.com/quick_start/pricing

| | deepseek-v4-flash | deepseek-v4-pro |
|---|---|---|
| Input (cache HIT) | $0.0028 | $0.003625 |
| Input (cache MISS) | $0.14 | $0.435 |
| Output | $0.28 | $0.87 |
| Concurrency limit | 2,500 | 500 |

**Note:** deepseek-v4-pro pricing reflects the currently active 75% discount. Check the docs for the current status of this discount.

**Off-peak discount:** Cheaper pricing applies between **16:30–00:30 UTC** — useful for batch workloads.

**Cost optimisation tips:**
- Use `deepseek-v4-flash` for simple tasks (~32% cost of `v4-pro` for output)
- Maximise cache hits (cache hit input is ~50x cheaper than cache miss)
- Front-load static context to hit cache on repeated queries against the same document

---

## 11. Error Codes

| Code | Meaning | Fix |
|---|---|---|
| 400 | Invalid request format | Check body per docs; also returned when `reasoning_content` is missing in tool-call turns |
| 401 | Wrong API key | Verify key at platform.deepseek.com |
| 402 | Insufficient balance | Top up at platform.deepseek.com/top_up |
| 422 | Invalid parameters | Read error message hints |
| 429 | Rate limit exceeded | Back off and retry; consider temporary fallback to OpenAI |
| 500 | Server error | Retry with exponential backoff |
| 503 | Server overloaded | Retry after brief wait |

---

## 12. Key Gotchas & Best Practices

### ⚠️ Deprecations (action required)
- Replace `deepseek-chat` → `deepseek-v4-flash`
- Replace `deepseek-reasoner` → `deepseek-v4-pro` (or `deepseek-v4-flash` with thinking enabled)
- Deadline: **2026-07-24 15:59 UTC** — after this, old aliases return errors with no fallback

### ⚠️ Thinking mode + tool calls
- If the model made a tool call, you **must** include `reasoning_content` in subsequent messages or you get a `400`.
- If the model did **not** make a tool call, `reasoning_content` from previous turns is ignored and optional.

### ⚠️ Thinking mode — unsupported params
- `temperature`, `top_p`, `presence_penalty`, `frequency_penalty` are silently ignored in thinking mode.

### ⚠️ Strict tool mode
- Must use `https://api.deepseek.com/beta` as base URL.
- All object properties must be in `required`, and `additionalProperties` must be `false`.

### ✅ General best practices
- Always pass the **full conversation history** on each request — the model has no memory between calls.
- Set `max_tokens` explicitly when using JSON output to prevent truncated responses.
- Keep system prompts byte-identical if you want cache hits.
- Put large static content (documents, schemas) early in the prompt, variable user input last.
- Monitor `prompt_cache_hit_tokens` vs `prompt_cache_miss_tokens` in `response.usage` to optimise costs.
- For agent loops, use `while True` with a `tool_calls is None` break condition.

---

## Quick Reference: Model Strings

```python
# Current (use these)
model = "deepseek-v4-flash"   # fast, cheap, thinking on by default
model = "deepseek-v4-pro"     # powerful, agentic tasks

# Deprecated (remove before 2026-07-24)
# model = "deepseek-chat"      → replaced by deepseek-v4-flash (non-thinking)
# model = "deepseek-reasoner"  → replaced by deepseek-v4-flash (thinking)
```

---

*Source: https://api-docs.deepseek.com — fetched June 2026*
