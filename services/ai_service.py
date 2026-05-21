"""
OpenRouter API integration for AI Mock Interview Platform.

Uses OpenAI Python SDK (v2+) with OpenRouter base URL.
Model: deepseek/deepseek-v4-flash:free

All errors are printed in the Flask terminal for easy debugging.
"""
import time
import traceback
from openai import OpenAI, RateLimitError, APIError
from config import Config
from utils.helpers import parse_ai_json, validate_evaluation, validate_questions_list


# ---------------------------------------------------------------------------
# Logging helpers (prints appear in VS Code / terminal where Flask runs)
# ---------------------------------------------------------------------------

def log_info(message):
    print(f"[InterviewAI] {message}")


def log_error(message):
    print(f"[InterviewAI ERROR] {message}")


def log_debug(message):
    if Config.DEBUG:
        print(f"[InterviewAI DEBUG] {message}")


# ---------------------------------------------------------------------------
# OpenRouter client setup
# ---------------------------------------------------------------------------

def get_api_key():
    """Read and validate API key from config / .env file."""
    key = (Config.OPENROUTER_API_KEY or "").strip()
    if not key:
        log_error("OPENROUTER_API_KEY is missing. Add it to your .env file.")
    elif not key.startswith("sk-"):
        log_error("API key format looks wrong (should start with sk-or-v1-...)")
    else:
        log_debug(f"API key loaded ({len(key)} characters)")
    return key


def get_ai_client():
    """
    Create OpenAI client for OpenRouter.
    Docs: https://openrouter.ai/docs#quick-start
    """
    return OpenAI(
        base_url=Config.OPENROUTER_BASE_URL,
        api_key=get_api_key(),
        timeout=90.0,  # seconds - AI can be slow on free tier
    )


def call_ai(system_prompt, user_prompt, max_tokens=1500, json_mode=True):
    """
    Send chat completion request to OpenRouter.

    Returns:
        (response_text, error_message)
        - On success: (text, None)
        - On failure: (None, error string)
    """
    api_key = get_api_key()
    if not api_key:
        return None, "API key not configured in .env file"

    log_info(f"Calling OpenRouter model: {Config.AI_MODEL}")
    log_debug(f"Prompt length: system={len(system_prompt)}, user={len(user_prompt)}")

    # Retry up to 3 times (free model can hit rate limits)
    max_retries = 3
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            client = get_ai_client()

            request_params = {
                "model": Config.AI_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7,
                "extra_headers": {
                    "HTTP-Referer": "http://127.0.0.1:5000",
                    "X-Title": "InterviewAI Mock Interview",
                },
            }

            if json_mode:
                request_params["response_format"] = {"type": "json_object"}

            if attempt > 1:
                log_info(f"Retry attempt {attempt}/{max_retries}...")

            response = client.chat.completions.create(**request_params)

            if not response.choices:
                return None, "Empty response from AI"

            content = response.choices[0].message.content
            if not content or not content.strip():
                return None, "Empty AI message"

            log_info("OpenRouter API call successful")
            log_debug(f"Response preview: {content[:120]}...")
            return content.strip(), None

        except RateLimitError as e:
            last_error = str(e)
            log_error(f"Rate limit (429) - attempt {attempt}/{max_retries}. Waiting 5 sec...")
            if attempt < max_retries:
                time.sleep(5)
            else:
                log_error("Rate limit persists. Wait 1 minute and try again.")

        except APIError as e:
            last_error = str(e)
            log_error(f"API error: {e}")
            if attempt < max_retries:
                time.sleep(3)
            else:
                traceback.print_exc()

        except Exception as e:
            last_error = str(e)
            log_error(f"API call failed: {type(e).__name__}: {e}")
            traceback.print_exc()
            break

    return None, last_error or "Unknown API error"


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------

QUESTION_SYSTEM_PROMPT = """You are an expert technical interviewer.
Generate realistic interview questions for job candidates.
You MUST respond with valid JSON only. No markdown, no extra text."""

EVALUATION_SYSTEM_PROMPT = """You are a fair and constructive interview evaluator.
Score answers from 0 to 10. Be encouraging but honest.
You MUST respond with valid JSON only. No markdown, no extra text."""


