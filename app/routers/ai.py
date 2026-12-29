import httpx
from fastapi import APIRouter, Depends, HTTPException
from ..schemas import AIChatIn
from ..auth import current_user
from ..models import User

router = APIRouter(prefix="/ai", tags=["ai"])

MODES = {
    "write": "You are a helpful writing assistant. Improve or continue the given text.",
    "summarize": "Summarize the given text in 3 bullet points.",
    "translate": "Translate the given text to English (or to Hindi if it's English).",
    "idea": "Generate 5 creative ideas based on the prompt.",
    "resume": "Improve the following resume text to be professional and clear.",
    "study": "Explain the following concept simply for a student.",
}

PROVIDERS = {
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "model": "llama3-8b-8192",
        "type": "openai",
    },
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "model": "gpt-4o-mini",
        "type": "openai",
    },
    "gemini": {
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "model": "gemini-1.5-flash",
        "type": "openai",
    },
    "claude": {
        "url": "https://api.anthropic.com/v1/messages",
        "model": "claude-3-haiku-20240307",
        "type": "anthropic",
    },
    "perplexity": {
        "url": "https://api.perplexity.ai/chat/completions",
        "model": "llama-3.1-sonar-small-128k-online",
        "type": "openai",
    },
}


@router.post("/verify")
def verify(body: dict, _: User = Depends(current_user)):
    provider = (body.get("provider") or "").lower()
    api_key = body.get("api_key") or ""
    model = body.get("model") or ""
    if provider not in PROVIDERS:
        raise HTTPException(400, "Unknown provider")
    if not api_key:
        raise HTTPException(400, "API key required")
    cfg = PROVIDERS[provider]
    model = model or cfg["model"]
    try:
        if cfg["type"] == "openai":
            r = httpx.post(cfg["url"],
                headers={"Authorization": f"Bearer {api_key}",
                         "Content-Type": "application/json"},
                json={"model": model,
                      "messages": [{"role": "user", "content": "Reply OK"}],
                      "max_tokens": 5},
                timeout=20.0)
        else:
            r = httpx.post(cfg["url"],
                headers={"x-api-key": api_key,
                         "anthropic-version": "2023-06-01",
                         "Content-Type": "application/json"},
                json={"model": model, "max_tokens": 5,
                      "messages": [{"role": "user", "content": "Reply OK"}]},
                timeout=20.0)
        if r.status_code >= 400:
            raise HTTPException(401, f"Key rejected: {r.text[:120]}")
        return {"ok": True, "provider": provider, "model": model}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(502, f"Verify failed: {e}")


@router.post("/chat")
def chat(body: AIChatIn, _: User = Depends(current_user)):
    provider = (body.provider or "").lower()
    api_key = body.api_key or ""
    if provider not in PROVIDERS:
        raise HTTPException(400, "Provider not configured")
    if not api_key:
        raise HTTPException(400, "User API key required")
    cfg = PROVIDERS[provider]
    model = body.model or cfg["model"]
    system = MODES.get(body.mode, MODES["write"])
    try:
        if cfg["type"] == "openai":
            r = httpx.post(cfg["url"],
                headers={"Authorization": f"Bearer {api_key}",
                         "Content-Type": "application/json"},
                json={"model": model,
                      "messages": [
                          {"role": "system", "content": system},
                          {"role": "user", "content": body.prompt}],
                      "temperature": 0.7},
                timeout=30.0)
        else:
            r = httpx.post(cfg["url"],
                headers={"x-api-key": api_key,
                         "anthropic-version": "2023-06-01",
                         "Content-Type": "application/json"},
                json={"model": model, "max_tokens": 800,
                      "system": system,
                      "messages": [{"role": "user", "content": body.prompt}]},
                timeout=30.0)
        if r.status_code >= 400:
            raise HTTPException(401, f"Provider rejected: {r.text[:120]}")
        data = r.json()
        if cfg["type"] == "openai":
            reply = data["choices"][0]["message"]["content"]
        else:
            reply = data["content"][0]["text"]
        return {"reply": reply}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(502, f"AI error: {e}")
