"""
Generate PDF interview report using ReportLab.
Simple layout suitable for beginners.
"""
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def generate_interview_pdf(report, username):
    """Create PDF bytes from interview report data."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#6366f1"),
    )

    interview = report["interview"]
    story.append(Paragraph("AI Mock Interview Report", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Candidate: <b>{username}</b>", styles["Normal"]))
    story.append(Paragraph(f"Category: {interview['category']}", styles["Normal"]))
    story.append(Paragraph(f"Difficulty: {interview['difficulty']}", styles["Normal"]))
    story.append(
        Paragraph(f"Average Score: {interview.get('total_score', 'N/A')}/10", styles["Normal"])
    )
    story.append(Spacer(1, 20))

    for i, q in enumerate(report["questions"], 1):
        story.append(Paragraph(f"Question {i}", styles["Heading2"]))
        story.append(Paragraph(q.get("question_text", ""), styles["Normal"]))
        story.append(Spacer(1, 6))
        story.append(
            Paragraph(f"<b>Your Answer:</b> {q.get('user_answer') or 'No answer'}", styles["Normal"])
        )
        story.append(Spacer(1, 6))

        if q.get("score") is not None:
            story.append(Paragraph(f"<b>Score:</b> {q['score']}/10", styles["Normal"]))
            story.append(Paragraph(f"<b>Feedback:</b> {q.get('feedback', '')}", styles["Normal"]))
            story.append(Paragraph(f"<b>Strengths:</b> {q.get('strengths', '')}", styles["Normal"]))
            story.append(
                Paragraph(f"<b>Improve:</b> {q.get('suggestions', '')}", styles["Normal"])
            )
        story.append(Spacer(1, 16))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
