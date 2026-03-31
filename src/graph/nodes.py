from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain.agents import create_openai_tools_agent, AgentExecutor

from src.tools.langgraph_tools import schema_lookup, query_postgres_select
from src.tools.sql_guardrails import validate_select_only

def _llm():
    # Keep temperature low for SQL stability
    # return ChatOpenAI(model="gpt-5-nano")
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.1)


def router_node(state):
    """
    Classify the user request using LLM for better accuracy:
    - analytics: needs SQL + DB results
    - explain: user asks "why/how/what is" about metrics or risk meaning
    - data_issue: user complains about wrong results, missing data, etc.
    """
    llm = _llm()
    user_msg = state["user_message"]
    
    # Initialize messages if not present
    if "messages" not in state:
        state["messages"] = [HumanMessage(content=user_msg)]
    
    system = SystemMessage(content="""
    You are a router for a mortgage risk analytics system. Classify the user request into one of these categories:
    - "analytics": User wants data, numbers, statistics, or information about loans/risk scores
    - "explain": User asks "why", "how", "what is" about concepts, metrics, or business meaning
    - "data_issue": User complains about wrong results, missing data, inconsistencies, or data quality
    
    Respond with ONLY the category name: analytics, explain, or data_issue
    """)
    
    human = HumanMessage(content=f"User request: {user_msg}")
    response = llm.invoke([system, human])
    
    route = response.content.strip().lower()
    if route not in ["analytics", "explain", "data_issue"]:
        route = "analytics"  # default fallback
    
    state["route"] = route
    return state

def schema_node(state):
    """
    Pull schema using LangGraph tool calling.
    """
    schema_result = schema_lookup.invoke({})
    state["schema_text"] = schema_result
    return state

def analytics_agent_node(state):
    """
    LangGraph agent that automatically handles SQL generation, validation, and execution.
    This node uses OpenAI function calling to decide when to use tools.
    """
    llm = _llm()
    user_msg = state["user_message"]
    schema_text = state["schema_text"]
    
    # Create a tools-enabled agent
    tools = [schema_lookup, query_postgres_select]
    llm_with_tools = llm.bind_tools(tools)
    
    system = SystemMessage(content=f"""
You are a mortgage risk analytics assistant with access to database tools.
Your task is to answer the user's question by:
1. Understanding their request
2. Using the schema_lookup tool to get database structure if needed
3. Generating appropriate SELECT queries and using query_postgres_select tool
4. Providing a clear, business-friendly summary

Rules:
- Only generate SELECT queries (no INSERT, UPDATE, DELETE)
- Use LIMIT for large result sets
- Explain results in business terms
- If there are errors, suggest fixes

Available tables: loan, borrower, loan_performance, risk_scores

Current schema context: {schema_text}
""")
    
    messages = [system] + state.get("messages", [HumanMessage(content=user_msg)])
    
    # Let the agent decide which tools to use and when
    response = llm_with_tools.invoke(messages)
    
    # Handle tool calls if any
    if response.tool_calls:
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            if tool_name == "schema_lookup":
                result = schema_lookup.invoke({})
                state["schema_text"] = result
                messages.append(AIMessage(content=f"Schema retrieved: {result}"))
                
            elif tool_name == "query_postgres_select":
                query = tool_args["query"]
                # Validate before execution
                validation_error = validate_select_only(query)
                if validation_error:
                    state["validation_error"] = validation_error
                    state["query_result"] = {"ok": False, "error": validation_error}
                else:
                    result = query_postgres_select.invoke({"query": query})
                    state["generated_sql"] = query
                    state["query_result"] = result
                    messages.append(AIMessage(content=f"Query executed: {result}"))
    
    # Get final response without tools
    final_response = llm.invoke(messages + [
        SystemMessage(content="Based on the tool results above, provide a clear business-friendly answer to the user's original question.")
    ])
    
    state["final_answer"] = final_response.content
    state["messages"] = messages + [final_response]
    
    return state

def summarizer_node(state):
    """
    Summarize DB results into business language.
    """
    llm = _llm()
    user_msg = state["user_message"]
    result = state.get("query_result", {})

    # Handle tool error cleanly
    if not result.get("ok", False):
        state["final_answer"] = f"Query could not be executed: {result.get('error')}"
        return state

    # Keep output concise. Return top rows + explanation.
    rows = result.get("rows", [])
    cols = result.get("columns", [])

    system = SystemMessage(content="""
You are a mortgage risk analytics assistant.
Explain results in simple business language.
If rows are long, summarize key findings and show only a small sample.
""")
    human = HumanMessage(content=f"""
User asked: {user_msg}

Columns: {cols}
Rows (sample up to 10): {rows[:10]}

Now produce:
1) 2-4 bullet insights
2) A small table-like preview (max 10 rows) in markdown
""")

    resp = llm.invoke([system, human])
    state["final_answer"] = resp.content
    return state

def explain_node(state):
    """
    For 'explain' route, no SQL needed. Provide conceptual explanation.
    """
    llm = _llm()
    user_msg = state["user_message"]
    messages = state.get("messages", [HumanMessage(content=user_msg)])

    system = SystemMessage(content="""
Explain mortgage risk concepts in simple terms.
Avoid heavy jargon. Use examples.
Be helpful and educational.
""")
    
    resp = llm.invoke([system] + messages)
    state["final_answer"] = resp.content
    state["messages"] = messages + [resp]
    return state

def data_issue_node(state):
    """
    For data issues, suggest checks and optionally run a quick sanity query.
    Enhanced with LLM for better debugging suggestions.
    """
    llm = _llm()
    user_msg = state["user_message"]
    messages = state.get("messages", [HumanMessage(content=user_msg)])

    system = SystemMessage(content="""
You are a data quality analyst for mortgage risk data.
Help users debug data issues by:
1. Suggesting common data quality checks
2. Recommending verification queries
3. Explaining potential causes of discrepancies
Be specific and actionable.
""")
    
    resp = llm.invoke([system] + messages)
    state["final_answer"] = resp.content
    state["messages"] = messages + [resp]
    return state
