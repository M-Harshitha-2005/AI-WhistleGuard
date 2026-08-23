import json
import os
import time
from pathlib import Path

from google import genai
from google.genai import errors

PROMPT = """
You are the multimodal investigation engine for AI WhistleGuard.

Analyze the complaint and ALL supplied media. Inspect actual image/document content.
Never invent facts. Never treat allegations as facts. Never declare guilt or intent
without direct evidence.

For each relevant claim, determine whether the supplied evidence SUPPORTS, CONTRADICTS,
or is INCONCLUSIVE. Identify evidence gaps and concrete next verification steps.

Return ONLY valid JSON:
{
  "conclusion": "Supported | Partially substantiated | Contradicted | Unverified",
  "confidence": 0.0,
  "summary": "Short evidence-based conclusion.",
  "findings": [
    {"statement":"...", "relation":"SUPPORTED|CONTRADICTED|INCONCLUSIVE", "sources":["file.ext"]}
  ],
  "contradictions": [
    {"statement":"...", "sources":["file.ext"]}
  ],
  "evidence_gaps": [
    {"statement":"...", "sources":["file.ext"]}
  ],
  "next_steps": ["..."]
}
"""

# Stable, broadly available default. Override with GEMINI_MODEL if needed.
DEFAULT_MODEL = "gemini-3.7-flash"
FALLBACK_MODELS = [
    "gemini-3.7-flash",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
]

def _call_with_retry(client, model, contents, attempts=3):
    last = None
    for attempt in range(attempts):
        try:
            return client.models.generate_content(
                model=model,
                contents=contents,
                config={
                    "response_mime_type": "application/json",
                    "temperature": 0.1,
                },
            )
        except errors.ServerError as exc:
            last = exc
            # 503 = temporary capacity; 429 = rate/resource limit.
            if getattr(exc, "code", None) not in (429, 503):
                raise
            if attempt < attempts - 1:
                time.sleep(2 ** attempt)
        except errors.APIError as exc:
            last = exc
            if getattr(exc, "code", None) not in (429, 503):
                raise
            if attempt < attempts - 1:
                time.sleep(2 ** attempt)
    if last:
        raise last

def run_gemini(complaint, media, claims):
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        return {
            "error": "missing_key",
            "message": "Gemini API key is not configured."
        }

    client = genai.Client(api_key=key)
    prompt = PROMPT + "\n\nCOMPLAINT:\n" + complaint
    prompt += "\n\nCLAIMS:\n" + "\n".join("- " + c for c in claims)
    prompt += "\n\nInspect every supplied evidence item before deciding."

    parts = [prompt]
    for path_str, mime in media:
        path = Path(path_str)
        if not path.exists():
            continue
        uploaded = client.files.upload(
            file=str(path),
            config={"mime_type": mime}
        )
        parts += [uploaded, f"Evidence filename: {path.name}"]

    requested = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    models = []
    for m in [requested] + FALLBACK_MODELS:
        if m not in models:
            models.append(m)

    last_error = None
    for model in models:
        try:
            response = _call_with_retry(client, model, parts, attempts=3)
            data = json.loads(response.text)
            data.setdefault("conclusion", "Unverified")
            data.setdefault("confidence", 0.0)
            data.setdefault("summary", "")
            data.setdefault("findings", [])
            data.setdefault("contradictions", [])
            data.setdefault("evidence_gaps", [])
            data.setdefault("next_steps", [])
            data["confidence"] = max(0.0, min(1.0, float(data["confidence"])))
            data["model_used"] = model
            return data
        except (errors.ServerError, errors.APIError) as exc:
            last_error = exc
            continue
        except json.JSONDecodeError as exc:
            last_error = exc
            continue

    return {
        "error": "gemini_unavailable",
        "message": "Gemini is temporarily unavailable. The evidence was preserved and no AI conclusion was invented.",
        "technical_detail": str(last_error)[:500] if last_error else "",
        "retryable": True
    }


def ask_gemini(complaint, media, claims, question):
    """Answer a focused investigator question using the same evidence set."""
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        return {"error": "missing_key", "message": "Gemini API key is not configured.", "confidence": 0.0}
    client = genai.Client(api_key=key)
    prompt = """You are the investigator assistant for AI WhistleGuard.
Answer the investigator's question using ONLY the complaint and supplied evidence.
Inspect actual media when supplied. Never invent facts and clearly distinguish evidence
from allegations. If the evidence does not answer the question, say so.
Return ONLY valid JSON:
{"answer":"...", "confidence":0.0, "sources":["file.ext"]}
"""
    prompt += "\nCOMPLAINT:\n" + complaint
    prompt += "\nCLAIMS:\n" + "\n".join("- " + c for c in claims)
    prompt += "\nINVESTIGATOR QUESTION:\n" + question
    parts = [prompt]
    for path_str, mime in media:
        path = Path(path_str)
        if path.exists():
            uploaded = client.files.upload(file=str(path), config={"mime_type": mime})
            parts += [uploaded, f"Evidence filename: {path.name}"]
    requested = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    models = []
    for m in [requested] + FALLBACK_MODELS:
        if m not in models:
            models.append(m)
    last = None
    for model in models:
        try:
            response = _call_with_retry(client, model, parts, attempts=3)
            data = json.loads(response.text)
            data.setdefault("answer", "")
            data.setdefault("confidence", 0.0)
            data.setdefault("sources", [])
            data["confidence"] = max(0.0, min(1.0, float(data["confidence"])))
            data["model_used"] = model
            return data
        except (errors.ServerError, errors.APIError, json.JSONDecodeError) as exc:
            last = exc
    return {"error": "gemini_unavailable", "message": "Gemini is temporarily unavailable. No answer was invented.", "technical_detail": str(last)[:500] if last else "", "confidence": 0.0}
