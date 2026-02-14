-- DSA Problem Database Schema

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS problems (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    platform TEXT NOT NULL,
    url TEXT UNIQUE NOT NULL,
    problem_description TEXT,
    
    -- Core categorization
    primary_concept TEXT,
    secondary_concepts TEXT[],
    difficulty TEXT,
    pattern_type TEXT,
    
    -- Learning metadata
    core_template TEXT,
    when_to_use TEXT,
    when_not_to_use TEXT,
    time_complexity TEXT,
    space_complexity TEXT,
    common_traps TEXT,
    concept_dependencies TEXT[],
    
    -- Additional metadata
    tags TEXT[],
    acceptance_rate DECIMAL,
    likes INTEGER,
    dislikes INTEGER,
    
    -- Embeddings for RAG
    embedding VECTOR(1536),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_platform ON problems(platform);
CREATE INDEX IF NOT EXISTS idx_difficulty ON problems(difficulty);
CREATE INDEX IF NOT EXISTS idx_primary_concept ON problems(primary_concept);
CREATE INDEX IF NOT EXISTS idx_pattern_type ON problems(pattern_type);

-- Vector similarity search index (using HNSW for approximate nearest neighbor)
CREATE INDEX IF NOT EXISTS idx_embedding ON problems USING hnsw (embedding vector_cosine_ops);

-- GIN index for array fields
CREATE INDEX IF NOT EXISTS idx_secondary_concepts ON problems USING GIN(secondary_concepts);
CREATE INDEX IF NOT EXISTS idx_tags ON problems USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_concept_dependencies ON problems USING GIN(concept_dependencies);
