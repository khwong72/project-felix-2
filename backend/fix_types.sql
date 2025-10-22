-- Fix type mismatches - change UUIDs to integers
-- Run in Supabase SQL Editor

-- Fix executive_posts table - change executive_id from UUID to integer
-- First drop the foreign key
ALTER TABLE executive_posts DROP CONSTRAINT IF EXISTS executive_posts_executive_id_fkey;

-- Change the column type
ALTER TABLE executive_posts ALTER COLUMN executive_id TYPE integer USING executive_id::text::integer;

-- Change id from UUID to integer (generate sequence)
CREATE SEQUENCE IF NOT EXISTS executive_posts_id_seq;
ALTER TABLE executive_posts ALTER COLUMN id TYPE integer USING nextval('executive_posts_id_seq');
ALTER TABLE executive_posts ALTER COLUMN id SET DEFAULT nextval('executive_posts_id_seq');

-- Add back the foreign key
ALTER TABLE executive_posts
ADD CONSTRAINT executive_posts_executive_id_fkey
FOREIGN KEY (executive_id) REFERENCES executives(id) ON DELETE CASCADE;
