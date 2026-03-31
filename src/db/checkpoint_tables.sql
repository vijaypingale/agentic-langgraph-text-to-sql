-- LangGraph Checkpoint Tables for PostgreSQL
-- These tables are automatically created by LangGraph, but included here for reference
-- and for manual creation if preferred

-- 1. Main checkpoints table - stores workflow state snapshots
CREATE TABLE IF NOT EXISTS checkpoints (
    thread_id VARCHAR(255) NOT NULL,
    checkpoint_id VARCHAR(255) NOT NULL,
    checkpoint_data JSONB NOT NULL,
    metadata JSONB,
    parent_checkpoint_id VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (thread_id, checkpoint_id)
);

-- 2. Checkpoint writes table - stores write operations
CREATE TABLE IF NOT EXISTS checkpoint_writes (
    thread_id VARCHAR(255) NOT NULL,
    checkpoint_id VARCHAR(255) NOT NULL,
    task_id VARCHAR(255) NOT NULL,
    channel VARCHAR(255) NOT NULL,
    value JSONB NOT NULL,
    type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (thread_id, checkpoint_id, task_id, channel)
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_checkpoints_thread_id ON checkpoints(thread_id);
CREATE INDEX IF NOT EXISTS idx_checkpoints_created_at ON checkpoints(created_at);
CREATE INDEX IF NOT EXISTS idx_checkpoint_writes_thread_id ON checkpoint_writes(thread_id);

-- Optional: Add comments for documentation
COMMENT ON TABLE checkpoints IS 'LangGraph workflow checkpoints storing state snapshots';
COMMENT ON TABLE checkpoint_writes IS 'LangGraph checkpoint write operations for state updates';

-- Optional: Create a dedicated schema for better organization
-- Uncomment below if you want to use a separate schema
/*
CREATE SCHEMA IF NOT EXISTS langgraph;

-- Move tables to langgraph schema
ALTER TABLE checkpoints SET SCHEMA langgraph;
ALTER TABLE checkpoint_writes SET SCHEMA langgraph;

-- Update indexes for new schema
DROP INDEX IF EXISTS idx_checkpoints_thread_id;
DROP INDEX IF EXISTS idx_checkpoints_created_at;
DROP INDEX IF EXISTS idx_checkpoint_writes_thread_id;

CREATE INDEX idx_checkpoints_thread_id ON langgraph.checkpoints(thread_id);
CREATE INDEX idx_checkpoints_created_at ON langgraph.checkpoints(created_at);
CREATE INDEX idx_checkpoint_writes_thread_id ON langgraph.checkpoint_writes(thread_id);
*/