def build_question_prompt(category, difficulty, count=5):
    return f"""Generate exactly {count} interview questions for a mock interview.

Category: {category}
Difficulty: {difficulty}

Include a mix of technical, HR/behavioral, and coding questions as appropriate.

Return this JSON structure exactly:
{{
  "questions": [
    {{"question": "your question here", "type": "technical"}},
    {{"question": "another question", "type": "hr"}}
  ]
}}

Valid types: technical, hr, coding, behavioral"""


def build_evaluation_prompt(question, answer, category, difficulty):
    return f"""Evaluate this mock interview answer.

Category: {category}
Difficulty: {difficulty}
Question: {question}
Candidate Answer: {answer if answer else "(no answer provided)"}

Return this JSON structure exactly:
{{
  "score": 7.5,
  "feedback": "2-3 sentence overall feedback",
  "strengths": "what they did well",
  "weaknesses": "what to improve",
  "suggestions": "specific actionable tips"
}}

Rules:
- score must be a number from 0 to 10
- all fields must be non-empty strings (except score)"""


def build_followup_prompt(original_question, user_answer, category):
    return f"""Based on this interview exchange, generate ONE follow-up question.

Category: {category}
Original Question: {original_question}
Candidate Answer: {user_answer}

Return JSON:
{{"question": "follow-up question text", "type": "technical"}}"""


# ---------------------------------------------------------------------------
# Public functions used by interview_service and routes
# ---------------------------------------------------------------------------

def generate_interview_questions(category, difficulty, count=5):
    """
    Generate interview questions using OpenRouter AI.
    Falls back to built-in questions if API fails.
    """
    log_info(f"Generating {count} questions: {category} / {difficulty}")

    response_text, error = call_ai(
        QUESTION_SYSTEM_PROMPT,
        build_question_prompt(category, difficulty, count),
        max_tokens=2500,
        json_mode=True,
    )

    if error:
        log_error(f"Question generation failed: {error}")
        questions = get_fallback_questions(category, difficulty, count)
        for q in questions:
            q["ai_powered"] = False
        return questions

    data = parse_ai_json(response_text)
    if not data:
        log_error("Could not parse JSON from question response")
        log_debug(f"Raw response: {response_text[:500]}")
        return get_fallback_questions(category, difficulty, count)

    questions = validate_questions_list(data)
    if not questions:
        log_error("Question JSON validation failed")
        return get_fallback_questions(category, difficulty, count)

    log_info(f"AI generated {len(questions)} questions successfully")
    return questions[:count]


def evaluate_answer(question, answer, category, difficulty):
    """
    Evaluate answer using OpenRouter AI.
    Returns dict with score, feedback, strengths, weaknesses, suggestions, ai_powered.
    """
    log_info(f"Evaluating answer for: {category} / {difficulty}")

    response_text, error = call_ai(
        EVALUATION_SYSTEM_PROMPT,
        build_evaluation_prompt(question, answer, category, difficulty),
        max_tokens=1000,
        json_mode=True,
    )

    if error:
        log_error(f"Answer evaluation failed: {error}")
        return get_fallback_evaluation(error)

    data = parse_ai_json(response_text)
    if not data:
        log_error("Could not parse JSON from evaluation response")
        log_debug(f"Raw response: {response_text[:500]}")
        return get_fallback_evaluation("Invalid JSON from AI")

    evaluation = validate_evaluation(data)
    if not evaluation:
        log_error("Evaluation JSON validation failed")
        log_debug(f"Parsed data: {data}")
        return get_fallback_evaluation("Validation failed")

    evaluation["ai_powered"] = True
    log_info(f"AI evaluation complete - Score: {evaluation['score']}/10")
    return evaluation


