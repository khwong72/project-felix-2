-- Migration: Add multi-platform support and company tags
-- Date: 2025-10-20
-- Description: Adds platform fields for Twitter/X support, company tags for topic generation, and platform-specific metadata

-- Add tags field to projects table for storing company topics/themes
ALTER TABLE projects
ADD COLUMN IF NOT EXISTS tags JSONB DEFAULT NULL;

-- Add twitter_url to executives table
ALTER TABLE executives
ADD COLUMN IF NOT EXISTS twitter_url VARCHAR(500) DEFAULT NULL;

-- Add platform field to executive_posts table (if not exists)
-- This stores which platform the post came from (linkedin, twitter, etc.)
ALTER TABLE executive_posts
ADD COLUMN IF NOT EXISTS platform VARCHAR(50) DEFAULT 'linkedin';

-- Add platform field to generated_posts table
-- This stores which platform the generated post is intended for
ALTER TABLE generated_posts
ADD COLUMN IF NOT EXISTS platform VARCHAR(50) DEFAULT 'linkedin';

-- Add scheduled_for field to generated_posts table (if it doesn't exist)
-- This stores when the post should be published
ALTER TABLE generated_posts
ADD COLUMN IF NOT EXISTS scheduled_for TIMESTAMP WITH TIME ZONE DEFAULT NULL;

-- Add comments for documentation
COMMENT ON COLUMN projects.tags IS 'Company topics/themes extracted from Perplexity (e.g., ["stablecoins", "crypto", "DeFi"])';
COMMENT ON COLUMN executives.twitter_url IS 'Twitter/X profile URL for the executive';
COMMENT ON COLUMN executive_posts.platform IS 'Source platform for the post: linkedin, twitter, etc.';
COMMENT ON COLUMN generated_posts.platform IS 'Target platform for the generated post: linkedin, twitter, etc.';
COMMENT ON COLUMN generated_posts.scheduled_for IS 'When the post should be published (for scheduling)';

-- Create indexes for faster platform-based queries
CREATE INDEX IF NOT EXISTS idx_executive_posts_platform ON executive_posts(platform);
CREATE INDEX IF NOT EXISTS idx_generated_posts_platform ON generated_posts(platform);
CREATE INDEX IF NOT EXISTS idx_generated_posts_scheduled ON generated_posts(scheduled_for) WHERE scheduled_for IS NOT NULL;

-- Add GIN index for tags JSONB column for faster array queries
CREATE INDEX IF NOT EXISTS idx_projects_tags ON projects USING GIN (tags);

-- Add constraint to ensure valid platform values
ALTER TABLE executive_posts
DROP CONSTRAINT IF EXISTS check_executive_posts_platform;

ALTER TABLE executive_posts
ADD CONSTRAINT check_executive_posts_platform
CHECK (platform IN ('linkedin', 'twitter', 'facebook', 'instagram', 'other'));

ALTER TABLE generated_posts
DROP CONSTRAINT IF EXISTS check_generated_posts_platform;

ALTER TABLE generated_posts
ADD CONSTRAINT check_generated_posts_platform
CHECK (platform IN ('linkedin', 'twitter', 'facebook', 'instagram', 'other'));
