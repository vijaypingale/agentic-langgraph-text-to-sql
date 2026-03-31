"""
Alternative checkpoint configuration using psycopg2 (same as MCP server)
This ensures compatibility with your existing PostgreSQL setup.
"""

import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_database_url() -> str:
    """
    Construct PostgreSQL connection string from environment variables.
    Uses postgres:// format for psycopg2 compatibility.
    Returns:
        str: Database connection URL for LangGraph checkpoints
    """
    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    database = os.getenv("PG_DB", "postgres")
    user = os.getenv("PG_USER", "postgres")
    password = os.getenv("PG_PASSWORD", "admin")
    
    return f"postgres://{user}:{password}@{host}:{port}/{database}"

def test_connection():
    """Test PostgreSQL connection using same method as MCP server"""
    try:
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        conn.close()
        print("✅ PostgreSQL connection test successful")
        return True
    except Exception as e:
        print(f"❌ PostgreSQL connection test failed: {e}")
        return False

def create_checkpointer():
    """
    Create and return PostgreSQL checkpointer for LangGraph.
    Uses psycopg2-compatible connection string.
    """
    if not test_connection():
        print("🔄 Falling back to memory-based checkpointer")
        from langgraph.checkpoint.memory import MemorySaver
        return MemorySaver()
    
    try:
        from langgraph.checkpoint.postgres import PostgresSaver
        
        # Use postgres:// format for psycopg2 compatibility
        database_url = get_database_url()
        print(f"🔗 Connecting to: {database_url}")
        
        # Don't enter the context - just use the checkpointer directly
        # LangGraph will manage the connection internally
        checkpointer = PostgresSaver.from_conn_string(database_url)
        
        print("✅ PostgreSQL checkpointer initialized successfully")
        print("📝 Checkpoint tables will be created on first use")
        return checkpointer
        
    except Exception as e:
        print(f"❌ PostgreSQL checkpointer failed: {e}")
        print("🔄 Falling back to memory-based checkpointer")
        
        from langgraph.checkpoint.memory import MemorySaver
        return MemorySaver()

# Global checkpointer instance
checkpointer = None

def get_checkpointer():
    """
    Get or create the global checkpointer instance.
    """
    global checkpointer
    if checkpointer is None:
        checkpointer = create_checkpointer()
    return checkpointer
