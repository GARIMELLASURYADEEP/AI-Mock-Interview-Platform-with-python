# Interview Guide — Explain This Project to Recruiters

## Resume-Ready Project Description

**AI-Powered Mock Interview & Skill Evaluation Platform**  
*Full Stack Developer | Personal Project*

Built a web-based mock interview platform where users practice technical and HR interviews with AI-generated questions and instant feedback. Developed using **Python Flask**, **SQLite**, **HTML/CSS/JavaScript**, and **Bootstrap**, with **OpenRouter API (DeepSeek)** for dynamic question generation and answer evaluation. Implemented user authentication with Flask sessions, interview dashboards with performance analytics, per-question timers, voice input, and PDF report downloads.

---

## Key Technical Concepts Used

| Concept | Where Used |
|---------|------------|
| REST-style API | `/api/interview/...` endpoints for AJAX |
| Session Authentication | Flask `session` for login state |
| SQLite CRUD | Basic INSERT, SELECT, UPDATE queries |
| Password Hashing | Werkzeug `generate_password_hash` |
| AI Integration | OpenAI client → OpenRouter API |
| Prompt Engineering | JSON-structured prompts for questions & evaluation |
| Frontend AJAX | `fetch()` for submit/complete without page reload |
| Responsive UI | Bootstrap grid + custom dark CSS |
| PDF Generation | ReportLab for interview reports |
| Web Speech API | Browser voice-to-text for answers |

---

## Architecture Explanation (Simple)

```
Browser (HTML/CSS/JS)
        ↓
Flask Routes (auth, dashboard, interview)
        ↓
Services (auth_service, interview_service, ai_service)
        ↓
SQLite Database + OpenRouter AI API
```

1. **User logs in** → Flask stores `user_id` in session cookie  
2. **Starts interview** → `interview_service` calls `ai_service` to generate 5 questions → saved in SQLite  
3. **Answers question** → JavaScript sends answer to `/api/.../submit` → AI evaluates → score saved  
4. **Finishes interview** → average score calculated → dashboard shows history  

---

## How to Explain to Recruiters (30-second pitch)

> "I built a mock interview web app for job practice. Users sign up, pick a role like Python Developer or HR, and the AI generates real interview questions. When they answer, another AI prompt scores them and gives feedback on strengths and weaknesses. I used Flask with SQLite for the backend, simple HTML and JavaScript on the frontend, and connected OpenRouter's DeepSeek model for the AI part. It also has a dashboard to track scores over time and download PDF reports."

---

## Possible Viva Questions & Answers

**Q: Why Flask instead of Django?**  
A: Flask is lighter and easier for a fresher project. I only needed sessions, a few routes, and SQLite — Django would add unnecessary complexity.

**Q: How does authentication work?**  
A: On login, I verify the password hash with Werkzeug, then store `user_id` in Flask's server-side session. Protected routes use a `@login_required` decorator that checks the session.

**Q: How do you call the AI API?**  
A: I use the `openai` Python package with `base_url` set to OpenRouter. I send system + user prompts and ask the model to return JSON. I parse the JSON to get questions or evaluation scores.

**Q: What if the AI returns invalid JSON?**  
A: I have a `parse_ai_json()` helper that strips markdown code blocks and regex-extracts JSON. If parsing fails, fallback questions and default scores are used.

**Q: Explain your database design.**  
A: Five tables — `users` for accounts, `interviews` for sessions, `interview_questions` for each question, `interview_results` for AI feedback per question, and `scores` for dashboard statistics.

**Q: How is the timer implemented?**  
A: Pure JavaScript `setInterval` counts down 2 minutes per question on the client. Time taken is sent to the server when submitting.

**Q: How does voice input work?**  
A: Browser's Web Speech API (`SpeechRecognition`) converts speech to text and fills the answer textarea. No backend needed for voice.

**Q: Security concerns?**  
A: Passwords are hashed, API key is in `.env` not in code, SQL uses parameterized queries to prevent injection, and sessions require login for protected pages.

**Q: What would you improve next?**  
A: Add email verification, role-based admin panel, more question types, and cache AI responses to reduce API calls.

---

## Screenshot Ideas for GitHub README

1. Login page — dark gradient auth card  
2. Dashboard — stats cards + score chart + recent interviews table  
3. New Interview — category dropdown + difficulty selector  
4. Interview room — question with timer and voice button  
5. AI feedback panel — score, strengths, weaknesses  
6. Results page — overall score circle + per-question breakdown  
7. PDF download sample  
