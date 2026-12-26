"""Classify a complaint with an LLM, falling back to keyword rules."""
import json
import os
import re

from models import Category, Classification, ComplaintResult, Priority
from prompt import SYSTEM_PROMPT

# Keywords are matched at the start of a word, so "stop" also matches "stopped".
CATEGORY_KEYWORDS = {
    Category.SENSOR: ["sensor", "reading", "gauge", "transmitter", "calibrat"],
    Category.ELECTRICAL: ["wiring", "wire", "electric", "voltage", "power supply",
                          "breaker", "fuse", "spark", "short circuit", "burning smell"],
    Category.MECHANICAL: ["belt", "bearing", "gear", "pump", "shaft", "roller",
                          "vibrat", "noise", "leak", "jam"],
}
HIGH_KEYWORDS = ["stop", "smoke", "fire", "spark", "burning", "shock",
                 "overheat", "damaged", "exposed", "not starting"]
LOW_KEYWORDS = ["minor", "slight", "cosmetic", "paint", "label", "scratch"]


def _has(text: str, keywords: list[str]) -> bool:
    return any(re.search(r"\b" + re.escape(word), text) for word in keywords)


def classify_with_rules(complaint: str) -> Classification:
    text = complaint.lower()

    # Count matching keywords per category; the highest score wins.
    scores = {
        category: sum(_has(text, [word]) for word in words)
        for category, words in CATEGORY_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)  # ties go to the first one listed
    category = best if scores[best] else Category.UNKNOWN

    if _has(text, HIGH_KEYWORDS):
        priority = Priority.HIGH
    elif _has(text, LOW_KEYWORDS):
        priority = Priority.LOW
    else:
        priority = Priority.MEDIUM

    return Classification(category=category, priority=priority,
                          reason="Matched by keyword rules.")


def create_client():
    """Return an LLM client, or None when no API key is configured."""
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        return None
    from openai import OpenAI
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=30)


def classify_with_llm(complaint: str, client) -> Classification:
    response = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": complaint},
        ],
    )
    data = json.loads(response.choices[0].message.content)
    return Classification.model_validate(data)  # raises if values are invalid


def classify(complaint: str, client=None) -> ComplaintResult:
    complaint = complaint.strip()
    if not complaint:
        raise ValueError("Complaint cannot be empty.")

    method, result = "rules", None
    if client is not None:
        try:
            result, method = classify_with_llm(complaint, client), "llm"
        except Exception as error:  # network, rate limit or invalid reply
            print(f"Warning: LLM failed ({type(error).__name__}). Using rules.")

    if result is None:
        result = classify_with_rules(complaint)

    return ComplaintResult(complaint=complaint, classified_by=method,
                           **result.model_dump())
