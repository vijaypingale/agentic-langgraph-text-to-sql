"""
Debug script to test checkpointer initialization
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_checkpointer():
    """Test checkpointer initialization directly"""
    print("🔍 Testing checkpointer initialization...")
    
    try:
        from src.db.checkpoint_config_v2 import get_checkpointer
        checkpointer = get_checkpointer()
        
        print(f"✅ Checkpointer type: {type(checkpointer)}")
        
        if hasattr(checkpointer, 'conn'):
            print(f"✅ Connection: {checkpointer.conn}")
        
        return True
        
    except Exception as e:
        print(f"❌ Checkpointer error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_connection():
    """Test database connection directly"""
    print("\n🔍 Testing database connection...")
    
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
            cur.execute("SELECT version()")
            version = cur.fetchone()[0]
            print(f"✅ PostgreSQL connected: {version[:50]}...")
            
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

def test_backend_health():
    """Test backend health"""
    print("\n🔍 Testing backend health...")
    
    try:
        import requests
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print(f"❌ Backend returned: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend not reachable: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Checkpointer Debug Script")
    print("=" * 40)
    
    # Test database connection
    db_ok = test_database_connection()
    
    # Test checkpointer
    check_ok = test_checkpointer()
    
    # Test backend
    backend_ok = test_backend_health()
    
    print("\n📊 Summary:")
    print(f"Database: {'✅' if db_ok else '❌'}")
    print(f"Checkpointer: {'✅' if check_ok else '❌'}")
    print(f"Backend: {'✅' if backend_ok else '❌'}")
    
    if db_ok and check_ok and backend_ok:
        print("\n🎉 Everything looks good! Try running the test again.")
    else:
        print("\n⚠️  Fix the issues above before testing checkpoints.")
