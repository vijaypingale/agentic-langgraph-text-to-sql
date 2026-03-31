"""
Simple test to verify PostgreSQL connection and create checkpoint tables manually
"""

import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

def test_connection():
    """Test PostgreSQL connection"""
    try:
        conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "postgres"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", "admin")
        )
        print("✅ PostgreSQL connection successful")
        return conn
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None

def create_checkpoint_tables():
    """Create checkpoint tables manually"""
    conn = test_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cur:
            # Create checkpoints table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS checkpoints (
                    thread_id VARCHAR(255) NOT NULL,
                    checkpoint_id VARCHAR(255) NOT NULL,
                    checkpoint_data JSONB NOT NULL,
                    metadata JSONB,
                    parent_checkpoint_id VARCHAR(255),
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    PRIMARY KEY (thread_id, checkpoint_id)
                )
            """)
            
            # Create checkpoint_writes table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS checkpoint_writes (
                    thread_id VARCHAR(255) NOT NULL,
                    checkpoint_id VARCHAR(255) NOT NULL,
                    task_id VARCHAR(255) NOT NULL,
                    channel VARCHAR(255) NOT NULL,
                    value JSONB NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    PRIMARY KEY (thread_id, checkpoint_id, task_id, channel)
                )
            """)
            
            # Create indexes
            cur.execute("CREATE INDEX IF NOT EXISTS idx_checkpoints_thread_id ON checkpoints(thread_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_checkpoints_created_at ON checkpoints(created_at)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_checkpoint_writes_thread_id ON checkpoint_writes(thread_id)")
            
            conn.commit()
            print("✅ Checkpoint tables created successfully")
            return True
            
    except Exception as e:
        print(f"❌ Table creation failed: {e}")
        return False
    finally:
        conn.close()

def verify_tables():
    """Verify tables exist"""
    conn = test_connection()
    if not conn:
        return False
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('checkpoints', 'checkpoint_writes')
            """)
            tables = [row[0] for row in cur.fetchall()]
            
            print(f"📋 Found tables: {tables}")
            
            if 'checkpoints' in tables and 'checkpoint_writes' in tables:
                print("✅ Both checkpoint tables exist")
                return True
            else:
                print("⚠️  Missing checkpoint tables")
                return False
                
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 PostgreSQL Checkpoint Table Setup")
    print("=" * 40)
    
    # Test connection
    if test_connection():
        # Create tables
        if create_checkpoint_tables():
            # Verify tables
            verify_tables()
            print("\n🎉 PostgreSQL checkpoint setup complete!")
        else:
            print("\n❌ Failed to create tables")
    else:
        print("\n❌ Cannot connect to database")
