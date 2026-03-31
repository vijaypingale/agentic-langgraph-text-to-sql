import uuid
from pathlib import Path
import os

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from datetime import datetime

# ✅ Load mortgage_agentic_ai/.env reliably (important for OPENAI_API_KEY)
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# ✅ Import the function you need
from src.graph.workflow import build_graph

app = FastAPI(title="Mortgage Risk Agentic AI Backend")

# ✅ Build LangGraph once at startup
graph = build_graph()

# NEW: No more in-memory session store - using PostgreSQL checkpoints


class ChatRequest(BaseModel):
    session_id: str | None = None
    user_id: str | None = None  # NEW: Support multi-user sessions
    message: str

class ChatResponse(BaseModel):
    session_id: str
    answer: str

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    user_id = req.user_id or "anonymous"  # Default user if not provided
    
    # NEW: Create thread_id for multi-user support (user_id:session_id)
    thread_id = f"{user_id}:{session_id}"
    config = {"configurable": {"thread_id": thread_id}}
    
    # Initialize state for this request
    # Note: LangGraph checkpoints will automatically handle conversation history
    # NEW: Initialize schema from MCP server (needed for analytics agent)
    from src.tools.langgraph_tools import schema_lookup
    schema_result = schema_lookup.invoke({})
    
    state = {
        "session_id": session_id,
        "user_message": req.message,
        # "history" is no longer needed - checkpoints handle it
        "schema_text": schema_result,  # NEW: Populate from MCP server
    }

    # NEW: Invoke graph with checkpoint configuration
    # LangGraph will automatically load previous conversation state
    out = graph.invoke(state, config)

    # NEW: Save conversation to PostgreSQL for enterprise persistence
    try:
        from src.db.working_checkpoint_config import save_checkpoint_to_postgres
        checkpoint_data = {
            "session_id": session_id,
            "user_message": req.message,
            "assistant_response": out["final_answer"],
            "thread_id": thread_id,
            "timestamp": str(datetime.now()),
            "full_state": state,  # Include complete state
            "graph_output": out   # Include complete graph output
        }
        save_checkpoint_to_postgres(thread_id, f"checkpoint_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}", checkpoint_data)
    except Exception as e:
        # Don't fail the request if PostgreSQL save fails
        print(f"⚠️  Failed to save to PostgreSQL: {e}")

    return ChatResponse(session_id=session_id, answer=out["final_answer"])
