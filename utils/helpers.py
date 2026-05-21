"""
Helper functions - JSON parsing and AI response validation.
"""
import json
import re


def parse_ai_json(text):
    """
    Extract JSON from AI response text.
    Handles markdown code blocks and extra text around JSON.
    """
    if not text:
        return None

    text = text.strip()

    # Remove ```json ... ``` wrappers
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1].strip()

    # Direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find first { ... } block in text
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            return None

    return None


def validate_evaluation(data):
    """
    Validate and normalize AI evaluation JSON.
    Returns clean dict or None if invalid.
    """
    if not isinstance(data, dict):
        return None

    try:
        score = float(data.get("score", 0))
    except (TypeError, ValueError):
        return None

    # Keep score between 0 and 10
    score = max(0.0, min(10.0, score))

    feedback = str(data.get("feedback", "")).strip()
    strengths = str(data.get("strengths", "")).strip()
    weaknesses = str(data.get("weaknesses", "")).strip()
    suggestions = str(data.get("suggestions", "")).strip()

    if not feedback:
        feedback = "Answer reviewed."

    return {
        "score": round(score, 1),
        "feedback": feedback,
        "strengths": strengths or "Good effort on this question.",
        "weaknesses": weaknesses or "Try adding more detail and examples.",
        "suggestions": suggestions or "Practice similar questions and structure answers clearly.",
    }


def validate_questions_list(data):
    """
    Validate AI question generation JSON.
    Returns list of {question, type} dicts or None.
    """
    if not isinstance(data, dict):
        return None

    raw_questions = data.get("questions")
    if not isinstance(raw_questions, list) or len(raw_questions) == 0:
        return None

    valid = []
    for item in raw_questions:
        if not isinstance(item, dict):
            continue
        q_text = str(item.get("question", "")).strip()
        if not q_text:
            continue
        q_type = str(item.get("type", "technical")).strip().lower()
        if q_type not in ("technical", "hr", "coding", "behavioral"):
            q_type = "technical"
        valid.append({"question": q_text, "type": q_type, "ai_powered": True})

    return valid if valid else None


def row_to_dict(row):
    """Convert sqlite3.Row to regular Python dict."""
    if row is None:
        return None
    return dict(row)
