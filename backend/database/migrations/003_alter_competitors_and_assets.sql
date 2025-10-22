-- Migration: Alter existing competitors and company_assets tables for RAG enhancement
-- Created: 2025-10-19

-- ============================================
-- ALTER COMPETITORS TABLE
-- ============================================

-- Add missing columns to competitors table
ALTER TABLE competitors
ADD COLUMN IF NOT EXISTS company_name VARCHAR(255),
ADD COLUMN IF NOT EXISTS linkedin_url VARCHAR(500),
ADD COLUMN IF NOT EXISTS industry VARCHAR(100),
ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT true;

-- Rename 'website' to align with our needs (if it exists)
-- We'll keep both website and linkedin_url for flexibility
-- ALTER TABLE competitors RENAME COLUMN website TO linkedin_url;

-- Update existing rows to have is_active = true
UPDATE competitors SET is_active = true WHERE is_active IS NULL;

-- ============================================
-- CREATE COMPETITOR_POSTS TABLE
-- ============================================

-- Create competitor_posts table (this is new)
CREATE TABLE IF NOT EXISTS competitor_posts (
    id SERIAL PRIMARY KEY,
    competitor_id INTEGER NOT NULL REFERENCES competitors(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    platform VARCHAR(50) DEFAULT 'linkedin',
    posted_date DATE,
    engagement_metrics JSONB,
    style_analysis JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ALTER COMPANY_ASSETS TABLE
-- ============================================

-- Add missing columns to company_assets table
ALTER TABLE company_assets
ADD COLUMN IF NOT EXISTS title VARCHAR(500),
ADD COLUMN IF NOT EXISTS content TEXT,
ADD COLUMN IF NOT EXISTS keywords TEXT[],
ADD COLUMN IF NOT EXISTS metadata JSONB,
ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT true;

-- Migrate existing data: use 'name' as title if title is null
UPDATE company_assets SET title = name WHERE title IS NULL;

-- Migrate existing data: use 'content_summary' as content if content is null
UPDATE company_assets SET content = COALESCE(content_summary, '') WHERE content IS NULL;

-- Update existing rows to have is_active = true
UPDATE company_assets SET is_active = true WHERE is_active IS NULL;

-- ============================================
-- CREATE INDEXES
-- ============================================

-- Indexes for competitors
CREATE INDEX IF NOT EXISTS idx_competitors_project_id ON competitors(project_id);
CREATE INDEX IF NOT EXISTS idx_competitors_is_active ON competitors(is_active);

-- Indexes for competitor_posts
CREATE INDEX IF NOT EXISTS idx_competitor_posts_competitor_id ON competitor_posts(competitor_id);
CREATE INDEX IF NOT EXISTS idx_competitor_posts_posted_date ON competitor_posts(posted_date DESC);

-- Indexes for company_assets
CREATE INDEX IF NOT EXISTS idx_company_assets_project_id ON company_assets(project_id);
CREATE INDEX IF NOT EXISTS idx_company_assets_asset_type ON company_assets(asset_type);
CREATE INDEX IF NOT EXISTS idx_company_assets_is_active ON company_assets(is_active);

-- GIN indexes for JSONB columns
CREATE INDEX IF NOT EXISTS idx_competitor_posts_style_analysis ON competitor_posts USING GIN (style_analysis);
CREATE INDEX IF NOT EXISTS idx_company_assets_metadata ON company_assets USING GIN (metadata);

-- GIN index for keyword array search
CREATE INDEX IF NOT EXISTS idx_company_assets_keywords ON company_assets USING GIN (keywords);

-- ============================================
-- UPDATE TRIGGERS
-- ============================================

-- Create or replace the update_updated_at function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add triggers for competitors (drop first if exists)
DROP TRIGGER IF EXISTS update_competitors_updated_at ON competitors;
CREATE TRIGGER update_competitors_updated_at
BEFORE UPDATE ON competitors
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Add triggers for company_assets (drop first if exists)
DROP TRIGGER IF EXISTS update_company_assets_updated_at ON company_assets;
CREATE TRIGGER update_company_assets_updated_at
BEFORE UPDATE ON company_assets
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- COMMENTS FOR DOCUMENTATION
-- ============================================

COMMENT ON TABLE competitors IS 'Stores competitor information for style analysis';
COMMENT ON TABLE competitor_posts IS 'Stores competitor posts for pattern analysis and differentiation';
COMMENT ON TABLE company_assets IS 'Stores company white papers, case studies, and other content assets for RAG context';
COMMENT ON COLUMN company_assets.asset_type IS 'Type: whitepaper, case_study, report, article, presentation';
COMMENT ON COLUMN company_assets.keywords IS 'Keywords for semantic matching with generation topics';
COMMENT ON COLUMN company_assets.title IS 'Asset title (migrated from name column)';
COMMENT ON COLUMN company_assets.content IS 'Full text content or summary (migrated from content_summary)';
