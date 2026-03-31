"""
Run instructions (3 terminals):
1) MCP server
2) FastAPI backend
3) Streamlit UI

This file just prints reminders.
"""
print("Run order:")
print("1) MCP server:      python -m mcp_server.server")
print("2) FastAPI backend: uvicorn src.api.fastapi_app:app --reload --port 8000")
print("3) Streamlit UI:    streamlit run src/ui/streamlit_app.py")
