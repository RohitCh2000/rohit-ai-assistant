# Rohit AI Assistant (Streamlit version)

A small ChatGPT-like app for recruiter calls and interviews. Free to run on
Streamlit Community Cloud. One public link works on phone and laptop.
The Groq API key is a **server secret** — never in this code, never in the
browser.

## Deploy (free)

1. Put these files in a GitHub repo, for example `rohit-ai-assistant`:
   `streamlit_app.py`, `requirements.txt`, this `README.md`
2. Go to share.streamlit.io and sign in with GitHub
3. New app → pick the repo → Main file path: `streamlit_app.py` → Deploy
4. In the app: **⋮ → Settings → Secrets**, add:
   ```
   GROQ_API_KEY = "your fresh key from console.groq.com"
   ```
   Save — the app restarts by itself with the full LLM on.
5. Open the app's public link (`....streamlit.app`) on any device.

## Local run

```bash
pip install -r requirements.txt
mkdir -p .streamlit
echo 'GROQ_API_KEY = "your_key"' > .streamlit/secrets.toml
streamlit run streamlit_app.py
```

Without the secret the app opens in demo mode with a few saved answers.

## Notes

- Model: `llama-3.3-70b-versatile` on Groq (fast), automatic fallback model.
- Answers are grounded only in Rohit's verified resume facts in the system
  prompt in `streamlit_app.py`, including his never-claim list and honest
  bridge lines. His email, phone, and home ZIP are NOT in the app.
- Anyone with the public link can chat with it. In Streamlit Cloud you can
  later set the app to private / viewer-restricted if you want.