def generate_followup_question(original_question, user_answer, category):
    """Generate one AI follow-up question."""
    log_info("Generating follow-up question")

    response_text, error = call_ai(
        QUESTION_SYSTEM_PROMPT,
        build_followup_prompt(original_question, user_answer, category),
        max_tokens=600,
        json_mode=True,
    )

    if error:
        log_error(f"Follow-up failed: {error}")
        return {
            "question": f"Can you elaborate more on: {original_question[:80]}?",
            "type": "technical",
            "ai_powered": False,
        }

    data = parse_ai_json(response_text)
    if data and data.get("question"):
        return {
            "question": str(data["question"]),
            "type": data.get("type", "technical"),
            "ai_powered": True,
        }

    return {
        "question": f"Can you elaborate more on: {original_question[:80]}?",
        "type": "technical",
        "ai_powered": False,
    }


def check_api_connection():
    """
    Quick health check - used on app startup.
    Returns (ok: bool, message: str)
    """
    if not get_api_key():
        return False, "API key missing in .env"

    text, error = call_ai(
        "Reply with JSON only.",
        'Return exactly: {"status": "ok"}',
        max_tokens=50,
        json_mode=True,
    )

    if error:
        return False, error

    if text and "ok" in text.lower():
        return True, "OpenRouter connected successfully"

    return False, "Unexpected API response"


# ---------------------------------------------------------------------------
# Fallback data when API is unavailable
# ---------------------------------------------------------------------------

def get_fallback_evaluation(reason="API unavailable"):
    """Default evaluation when AI call fails."""
    # Shorter user-friendly message for rate limits
    if "429" in str(reason) or "rate" in str(reason).lower():
        user_msg = "AI is busy (rate limit). Wait 30 seconds and submit again."
    else:
        user_msg = f"AI temporarily unavailable. Check Flask terminal for details."

    return {
        "score": 5.0,
        "feedback": user_msg,
        "strengths": "You submitted an answer.",
        "weaknesses": "Click Submit again after a short wait, or check AI_DEBUG.md.",
        "suggestions": "Free models on OpenRouter can be rate-limited during peak hours.",
        "ai_powered": False,
    }


def get_fallback_questions(category, difficulty, count):
    """Built-in questions when AI is unavailable."""
    log_info("Using fallback questions (AI unavailable)")

    base_questions = {
        "Java Developer": [
            {"question": "Explain OOP concepts in Java with examples.", "type": "technical"},
            {"question": "What is the difference between ArrayList and LinkedList?", "type": "technical"},
            {"question": "How does garbage collection work in Java?", "type": "technical"},
            {"question": "Describe a challenging project you worked on.", "type": "hr"},
            {"question": "Write pseudocode to reverse a string.", "type": "coding"},
        ],
        "Python Developer": [
            {"question": "What are decorators in Python?", "type": "technical"},
            {"question": "Explain list vs tuple vs set.", "type": "technical"},
            {"question": "How do you handle exceptions in Python?", "type": "technical"},
            {"question": "Why do you want this role?", "type": "hr"},
            {"question": "Find duplicates in a list - explain your approach.", "type": "coding"},
        ],
        "Full Stack Developer": [
            {"question": "Explain REST API principles.", "type": "technical"},
            {"question": "How does session-based auth work?", "type": "technical"},
            {"question": "What is the difference between SQL and NoSQL?", "type": "technical"},
            {"question": "Tell me about yourself.", "type": "hr"},
            {"question": "How would you design a login page?", "type": "coding"},
        ],
        "HR Interview": [
            {"question": "Tell me about yourself.", "type": "hr"},
            {"question": "What are your strengths and weaknesses?", "type": "hr"},
            {"question": "Why should we hire you?", "type": "hr"},
            {"question": "Describe a conflict you resolved at work.", "type": "behavioral"},
            {"question": "Where do you see yourself in 5 years?", "type": "hr"},
        ],
        "Data Structures & Algorithms": [
            {"question": "Explain Big O notation with an example.", "type": "technical"},
            {"question": "When would you use a hash map?", "type": "technical"},
            {"question": "Explain binary search.", "type": "coding"},
            {"question": "Reverse a linked list - approach?", "type": "coding"},
            {"question": "Find two numbers that sum to target.", "type": "coding"},
        ],
    }

    questions = base_questions.get(category, base_questions["Python Developer"])
    prefix = f"[{difficulty}] "
    return [
        {"question": prefix + q["question"], "type": q["type"], "ai_powered": False}
        for q in questions[:count]
    ]
