# OpenRouter API — Debugging Guide

## Quick test

1. Start Flask:
   ```powershell
   cd ai-mock-interview
   .\venv\Scripts\activate
   python app.py
   ```

2. Open in browser: **http://127.0.0.1:5000/api/ai/status**

   You should see:
   ```json
   {
     "api_key_set": true,
     "model": "deepseek/deepseek-v4-flash:free",
     "connected": true,
     "message": "OpenRouter connected successfully"
   }
   ```

3. Run test script:
   ```powershell
   .\venv\Scripts\python test_api.py
   ```

## Terminal log messages

| Log | Meaning |
|-----|---------|
| `[InterviewAI] API key loaded` | .env file read correctly |
| `[InterviewAI] Calling OpenRouter model` | Request sent |
| `[InterviewAI] OpenRouter API call successful` | AI responded |
| `[InterviewAI] AI evaluation complete - Score: X/10` | Real AI feedback |
| `[InterviewAI ERROR] ...` | Something failed — read the line below it |
| Full traceback | Python error details |

## Common fixes

### "AI evaluation was unavailable"
- Restart Flask after changing `.env`
- Run: `pip install -U "openai>=1.60.0" httpx`
- Start a **new** interview (old answers used fallback)

### `proxies` error
```powershell
pip install -U openai httpx
```

### API key missing
Create `.env` in project root:
```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
FLASK_DEBUG=True
```

### Slow responses
Free tier can take 30–90 seconds. Wait for loading overlay.

## Model (do not change unless needed)

```
deepseek/deepseek-v4-flash:free
```

Base URL: `https://openrouter.ai/api/v1`
