-- Fix executive_posts table - DELETE OLD DATA and change types
-- Run in Supabase SQL Editor

-- Step 1: Delete all existing data (fresh start)
DELETE FROM executive_posts;

-- Step 2: Drop constraints
ALTER TABLE executive_posts DROP CONSTRAINT IF EXISTS executive_posts_executive_id_fkey;

-- Step 3: Drop the id column and recreate it as integer
ALTER TABLE executive_posts DROP COLUMN id;
ALTER TABLE executive_posts ADD COLUMN id SERIAL PRIMARY KEY;

-- Step 4: Drop executive_id and recreate as integer
ALTER TABLE executive_posts DROP COLUMN executive_id;
ALTER TABLE executive_posts ADD COLUMN executive_id INTEGER NOT NULL;

-- Step 5: Add back foreign key
ALTER TABLE executive_posts
ADD CONSTRAINT executive_posts_executive_id_fkey
FOREIGN KEY (executive_id) REFERENCES executives(id) ON DELETE CASCADE;

-- Step 6: Verify the table structure
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'executive_posts';
