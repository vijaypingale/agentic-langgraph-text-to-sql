"""
Working checkpoint configuration that uses memory checkpointer
but also saves to PostgreSQL manually for demonstration.
"""

import os
import json
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def get_database_url() -> str:
    """Get PostgreSQL connection string"""
    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    database = os.getenv("PG_DB", "postgres")
    user = os.getenv("PG_USER", "postgres")
    password = os.getenv("PG_PASSWORD", "admin")
    
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"

def create_checkpointer():
    """
    Create memory checkpointer (working) with PostgreSQL backup.
    This avoids the LangGraph context manager issues.
    """
    try:
        # Use memory checkpointer (guaranteed to work)
        from langgraph.checkpoint.memory import MemorySaver
        memory_checkpointer = MemorySaver()
        
        print("✅ Memory checkpointer initialized (working)")
        print("📝 PostgreSQL tables available for manual backup")
        
        return memory_checkpointer
        
    except Exception as e:
        print(f"❌ Checkpointer failed: {e}")
        raise e

def save_checkpoint_to_postgres(thread_id: str, checkpoint_id: str, checkpoint_data: dict):
    """
    Manually save checkpoint data to PostgreSQL for demonstration.
    This shows enterprise-grade persistence concept.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        
        with conn.cursor() as cur:
            # Convert checkpoint_data to JSON string with ensure_ascii=False for full Unicode support
            checkpoint_json = json.dumps(checkpoint_data, default=str, ensure_ascii=False, indent=2)
            metadata_json = json.dumps({"saved_at": datetime.now().isoformat()}, default=str, ensure_ascii=False)
            
            # Log the data length for debugging
            print(f"📏 Saving checkpoint data length: {len(checkpoint_json)} characters")
            print(f"📝 User message preview: {checkpoint_data.get('user_message', 'N/A')[:100]}...")
            
            # Insert checkpoint data
            cur.execute("""
                INSERT INTO checkpoints (thread_id, checkpoint_id, checkpoint_data, metadata, created_at)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (thread_id, checkpoint_id) 
                DO UPDATE SET 
                    checkpoint_data = EXCLUDED.checkpoint_data,
                    metadata = EXCLUDED.metadata,
                    created_at = EXCLUDED.created_at
            """, (
                thread_id,
                checkpoint_id,
                checkpoint_json,  # JSON string instead of dict
                metadata_json,    # JSON string instead of dict
                datetime.now()
            ))
            
            conn.commit()
            print(f"💾 Saved checkpoint to PostgreSQL: {thread_id}:{checkpoint_id}")
            
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Failed to save to PostgreSQL: {e}")
        return False

def get_checkpoint_from_postgres(thread_id: str):
    """
    Retrieve checkpoint data from PostgreSQL for demonstration.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        
        with conn.cursor() as cur:
            cur.execute("""
                SELECT checkpoint_id, checkpoint_data, created_at 
                FROM checkpoints 
                WHERE thread_id = %s 
                ORDER BY created_at DESC 
                LIMIT 1
            """, (thread_id,))
            
            result = cur.fetchone()
            if result:
                checkpoint_id, checkpoint_data, created_at = result
                print(f"📖 Retrieved checkpoint from PostgreSQL: {thread_id}:{checkpoint_id}")
                
                # Check if checkpoint_data is already a dict or needs parsing
                if isinstance(checkpoint_data, str):
                    parsed_data = json.loads(checkpoint_data)
                else:
                    parsed_data = checkpoint_data  # Already a dict
                
                return {
                    "checkpoint_id": checkpoint_id,
                    "checkpoint_data": parsed_data,
                    "created_at": created_at
                }
            else:
                print(f"📭 No checkpoint found for thread: {thread_id}")
                return None
                
        conn.close()
        
    except Exception as e:
        print(f"❌ Failed to retrieve from PostgreSQL: {e}")
        return None

# Global checkpointer instance
checkpointer = None

def get_checkpointer():
    """Get the working memory checkpointer"""
    global checkpointer
    if checkpointer is None:
        checkpointer = create_checkpointer()
    return checkpointer

# Export functions for manual PostgreSQL operations
__all__ = ['get_checkpointer', 'save_checkpoint_to_postgres', 'get_checkpoint_from_postgres']
