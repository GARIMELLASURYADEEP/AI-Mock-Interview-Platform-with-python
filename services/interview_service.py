"""
Interview business logic - create sessions, save answers, scores, history.
"""
from datetime import datetime
from config import Config
from models.database import get_db_connection
from services.ai_service import generate_interview_questions, evaluate_answer


# Available categories and difficulty levels
CATEGORIES = [
    "Java Developer",
    "Python Developer",
    "Full Stack Developer",
    "HR Interview",
    "Data Structures & Algorithms",
]

DIFFICULTIES = ["Easy", "Medium", "Hard"]


def start_interview(user_id, category, difficulty):
    """
    Create new interview and generate questions using AI.
    Returns interview_id and list of questions.
    """
    questions_data = generate_interview_questions(
        category, difficulty, Config.QUESTIONS_PER_INTERVIEW
    )

    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO interviews (user_id, category, difficulty, status)
           VALUES (?, ?, ?, 'in_progress')""",
        (user_id, category, difficulty),
    )
    interview_id = cursor.lastrowid

    # Save each question to database
    saved_questions = []
    for i, q in enumerate(questions_data):
        conn.execute(
            """INSERT INTO interview_questions
               (interview_id, question_text, question_type, order_num)
               VALUES (?, ?, ?, ?)""",
            (interview_id, q["question"], q.get("type", "technical"), i + 1),
        )
        saved_questions.append(q)

    conn.commit()
    conn.close()

    return interview_id, saved_questions


def get_interview_questions(interview_id):
    """Get all questions for an interview."""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT * FROM interview_questions
           WHERE interview_id = ? ORDER BY order_num""",
        (interview_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_interview(interview_id, user_id=None):
    """Get interview details. Optionally verify user owns it."""
    conn = get_db_connection()
    if user_id:
        row = conn.execute(
            "SELECT * FROM interviews WHERE id = ? AND user_id = ?",
            (interview_id, user_id),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT * FROM interviews WHERE id = ?", (interview_id,)
        ).fetchone()
    conn.close()
    return dict(row) if row else None


def submit_answer(interview_id, question_id, answer, time_taken=0):
    """
    Save user answer, evaluate with AI, store result.
    Returns evaluation dict.
    """
    conn = get_db_connection()

    # Get interview and question details
    interview = conn.execute(
        "SELECT * FROM interviews WHERE id = ?", (interview_id,)
    ).fetchone()
    question = conn.execute(
        "SELECT * FROM interview_questions WHERE id = ? AND interview_id = ?",
        (question_id, interview_id),
    ).fetchone()

    if not interview or not question:
        conn.close()
        return None

    # Evaluate answer using AI
    evaluation = evaluate_answer(
        question["question_text"],
        answer,
        interview["category"],
        interview["difficulty"],
    )

    # Update question with user's answer
    conn.execute(
        """UPDATE interview_questions
           SET user_answer = ?, time_taken = ?
           WHERE id = ?""",
        (answer, time_taken, question_id),
    )

    # Save evaluation result
    conn.execute(
        """INSERT INTO interview_results
           (interview_id, question_id, score, feedback, strengths, weaknesses, suggestions)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            interview_id,
            question_id,
            evaluation["score"],
            evaluation["feedback"],
            evaluation["strengths"],
            evaluation["weaknesses"],
            evaluation["suggestions"],
        ),
    )
    conn.commit()
    conn.close()

    return evaluation


def complete_interview(interview_id, user_id):
    """
    Mark interview complete and save overall score.
    Returns summary dict.
    """
    conn = get_db_connection()

    results = conn.execute(
        """SELECT score FROM interview_results
           WHERE interview_id = ?""",
        (interview_id,),
    ).fetchall()

    if not results:
        conn.close()
        return None

    scores = [r["score"] for r in results]
    total_score = sum(scores)
    avg_score = total_score / len(scores)

    interview = conn.execute(
        "SELECT * FROM interviews WHERE id = ? AND user_id = ?",
        (interview_id, user_id),
    ).fetchone()

    if not interview:
        conn.close()
        return None

    # Update interview status
    conn.execute(
        """UPDATE interviews
           SET status = 'completed', total_score = ?, completed_at = ?
           WHERE id = ?""",
        (avg_score, datetime.now().isoformat(), interview_id),
    )

    # Save to scores table for dashboard stats
    conn.execute(
        """INSERT INTO scores (user_id, interview_id, total_score, avg_score, category, difficulty)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            user_id,
            interview_id,
            total_score,
            avg_score,
            interview["category"],
            interview["difficulty"],
        ),
    )
    conn.commit()
    conn.close()

    return {
        "total_score": round(total_score, 1),
        "avg_score": round(avg_score, 1),
        "questions_answered": len(scores),
    }


def get_user_interview_history(user_id, limit=10):
    """Get recent interviews for dashboard."""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT i.*, s.avg_score as final_avg
           FROM interviews i
           LEFT JOIN scores s ON i.id = s.interview_id
           WHERE i.user_id = ?
           ORDER BY i.started_at DESC
           LIMIT ?""",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_dashboard_stats(user_id):
    """Calculate performance statistics for dashboard."""
    conn = get_db_connection()

    total_interviews = conn.execute(
        "SELECT COUNT(*) as cnt FROM interviews WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["cnt"]

    avg_row = conn.execute(
        "SELECT AVG(avg_score) as avg FROM scores WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    overall_avg = round(avg_row["avg"] or 0, 1)

    best_row = conn.execute(
        "SELECT MAX(avg_score) as best FROM scores WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    best_score = round(best_row["best"] or 0, 1)

    # Score trend for chart (last 7 interviews)
    trend = conn.execute(
        """SELECT avg_score, category, created_at FROM scores
           WHERE user_id = ? ORDER BY created_at DESC LIMIT 7""",
        (user_id,),
    ).fetchall()

    # Category breakdown
    categories = conn.execute(
        """SELECT category, COUNT(*) as count, AVG(avg_score) as avg
           FROM scores WHERE user_id = ?
           GROUP BY category""",
        (user_id,),
    ).fetchall()

    conn.close()

    return {
        "total_interviews": total_interviews,
        "overall_avg": overall_avg,
        "best_score": best_score,
        "trend": [dict(t) for t in reversed(trend)],
        "categories": [dict(c) for c in categories],
    }


def get_interview_report(interview_id, user_id):
    """Full report data for results page and PDF download."""
    interview = get_interview(interview_id, user_id)
    if not interview:
        return None

    conn = get_db_connection()
    rows = conn.execute(
        """SELECT q.question_text, q.question_type, q.user_answer, q.time_taken,
                  r.score, r.feedback, r.strengths, r.weaknesses, r.suggestions
           FROM interview_questions q
           LEFT JOIN interview_results r ON q.id = r.question_id
           WHERE q.interview_id = ?
           ORDER BY q.order_num""",
        (interview_id,),
    ).fetchall()
    conn.close()

    return {
        "interview": interview,
        "questions": [dict(r) for r in rows],
    }
