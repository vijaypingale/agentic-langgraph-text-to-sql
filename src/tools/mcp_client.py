import os
import requests
from dotenv import load_dotenv

load_dotenv()

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "http://127.0.0.1:9000")

def mcp_schema_lookup():
    resp = requests.post(f"{MCP_BASE_URL}/schema_lookup", json={}, timeout=30)
    resp.raise_for_status()
    return resp.json()

def mcp_query_select(query: str):
    resp = requests.post(
        f"{MCP_BASE_URL}/query_postgres_select",
        json={"query": query},
        timeout=60
    )
    resp.raise_for_status()
    return resp.json()
