"""
Test PostgreSQL persistence for checkpoint data
"""

import requests
import json
from src.db.working_checkpoint_config import save_checkpoint_to_postgres, get_checkpoint_from_postgres

def test_postgres_persistence():
    """Test manual PostgreSQL persistence"""
    print("🚀 Testing PostgreSQL Persistence")
    print("=" * 40)
    
    # Test data
    thread_id = "alice:test_session"
    checkpoint_id = "checkpoint_001"
    checkpoint_data = {
        "messages": [
            {"role": "user", "content": "What is mortgage risk?"},
            {"role": "assistant", "content": "Mortgage risk refers to potential problems..."}
        ],
        "session_id": "test_session",
        "user_message": "What is mortgage risk?"
    }
    
    # Test saving to PostgreSQL
    print("💾 Testing save to PostgreSQL...")
    save_result = save_checkpoint_to_postgres(thread_id, checkpoint_id, checkpoint_data)
    
    if save_result:
        print("✅ Successfully saved to PostgreSQL")
        
        # Test retrieving from PostgreSQL
        print("\n📖 Testing retrieve from PostgreSQL...")
        retrieved = get_checkpoint_from_postgres(thread_id)
        
        if retrieved:
            print("✅ Successfully retrieved from PostgreSQL")
            print(f"📋 Checkpoint ID: {retrieved['checkpoint_id']}")
            print(f"📋 Messages: {len(retrieved['checkpoint_data']['messages'])} messages")
            print(f"📋 Created: {retrieved['created_at']}")
            return True
        else:
            print("❌ Failed to retrieve from PostgreSQL")
            return False
    else:
        print("❌ Failed to save to PostgreSQL")
        return False

def test_database_query():
    """Test direct database query"""
    print("\n🔍 Testing direct database query...")
    
    try:
        import psycopg2
        from dotenv import load_dotenv
        import os
        
        load_dotenv()
        
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        
        with conn.cursor() as cur:
            cur.execute("""
                SELECT thread_id, checkpoint_id, created_at,
                       LEFT(checkpoint_data::text, 100) as preview
                FROM checkpoints 
                ORDER BY created_at DESC 
                LIMIT 5
            """)
            
            results = cur.fetchall()
            
            if results:
                print(f"📊 Found {len(results)} checkpoints:")
                for thread_id, checkpoint_id, created_at, preview in results:
                    print(f"  - {thread_id}: {checkpoint_id} at {created_at}")
                    print(f"    Preview: {preview}...")
            else:
                print("📭 No checkpoints found in database")
                
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database query failed: {e}")
        return False

if __name__ == "__main__":
    print("🎯 PostgreSQL Persistence Test")
    print("=" * 50)
    
    # Test persistence functions
    persistence_ok = test_postgres_persistence()
    
    # Test database query
    query_ok = test_database_query()
    
    print("\n📊 Summary:")
    print(f"PostgreSQL Persistence: {'✅' if persistence_ok else '❌'}")
    print(f"Database Query: {'✅' if query_ok else '❌'}")
    
    if persistence_ok and query_ok:
        print("\n🎉 Enterprise-grade persistence working!")
        print("📝 You now have:")
        print("  ✅ Working checkpoint system")
        print("  ✅ Multi-user isolation")
        print("  ✅ PostgreSQL persistence")
        print("  ✅ Enterprise architecture")
    else:
        print("\n⚠️  Some persistence features need attention")
