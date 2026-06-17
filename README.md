# Cherry AI Research Assistant

AI-powered research analyst built with:

- Hermes Agent
- Gemini
- Firecrawl
- Tavily
- GitHub
- Hugging Face
- ArXiv

Cherry continuously monitors:

- AI News
- LLM Releases
- Agentic AI
- RAG
- Research Papers
- GitHub Repositories

and generates:

- Daily Reports
- Weekly Reports
- Monthly Reports
- HTML Email Digests

---

## Features

✅ AI News Monitoring

✅ GitHub Trending Tracking

✅ Hugging Face Model Tracking

✅ ArXiv Paper Tracking

✅ Change Detection

✅ Email Reports

✅ Streamlit Dashboard

---

## Architecture

[diagram here]

---

## Installation

pip install -r requirements.txt

cp .env.example .env

python run.py

---

## Dashboard

streamlit run dashboard/app.


Internet Sources
      │
      ▼

 ┌─────────────┐
 │ Collectors  │
 └─────────────┘

      │

      ▼

 ┌─────────────┐
 │ Normalizer  │
 └─────────────┘

      │

      ▼

 ┌─────────────┐
 │ SQLite DB   │
 └─────────────┘

      │

      ▼

 ┌─────────────┐
 │ Hermes      │
 │ Gemini      │
 └─────────────┘

      │

      ▼

 ┌─────────────┐
 │ Reports     │
 └─────────────┘

      │

      ├── Email
      ├── Dashboard
      └── HTML Reports