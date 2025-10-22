-- Add voice_metadata column to executives table
-- This stores the detailed voice profile analysis for each executive
-- Run in Supabase SQL Editor

ALTER TABLE executives
ADD COLUMN IF NOT EXISTS voice_metadata JSONB DEFAULT NULL;

-- Add comment to describe the column
COMMENT ON COLUMN executives.voice_metadata IS 'Detailed voice profile analysis including tone markers, sentence structure, vocabulary patterns, and formatting preferences';

-- Verify the column was added
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_name = 'executives'
ORDER BY ordinal_position;
