from openai import OpenAI

META_MODEL = "gpt-5.4"
INNER_MODEL = "gpt-5.4-mini"

# Caller must load OPENAI_API_KEY into env before importing this module
# (every entry point — main.py, baseline.py, stem.py — does load_dotenv() first).
client = OpenAI()


def strip_fences(text: str) -> str:
    """Drop leading ```python / ``` and trailing ``` if model wrapped output."""
    text = (text or "").strip()
    if text.startswith("```"):
        parts = text.split("\n", 1)
        text = parts[1] if len(parts) > 1 else ""
    if text.endswith("```"):
        text = text[:-3].rstrip()
    return text.strip()


def _pick_model(model_tier: str) -> str:
    """Map tier label to concrete model id."""
    if model_tier == "meta":
        return META_MODEL
    if model_tier == "inner":
        return INNER_MODEL
    raise ValueError(f"unknown model_tier: {model_tier!r}")


def llm_call(messages: list, model_tier: str = "meta") -> str:
    """Plain chat completion; returns assistant message content as string."""
    model = _pick_model(model_tier)
    resp = client.chat.completions.create(model=model, messages=messages)
    return resp.choices[0].message.content


def llm_call_with_tools(messages: list, tools: list, model_tier: str = "inner"):
    """Chat completion with tool schema; returns full message object so caller can read tool_calls."""
    model = _pick_model(model_tier)
    resp = client.chat.completions.create(model=model, messages=messages, tools=tools)
    return resp.choices[0].message


if __name__ == "__main__":
    print(llm_call([{"role": "user", "content": "say hi"}], model_tier="meta"))
