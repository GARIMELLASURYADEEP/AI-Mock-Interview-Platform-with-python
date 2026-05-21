"""
Interview routes - start, answer, complete, results, PDF.
API routes return JSON for frontend JavaScript fetch() calls.
"""
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
    send_file,
    current_app,
)
from io import BytesIO
from utils.decorators import login_required
from services.interview_service import (
    start_interview,
    get_interview,
    get_interview_questions,
    submit_answer,
    complete_interview,
    get_interview_report,
    CATEGORIES,
    DIFFICULTIES,
)
from services.ai_service import generate_followup_question, log_info, log_error

interview_bp = Blueprint("interview", __name__)


@interview_bp.route("/interview/new", methods=["GET", "POST"])
@login_required
def new_interview():
    """Select category and difficulty, then start interview."""
    if request.method == "POST":
        category = request.form.get("category")
        difficulty = request.form.get("difficulty")

        if category not in CATEGORIES or difficulty not in DIFFICULTIES:
            flash("Invalid category or difficulty.", "danger")
            return redirect(url_for("interview.new_interview"))

        log_info(f"Starting new interview: user={session['user_id']}, {category}, {difficulty}")

        interview_id, questions = start_interview(
            session["user_id"], category, difficulty
        )
        session["current_interview_id"] = interview_id
        return redirect(url_for("interview.take_interview", interview_id=interview_id))

    return render_template(
        "new_interview.html",
        categories=CATEGORIES,
        difficulties=DIFFICULTIES,
    )


@interview_bp.route("/interview/<int:interview_id>")
@login_required
def take_interview(interview_id):
    """Interview room - answer questions one by one."""
    interview = get_interview(interview_id, session["user_id"])
    if not interview:
        flash("Interview not found.", "danger")
        return redirect(url_for("dashboard.home"))

    if interview["status"] == "completed":
        return redirect(url_for("interview.results", interview_id=interview_id))

    questions = get_interview_questions(interview_id)
    return render_template(
        "interview.html",
        interview=interview,
        questions=questions,
    )


@interview_bp.route("/api/interview/<int:interview_id>/submit", methods=["POST"])
@login_required
def api_submit_answer(interview_id):
    """
    Submit answer and get AI evaluation (JSON for frontend).
    Always returns evaluation object so UI can update.
    """
    data = request.get_json() or {}
    question_id = data.get("question_id")
    answer = data.get("answer", "").strip()
    time_taken = data.get("time_taken", 0)

    log_info(f"API submit: interview={interview_id}, question={question_id}")

    if not question_id:
        return jsonify({"success": False, "error": "question_id is required"}), 400

    if not answer:
        return jsonify({"success": False, "error": "Answer cannot be empty"}), 400

    interview = get_interview(interview_id, session["user_id"])
    if not interview:
        log_error("Interview not found for submit")
        return jsonify({"success": False, "error": "Interview not found"}), 404

    evaluation = submit_answer(interview_id, question_id, answer, time_taken)
    if not evaluation:
        log_error("submit_answer returned None")
        return jsonify({"success": False, "error": "Could not save or evaluate answer"}), 500

    ai_powered = evaluation.get("ai_powered", False)

    # Return full evaluation to frontend (updates score, feedback, etc.)
    return jsonify({
        "success": True,
        "ai_powered": ai_powered,
        "evaluation": {
            "score": evaluation["score"],
            "feedback": evaluation["feedback"],
            "strengths": evaluation["strengths"],
            "weaknesses": evaluation["weaknesses"],
            "suggestions": evaluation["suggestions"],
        },
        "message": "AI evaluation complete" if ai_powered else "Fallback evaluation used - check Flask terminal",
    })


@interview_bp.route("/api/interview/<int:interview_id>/complete", methods=["POST"])
@login_required
def api_complete_interview(interview_id):
    """Mark interview finished and return summary JSON."""
    log_info(f"Completing interview {interview_id}")

    summary = complete_interview(interview_id, session["user_id"])
    if not summary:
        return jsonify({"success": False, "error": "Could not complete interview"}), 400

    session.pop("current_interview_id", None)
    return jsonify({"success": True, "summary": summary})


@interview_bp.route("/api/interview/followup", methods=["POST"])
@login_required
def api_followup():
    """Generate AI follow-up question (JSON)."""
    data = request.get_json() or {}
    question = data.get("question", "")
    answer = data.get("answer", "")
    category = data.get("category", "Python Developer")

    if not question or not answer:
        return jsonify({"success": False, "error": "question and answer required"}), 400

    followup = generate_followup_question(question, answer, category)
    return jsonify({
        "success": True,
        "ai_powered": followup.get("ai_powered", False),
        "followup": followup,
    })


@interview_bp.route("/api/ai/status")
def api_ai_status():
    """
    Debug endpoint - check if OpenRouter is configured.
    Open: http://127.0.0.1:5000/api/ai/status
    """
    from config import Config
    from services.ai_service import check_api_connection

    has_key = bool(Config.OPENROUTER_API_KEY)
    result = {"api_key_set": has_key, "model": Config.AI_MODEL, "base_url": Config.OPENROUTER_BASE_URL}

    if has_key and current_app.config.get("DEBUG"):
        ok, msg = check_api_connection()
        result["connected"] = ok
        result["message"] = msg
    else:
        result["connected"] = None
        result["message"] = "Set FLASK_DEBUG=True and add API key to test connection"

    return jsonify(result)


@interview_bp.route("/interview/<int:interview_id>/results")
@login_required
def results(interview_id):
    """Show interview results and feedback."""
    report = get_interview_report(interview_id, session["user_id"])
    if not report:
        flash("Results not found.", "danger")
        return redirect(url_for("dashboard.home"))

    return render_template("results.html", report=report)


@interview_bp.route("/interview/<int:interview_id>/download-pdf")
@login_required
def download_pdf(interview_id):
    """Download interview report as PDF."""
    from utils.pdf_generator import generate_interview_pdf

    report = get_interview_report(interview_id, session["user_id"])
    if not report:
        flash("Report not found.", "danger")
        return redirect(url_for("dashboard.home"))

    pdf_buffer = generate_interview_pdf(report, session.get("username", "User"))

    return send_file(
        BytesIO(pdf_buffer),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"interview_report_{interview_id}.pdf",
    )
