"""
Test OpenRouter connection from VS Code terminal.
Run: python test_api.py
"""
from config import Config
from services.ai_service import check_api_connection, evaluate_answer, generate_interview_questions

print("=" * 50)
print("OpenRouter API Test")
print("=" * 50)
print("Model:", Config.AI_MODEL)
print("Key set:", bool(Config.OPENROUTER_API_KEY))

print("\n1. Connection test...")
ok, msg = check_api_connection()
print("   Result:", ok, "-", msg)

print("\n2. Evaluation test...")
result = evaluate_answer(
    "What is a Python list?",
    "A list is an ordered, mutable collection that can store different data types.",
    "Python Developer",
    "Easy",
)
print("   AI powered:", result.get("ai_powered"))
print("   Score:", result.get("score"))
print("   Feedback:", result.get("feedback")[:80], "...")

print("\n3. Question generation test (1 question)...")
from services.ai_service import call_ai, build_question_prompt, QUESTION_SYSTEM_PROMPT
text, err = call_ai(QUESTION_SYSTEM_PROMPT, build_question_prompt("Python Developer", "Easy", 1), max_tokens=500)
print("   Error:", err or "None")
print("   OK:", bool(text))

print("\n" + "=" * 50)
if result.get("ai_powered"):
    print("SUCCESS - AI integration is working!")
else:
    print("FAILED - Check errors above and AI_DEBUG.md")
print("=" * 50)
