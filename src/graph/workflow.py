from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.graph.nodes import (
    router_node, schema_node, analytics_agent_node,
    explain_node, data_issue_node
)
from src.db.working_checkpoint_config import get_checkpointer

def build_graph():
    """
    Enterprise-grade LangGraph workflow with PostgreSQL checkpoint persistence.
    Supports conversation history, workflow resumption, and multi-user sessions.
    
    Workflow: router -> (explain | data_issue | analytics_agent)
    The analytics_agent_node handles SQL operations using automatic function calling.
    """
    g = StateGraph(AgentState)

    g.add_node("router", router_node)
    g.add_node("analytics_agent", analytics_agent_node)
    g.add_node("explain", explain_node)
    g.add_node("data_issue", data_issue_node)

    g.set_entry_point("router")

    def route_decision(state):
        return state["route"]

    g.add_conditional_edges(
        "router",
        route_decision,
        {
            "explain": "explain",
            "data_issue": "data_issue",
            "analytics": "analytics_agent",
        },
    )

    # All paths end here
    g.add_edge("analytics_agent", END)
    g.add_edge("explain", END)
    g.add_edge("data_issue", END)

    # NEW: Add PostgreSQL checkpointer for enterprise-grade persistence
    checkpointer = get_checkpointer()
    return g.compile(checkpointer=checkpointer)
