-- Migration: Add competitors and company_assets tables for RAG enhancement
-- Created: 2025-10-19

-- Create competitors table to store competitor posts for style analysis
CREATE TABLE IF NOT EXISTS competitors (
    id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    company_name VARCHAR(255),
    linkedin_url VARCHAR(500),
    industry VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create competitor_posts table to store competitor content
CREATE TABLE IF NOT EXISTS competitor_posts (
    id SERIAL PRIMARY KEY,
    competitor_id INTEGER NOT NULL REFERENCES competitors(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    platform VARCHAR(50) DEFAULT 'linkedin',
    posted_date DATE,
    engagement_metrics JSONB,
    style_analysis JSONB,  -- Stores analyzed style patterns
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create company_assets table to store white papers, case studies, etc.
CREATE TABLE IF NOT EXISTS company_assets (
    id SERIAL PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    asset_type VARCHAR(50) NOT NULL,  -- 'whitepaper', 'case_study', 'report', 'article', 'presentation'
    content TEXT NOT NULL,  -- Full text content or summary
    url VARCHAR(1000),
    keywords TEXT[],  -- Array of keywords for relevance matching
    metadata JSONB,  -- Additional metadata (author, date, target_audience, etc.)
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_competitors_project_id ON competitors(project_id);
CREATE INDEX IF NOT EXISTS idx_competitors_is_active ON competitors(is_active);
CREATE INDEX IF NOT EXISTS idx_competitor_posts_competitor_id ON competitor_posts(competitor_id);
CREATE INDEX IF NOT EXISTS idx_competitor_posts_posted_date ON competitor_posts(posted_date DESC);
CREATE INDEX IF NOT EXISTS idx_company_assets_project_id ON company_assets(project_id);
CREATE INDEX IF NOT EXISTS idx_company_assets_asset_type ON company_assets(asset_type);
CREATE INDEX IF NOT EXISTS idx_company_assets_is_active ON company_assets(is_active);

-- Add GIN index for JSONB columns for faster queries
CREATE INDEX IF NOT EXISTS idx_competitor_posts_style_analysis ON competitor_posts USING GIN (style_analysis);
CREATE INDEX IF NOT EXISTS idx_company_assets_metadata ON company_assets USING GIN (metadata);

-- Add GIN index for keyword array search
CREATE INDEX IF NOT EXISTS idx_company_assets_keywords ON company_assets USING GIN (keywords);

-- Add update trigger for updated_at columns
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_competitors_updated_at BEFORE UPDATE ON competitors
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_company_assets_updated_at BEFORE UPDATE ON company_assets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Add comments for documentation
COMMENT ON TABLE competitors IS 'Stores competitor information for style analysis';
COMMENT ON TABLE competitor_posts IS 'Stores competitor posts for pattern analysis and differentiation';
COMMENT ON TABLE company_assets IS 'Stores company white papers, case studies, and other content assets for RAG context';
COMMENT ON COLUMN company_assets.asset_type IS 'Type: whitepaper, case_study, report, article, presentation';
COMMENT ON COLUMN company_assets.keywords IS 'Keywords for semantic matching with generation topics';
