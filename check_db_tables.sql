-- Quick check for LangGraph checkpoint tables
-- Run this in pgAdmin to see if tables exist

-- 1. Check if checkpoint tables exist
SELECT 
    table_name, 
    table_schema,
    CASE 
        WHEN table_name LIKE 'checkpoint%' THEN 'LangGraph Checkpoint Table'
        ELSE 'Other Table'
    END as table_type
FROM information_schema.tables 
WHERE table_schema = 'public' 
  AND (table_name LIKE 'checkpoint%' OR table_name IN ('loan', 'borrower', 'loan_performance', 'risk_scores'))
ORDER BY 
    CASE 
        WHEN table_name LIKE 'checkpoint%' THEN 1 
        ELSE 2 
    END,
    table_name;

-- 2. If checkpoint tables exist, show recent data
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'checkpoints' AND table_schema = 'public') THEN
        RAISE NOTICE '=== Checkpoint Tables Found ===';
        
        -- Show checkpoint count
        EXECUTE 'SELECT COUNT(*) FROM checkpoints' INTO checkpoint_count;
        RAISE NOTICE 'Total checkpoints: %', checkpoint_count;
        
        -- Show recent checkpoints (if any)
        IF checkpoint_count > 0 THEN
            RAISE NOTICE 'Recent checkpoints:';
            FOR record IN 
                SELECT thread_id, checkpoint_id, created_at 
                FROM checkpoints 
                ORDER BY created_at DESC 
                LIMIT 5
            LOOP
                RAISE NOTICE '  - Thread: %, Checkpoint: %, Time: %', 
                    record.thread_id, record.checkpoint_id, record.created_at;
            END LOOP;
        END IF;
        
    ELSE
        RAISE NOTICE '=== No Checkpoint Tables Found ===';
        RAISE NOTICE 'LangGraph is using Memory checkpointer (fallback)';
    END IF;
END $$;
