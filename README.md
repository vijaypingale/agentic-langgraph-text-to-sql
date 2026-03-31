# Mortgage Risk Early Warning – Agentic AI (Natual Language → SQL → Results)

This PoC provides a chat-based analytics assistant for a mortgage risk dataset.

## What it does
- Streamlit chat UI
- FastAPI backend
- LangGraph multi-agent workflow:
  - Router (analytics vs explain vs data issue)
  - SQL Generator (Text-to-SQL)
  - SQL Validator (SELECT-only guardrails)
  - Executor (runs SQL)
  - Summarizer (business-friendly result)
- MCP server (Python) exposing tools:
  - schema_lookup
  - query_postgres_select (SELECT-only)

## Prerequisites
- Python 3.10+
- Postgres running locally
- Tables created:
  - loan
  - borrower
  - loan_performance
  - risk_scores

## Setup
1) Create venv and install deps:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
