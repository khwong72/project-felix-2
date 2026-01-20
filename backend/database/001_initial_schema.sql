-- Initial database schema for Flywheel MVP
-- Run this in your Supabase SQL Editor to create all required tables
-- Created: 2025-11-17

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pgvector extension for embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- ============= USERS TABLE =============
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email TEXT UNIQUE NOT NULL,
    api_key TEXT UNIQUE NOT NULL,
    tier TEXT DEFAULT 'free',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= PROJECTS TABLE =============
CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,  -- Nullable for no-auth mode
    name TEXT NOT NULL,
    description TEXT,
    tags JSONB,  -- Company topics/themes
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= EXECUTIVES TABLE =============
CREATE TABLE IF NOT EXISTS executives (
    id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    title TEXT,
    linkedin_url TEXT,
    twitter_url TEXT,
    bio TEXT,
    default_style TEXT,
    style_presets JSONB,  -- Style configuration
    voice_metadata JSONB,  -- Cached voice analysis
    is_active BOOLEAN DEFAULT true,
    -- Scraping status fields
    scraping_status TEXT,  -- pending, in_progress, completed, failed
    scraping_error TEXT,
    posts_scraped_count INTEGER DEFAULT 0,
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= EXECUTIVE_POSTS TABLE (Sample posts for voice training) =============
CREATE TABLE IF NOT EXISTS executive_posts (
    id SERIAL PRIMARY KEY,
    executive_id INTEGER NOT NULL REFERENCES executives(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    platform TEXT DEFAULT 'linkedin',
    posted_date DATE,
    engagement_metrics JSONB,  -- likes, comments, shares
    embedding vector(1536),  -- OpenAI embeddings for RAG
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= GENERATED_POSTS TABLE =============
CREATE TABLE IF NOT EXISTS generated_posts (
    id SERIAL PRIMARY KEY,
    executive_id INTEGER NOT NULL REFERENCES executives(id) ON DELETE CASCADE,
    topic TEXT,
    content TEXT NOT NULL,
    hook TEXT,  -- Opening hook/headline
    platform TEXT DEFAULT 'linkedin',
    status TEXT DEFAULT 'DRAFT',  -- DRAFT, PUBLISHED, ARCHIVED, QUEUED
    content_mode TEXT DEFAULT 'CREATE_FOR_YOU',  -- CREATE_FOR_YOU, AUTOMATIC_NEWS, QUEUE
    confidence_score DECIMAL(3, 2),  -- 0.00 to 1.00
    burstiness_score DECIMAL(4, 2),  -- Sentence variety score
    research_data JSONB,  -- Raw research data
    research_sources JSONB,  -- Array of sources from Perplexity
    fact_check_results JSONB,  -- Fact checking results
    style_issues JSONB,  -- Style validation issues
    scheduled_for TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= CITATIONS TABLE =============
CREATE TABLE IF NOT EXISTS citations (
    id SERIAL PRIMARY KEY,
    post_id INTEGER NOT NULL REFERENCES generated_posts(id) ON DELETE CASCADE,
    claim TEXT NOT NULL,
    source_url TEXT,
    confidence DECIMAL(3, 2),  -- 0.00 to 1.00
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= COST_TRACKING TABLE =============
CREATE TABLE IF NOT EXISTS cost_tracking (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID,  -- NULL for no-auth mode
    operation TEXT,  -- voice_analysis, research, generation, fact_check, etc.
    tokens_used INTEGER,
    cost_usd DECIMAL(10, 6),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============= INDEXES FOR PERFORMANCE =============

-- Projects indexes
CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects(user_id);
CREATE INDEX IF NOT EXISTS idx_projects_is_active ON projects(is_active);

-- Executives indexes
CREATE INDEX IF NOT EXISTS idx_executives_project_id ON executives(project_id);
CREATE INDEX IF NOT EXISTS idx_executives_is_active ON executives(is_active);
CREATE INDEX IF NOT EXISTS idx_executives_scraping_status ON executives(scraping_status);

-- Executive posts indexes
CREATE INDEX IF NOT EXISTS idx_executive_posts_executive_id ON executive_posts(executive_id);
CREATE INDEX IF NOT EXISTS idx_executive_posts_platform ON executive_posts(platform);

-- Generated posts indexes
CREATE INDEX IF NOT EXISTS idx_generated_posts_executive_id ON generated_posts(executive_id);
CREATE INDEX IF NOT EXISTS idx_generated_posts_status ON generated_posts(status);
CREATE INDEX IF NOT EXISTS idx_generated_posts_platform ON generated_posts(platform);
CREATE INDEX IF NOT EXISTS idx_generated_posts_content_mode ON generated_posts(content_mode);
CREATE INDEX IF NOT EXISTS idx_generated_posts_scheduled_for ON generated_posts(scheduled_for);

-- Citations indexes
CREATE INDEX IF NOT EXISTS idx_citations_post_id ON citations(post_id);

-- Cost tracking indexes
CREATE INDEX IF NOT EXISTS idx_cost_tracking_user_id ON cost_tracking(user_id);
CREATE INDEX IF NOT EXISTS idx_cost_tracking_operation ON cost_tracking(operation);
CREATE INDEX IF NOT EXISTS idx_cost_tracking_created_at ON cost_tracking(created_at);

-- ============= VECTOR SIMILARITY INDEX =============
-- For fast similarity search on embeddings
CREATE INDEX IF NOT EXISTS idx_executive_posts_embedding ON executive_posts 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- ============= ROW LEVEL SECURITY (Optional - disabled for no-auth mode) =============
-- Uncomment these if you enable authentication in the future

-- ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
-- CREATE POLICY "Users can view their own projects" ON projects FOR SELECT USING (auth.uid() = user_id);
-- CREATE POLICY "Users can create their own projects" ON projects FOR INSERT WITH CHECK (auth.uid() = user_id);
-- CREATE POLICY "Users can update their own projects" ON projects FOR UPDATE USING (auth.uid() = user_id);
-- CREATE POLICY "Users can delete their own projects" ON projects FOR DELETE USING (auth.uid() = user_id);

-- ============= TRIGGERS FOR UPDATED_AT =============

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to tables with updated_at
CREATE TRIGGER update_projects_updated_at BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_executives_updated_at BEFORE UPDATE ON executives
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_generated_posts_updated_at BEFORE UPDATE ON generated_posts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============= COMPLETE =============
-- Schema created successfully!
-- You can now start using the Flywheel application.


