# InterviewAI — AI-Powered Mock Interview Platform

[![GitHub](https://img.shields.io/badge/GitHub-Repository-black?logo=github)](https://github.com/GARIMELLASURYADEEP/AI-Mock-Interview-Platform-with-python)

A full-stack mock interview and skill evaluation platform built for **fresher software developer portfolios**. Practice technical and HR interviews with AI-generated questions, instant scoring, and detailed feedback.

**Repository:** [github.com/GARIMELLASURYADEEP/AI-Mock-Interview-Platform-with-python](https://github.com/GARIMELLASURYADEEP/AI-Mock-Interview-Platform-with-python)

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey)
![AI](https://img.shields.io/badge/AI-OpenRouter-purple)

---

## Features

- **User Authentication** — Signup, login, logout with Flask sessions
- **5 Interview Categories** — Java, Python, Full Stack, HR, DSA
- **3 Difficulty Levels** — Easy, Medium, Hard
- **AI Question Generation** — Dynamic questions via OpenRouter (DeepSeek)
- **AI Answer Evaluation** — Score, feedback, strengths, weaknesses, suggestions
- **Dashboard** — History, stats, progress chart, category breakdown
- **Bonus** — Per-question timer, voice input, PDF report download, loading animations

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, JavaScript, Bootstrap 5 |
| Backend | Python Flask |
| Database | SQLite |
| AI | OpenRouter API (deepseek/deepseek-v4-flash:free) |
| PDF | ReportLab |

---

## Project Structure

```
ai-mock-interview/
├── app.py                 # Main entry point
├── config.py              # Configuration & .env loading
├── requirements.txt
├── .env.example
├── database/
│   └── schema.sql         # SQLite table definitions
├── models/
│   └── database.py        # DB connection helpers
├── routes/
│   ├── auth_routes.py     # Login, signup, logout
│   ├── dashboard_routes.py
│   └── interview_routes.py
├── services/
│   ├── auth_service.py
│   ├── interview_service.py
│   └── ai_service.py      # OpenRouter integration
├── utils/
│   ├── decorators.py
│   ├── helpers.py
│   └── pdf_generator.py
├── templates/             # HTML pages
├── static/
│   ├── css/style.css
│   └── js/
└── INTERVIEW_GUIDE.md     # Resume & viva Q&A
```

---

## Quick Start (VS Code)

### 1. Prerequisites

- Python 3.10 or higher
- pip

### 2. Setup

```bash
# Navigate to project folder
cd ai-mock-interview

# Create virtual environment (recommended)
python -m venv venv

# Activate venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from example)
copy .env.example .env
```

### 3. Configure API Key

Edit `.env` and add your OpenRouter API key:

```
OPENROUTER_API_KEY=your_key_here
SECRET_KEY=any-random-secret-string
FLASK_DEBUG=True
```

Get a free API key at: https://openrouter.ai/keys

### 4. Run the Application

```bash
python app.py
```

Open in browser: **http://127.0.0.1:5000**

### 5. First Use

1. Click **Sign up** and create an account  
2. Login → **Dashboard**  
3. Click **Start Interview** → choose category & difficulty  
4. Answer questions → submit → see AI feedback  
5. View results and **Download PDF**

---

## API Integration Guide

### OpenRouter Setup

- **Base URL:** `https://openrouter.ai/api/v1`
- **Model:** `deepseek/deepseek-v4-flash:free`
- **Library:** `openai` (OpenAI-compatible format)

### How It Works (`services/ai_service.py`)

1. **Generate Questions** — Sends category + difficulty to AI, expects JSON with question list  
2. **Evaluate Answer** — Sends question + user answer, expects JSON with score and feedback  
3. **Follow-up** — Optional deeper question based on previous answer  

### Example Prompt Flow

```
System: You are an expert technical interviewer...
User: Generate 5 questions for Python Developer, Medium difficulty...
→ AI returns JSON → saved to SQLite
```

### Fallback Mode

If API key is missing or API fails, the app uses built-in fallback questions and default scores so you can still demo the project.

---

## Database Tables

| Table | Purpose |
|-------|---------|
| `users` | User accounts |
| `interviews` | Interview sessions |
| `interview_questions` | Questions per session |
| `interview_results` | AI evaluation per answer |
| `scores` | Aggregated scores for dashboard |

Database file: `database/interview.db` (auto-created on first run)

---

## Screenshots (Add to GitHub)

Recommended screenshots for your README:

1. `screenshots/login.png` — Auth page  
2. `screenshots/dashboard.png` — Stats & chart  
3. `screenshots/interview.png` — Active interview with timer  
4. `screenshots/feedback.png` — AI evaluation panel  
5. `screenshots/results.png` — Final results  

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` from project folder |
| AI not working | Check `.env` has valid `OPENROUTER_API_KEY` |
| Database error | Delete `database/interview.db` and restart app |
| Voice not working | Use Chrome/Edge; requires HTTPS or localhost |
| Port in use | Change port in `app.py`: `app.run(port=5001)` |

---

## For Interviews & Resume

See **[INTERVIEW_GUIDE.md](INTERVIEW_GUIDE.md)** for:

- Resume-ready project description  
- Technical concepts explained  
- Viva questions & answers  
- 30-second recruiter pitch  
- Architecture diagram explanation  

---

## License

MIT — Free to use for learning and portfolio projects.

---

## Author

Built as a fresher-level full stack portfolio project demonstrating Flask, SQLite, AI integration, and modern frontend UI.

**Author:** [GARIMELLASURYADEEP](https://github.com/GARIMELLASURYADEEP)
