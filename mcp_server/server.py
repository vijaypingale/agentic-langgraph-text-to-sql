"""
Tool Server (MCP-style) for Mortgage Risk PoC
---------------------------------------------
Your environment doesn't have FastMCP (mcp.server.fastmcp), so we implement
a simple HTTP tool server with FastAPI.

It exposes two endpoints:
- POST /schema_lookup
- POST /query_postgres_select

This keeps the same idea as MCP: tools are hosted separately and callable
by your agent app.

Later, if you install a FastMCP-compatible SDK, you can swap this server out.
"""

import os
import re
from typing import Any, Dict

import psycopg2
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("PG_HOST", "localhost")
DB_PORT = int(os.getenv("PG_PORT", "5432"))
DB_NAME = os.getenv("PG_DB", "postgres")
DB_USER = os.getenv("PG_USER", "postgres")
DB_PASSWORD = os.getenv("PG_PASSWORD", "postgres")

ALLOWED_TABLES = {"loan", "borrower", "loan_performance", "risk_scores"}

app = FastAPI(title="Mortgage Tool Server")

@app.get("/")
def home():
    return {"message": "Mortgage Tool Server running. Use /health, /schema_lookup, /query_postgres_select"}


def _get_conn():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )

def _is_select_only(sql: str) -> bool:
    if not sql:
        return False
    s = sql.strip().lower()

    if not (s.startswith("select") or s.startswith("with")):
        return False

    # block multiple statements
    if ";" in s:
        return False

    blocked = r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke)\b"
    if re.search(blocked, s):
        return False

    return True

class QueryRequest(BaseModel):
    query: str

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/schema_lookup")
def schema_lookup() -> Dict[str, Any]:
    sql = """
    SELECT table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name IN ('loan', 'borrower', 'loan_performance', 'risk_scores')
    ORDER BY table_name, ordinal_position;
    """
    with _get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()

    # Return as simple JSON
    result = {}
    for table_name, column_name, data_type in rows:
        result.setdefault(table_name, []).append({"column": column_name, "type": data_type})
    return {"ok": True, "schema": result}

@app.post("/query_postgres_select")
def query_postgres_select(req: QueryRequest) -> Dict[str, Any]:
    query = req.query

    if not _is_select_only(query):
        return {"ok": False, "error": "Only a single SELECT (or WITH...SELECT) query is allowed. No semicolons."}

    with _get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            cols = [d[0] for d in cur.description]
            data = cur.fetchall()

    rows = [dict(zip(cols, r)) for r in data]
    return {"ok": True, "columns": cols, "rows": rows}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9000, reload=False)
