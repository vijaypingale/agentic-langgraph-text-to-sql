from typing import TypedDict, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

class AgentState(TypedDict, total=False):
    session_id: str
    user_message: str
    messages: List[BaseMessage]  # LangGraph message history
    
    route: str  # "analytics" | "explain" | "data_issue"
    schema_text: str

    generated_sql: str
    validation_error: Optional[str]

    query_result: Optional[Dict[str, Any]]
    final_answer: str

    # Tool calling state
    tool_calls: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]
