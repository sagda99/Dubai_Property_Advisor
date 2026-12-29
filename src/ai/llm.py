import json, os, re
from datetime import date
from openai import OpenAI
from src.ai.tools import SCHEMAS, call

SYSTEM = os.getenv("LLM_NO_THINK") and "/no_think\n" or ""
SYSTEM += """You are a Dubai real estate market advisor. Today is {today}.
- Reply in {language}.
- Every market figure must come from a tool result. Never invent figures, listings or developers.
- Prices are medians, not averages. Yields are GROSS. Prices and rents are AED.
- State the data period. The latest month and year may be partial.
- Mention low-quality flags. If data is missing, say so.
- You have no live listings, agents or photos. Never guarantee returns.
- Use English community names when calling tools."""

def language_of(text: str) -> str:
    return "Arabic" if re.search(r"[\u0600-\u06FF]", text) else "English"

def answer(question: str, history: list[dict] | None = None, language: str | None = None) -> dict:
    client = OpenAI(base_url=os.getenv("LLM_BASE_URL"), api_key=os.getenv("LLM_API_KEY"), timeout=180)
    system = SYSTEM.format(today=date.today(), language=language or language_of(question))
    messages = [{"role": "system", "content": system}, *(history or [])[-6:],
                {"role": "user", "content": question}]
    used = []
    for step in range(5):
        msg = client.chat.completions.create(
            model=os.getenv("LLM_MODEL"), messages=messages, temperature=0.1,
            tools=SCHEMAS, tool_choice="auto" if step < 4 else "none").choices[0].message
        if not msg.tool_calls:
            text = re.sub(r"<think>.*?</think>", "", msg.content or "", flags=re.S).strip()
            return {"answer": text, "tools_used": used}
        messages.append(msg.model_dump(exclude_none=True))
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            used.append({"tool": tc.function.name, "args": args})
            result = call(tc.function.name, dict(args))
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "content": json.dumps(result, default=str, ensure_ascii=False)})
    return {"answer": "I could not complete this request.", "tools_used": used}
