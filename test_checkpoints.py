"""
Test script to verify checkpoint functionality
"""

import requests
import json

def test_checkpoint_feature():
    """Test multi-user checkpoint functionality"""
    
    base_url = "http://localhost:8000"
    
    # Test User 1 - First Message
    print("🧪 Testing User 1 (alice) - First message...")
    response1 = requests.post(f"{base_url}/chat", json={
        "user_id": "alice",
        "session_id": "test1", 
        "message": "What is mortgage risk?"
    })
    
    if response1.status_code == 200:
        result1 = response1.json()
        print(f"✅ User 1 Response: {result1['answer'][:100]}...")
    else:
        print(f"❌ User 1 Error: {response1.status_code}")
        return
    
    # Test User 1 - Second Message (should remember context)
    print("\n🧪 Testing User 1 (alice) - Follow-up message...")
    response2 = requests.post(f"{base_url}/chat", json={
        "user_id": "alice",
        "session_id": "test1",
        "message": "Can you explain more about that?"
    })
    
    if response2.status_code == 200:
        result2 = response2.json()
        print(f"✅ User 1 Follow-up: {result2['answer'][:100]}...")
    else:
        print(f"❌ User 1 Follow-up Error: {response2.status_code}")
    
    # Test User 2 - Should be isolated
    print("\n🧪 Testing User 2 (bob) - Should be isolated...")
    response3 = requests.post(f"{base_url}/chat", json={
        "user_id": "bob",
        "session_id": "test1",
        "message": "What did we discuss before?"
    })
    
    if response3.status_code == 200:
        result3 = response3.json()
        print(f"✅ User 2 Response: {result3['answer'][:100]}...")
        # Should NOT mention alice's conversation
        if "mortgage risk" in result3['answer'].lower():
            print("⚠️  User 2 might be seeing User 1's context (isolation issue)")
        else:
            print("✅ User 2 properly isolated from User 1")
    else:
        print(f"❌ User 2 Error: {response3.status_code}")

def check_database_tables():
    """Check if checkpoint tables exist in database"""
    print("\n🔍 Checking database tables...")
    
    try:
        import psycopg2
        from dotenv import load_dotenv
        import os
        
        load_dotenv()
        
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=os.getenv("PG_PORT", "5432"),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' AND table_name LIKE 'checkpoint%'
            """)
            tables = cur.fetchall()
            
            if tables:
                print(f"✅ Checkpoint tables found: {[t[0] for t in tables]}")
                
                # Check checkpoint data
                cur.execute("SELECT COUNT(*) FROM checkpoints")
                count = cur.fetchone()[0]
                print(f"📊 Total checkpoints: {count}")
                
                if count > 0:
                    cur.execute("""
                        SELECT thread_id, checkpoint_id, created_at 
                        FROM checkpoints 
                        ORDER BY created_at DESC 
                        LIMIT 5
                    """)
                    recent = cur.fetchall()
                    print("📋 Recent checkpoints:")
                    for thread_id, checkpoint_id, created_at in recent:
                        print(f"  - {thread_id}: {checkpoint_id} at {created_at}")
            else:
                print("⚠️  No checkpoint tables found - using memory checkpointer")
                
        conn.close()
        
    except Exception as e:
        print(f"❌ Database check failed: {e}")

if __name__ == "__main__":
    print("🚀 Testing LangGraph Checkpoint Feature")
    print("=" * 50)
    
    # Test API functionality
    test_checkpoint_feature()
    
    # Check database
    check_database_tables()
    
    print("\n✨ Test complete!")
