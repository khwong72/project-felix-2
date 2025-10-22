-- Migration: Add scraping status fields to executives table
-- Date: 2025-01-18
-- Description: Adds fields to track LinkedIn post scraping status for each executive

-- Add scraping status columns
ALTER TABLE executives
ADD COLUMN IF NOT EXISTS scraping_status TEXT DEFAULT NULL,
ADD COLUMN IF NOT EXISTS scraping_error TEXT DEFAULT NULL,
ADD COLUMN IF NOT EXISTS posts_scraped_count INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS last_scraped_at TIMESTAMP WITH TIME ZONE DEFAULT NULL;

-- Add comments for documentation
COMMENT ON COLUMN executives.scraping_status IS 'Status of LinkedIn scraping: pending, in_progress, completed, failed';
COMMENT ON COLUMN executives.scraping_error IS 'Error message if scraping failed';
COMMENT ON COLUMN executives.posts_scraped_count IS 'Number of posts successfully scraped';
COMMENT ON COLUMN executives.last_scraped_at IS 'Timestamp of last successful scrape';

-- Create index for faster queries by scraping status
CREATE INDEX IF NOT EXISTS idx_executives_scraping_status ON executives(scraping_status);

-- Update existing rows to have NULL status (not pending) so they don't get auto-scraped
UPDATE executives
SET scraping_status = NULL
WHERE scraping_status IS NULL;
