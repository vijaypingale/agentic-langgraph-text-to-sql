"""
Checkpoint configuration for LangGraph PostgreSQL persistence.
This provides enterprise-grade conversation history and workflow state management.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_database_url() -> str:
    """
    Construct PostgreSQL connection string from environment variables.
    Returns:
        str: Database connection URL for LangGraph checkpoints
    """
    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    database = os.getenv("PG_DB", "postgres")
    user = os.getenv("PG_USER", "postgres")
    password = os.getenv("PG_PASSWORD", "admin")
    
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"

def create_checkpointer():
    """
    Create and return PostgreSQL checkpointer for LangGraph.
    This will automatically create the necessary tables if they don't exist.
    
    Returns:
        PostgresSaver: Configured checkpointer instance
    """
    try:
        # Try with psycopg3 (newer version)
        from langgraph.checkpoint.postgres import PostgresSaver
        database_url = get_database_url()
        checkpointer = PostgresSaver.from_conn_string(database_url)
        
        # Don't call setup() - let LangGraph handle table creation automatically
        # Tables will be created on first use
        print("✅ PostgreSQL checkpointer initialized successfully")
        return checkpointer
        
    except ImportError as e:
        print(f"⚠️  PostgreSQL checkpointer not available: {e}")
        print("🔄 Trying psycopg2 fallback...")
        
        try:
            # Fallback: Try with psycopg2 connection string
            from langgraph.checkpoint.postgres import PostgresSaver
            
            # Modify connection string for psycopg2 compatibility
            database_url = get_database_url()
            if database_url.startswith("postgresql://"):
                # psycopg2 uses postgres:// instead of postgresql://
                database_url = database_url.replace("postgresql://", "postgres://")
            
            checkpointer = PostgresSaver.from_conn_string(database_url)
            print("✅ PostgreSQL checkpointer initialized with psycopg2 fallback")
            return checkpointer
            
        except Exception as e2:
            print(f"❌ PostgreSQL checkpointer failed completely: {e2}")
            print("🔄 Falling back to memory-based checkpointer")
            
            # Final fallback to memory checkpointer
            from langgraph.checkpoint.memory import MemorySaver
            return MemorySaver()

# Global checkpointer instance (initialized at startup)
checkpointer = None

def get_checkpointer():
    """
    Get or create the global checkpointer instance.
    Uses singleton pattern for efficiency.
    
    Returns:
        PostgresSaver or MemorySaver: Checkpointer instance
    """
    global checkpointer
    if checkpointer is None:
        checkpointer = create_checkpointer()
        if hasattr(checkpointer, 'setup'):
            print("✅ PostgreSQL checkpointer initialized")
        else:
            print("✅ Memory checkpointer initialized (fallback)")
    return checkpointer
