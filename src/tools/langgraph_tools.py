from langchain_core.tools import tool
from src.tools.mcp_client import mcp_schema_lookup, mcp_query_select


# logging
# evaluate
# 

@tool
def schema_lookup() -> str:
    """
    Get the database schema including table names, column names, and relationships.
    Use this when you need to understand the database structure before writing SQL queries.
    Returns schema information for tables: loan, borrower, loan_performance, risk_scores.
    """
    result = mcp_schema_lookup()
    return str(result)

@tool
def query_postgres_select(query: str) -> dict:
    """
    Execute a SELECT query on the mortgage risk database.
    Only SELECT queries are allowed for safety.
    
    Args:
        query (str): SQL SELECT query to execute
        
    Returns:
        dict: Query results with columns and rows, or error information
    """
    result = mcp_query_select(query)
    return result
