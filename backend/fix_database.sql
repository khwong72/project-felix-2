-- Fix Flywheel database to work without authentication
-- Run these commands in your Supabase SQL Editor

-- Step 1: Remove foreign key constraint on user_id
ALTER TABLE projects DROP CONSTRAINT IF EXISTS projects_user_id_fkey;

-- Step 2: Make user_id nullable
ALTER TABLE projects ALTER COLUMN user_id DROP NOT NULL;

-- Step 3: Add defaults for required fields
ALTER TABLE projects ALTER COLUMN is_active SET DEFAULT true;
ALTER TABLE projects ALTER COLUMN created_at SET DEFAULT NOW();
ALTER TABLE projects ALTER COLUMN updated_at SET DEFAULT NOW();

-- Step 4: Update existing records with NULL values
UPDATE projects
SET
    is_active = COALESCE(is_active, true),
    created_at = COALESCE(created_at, NOW()),
    updated_at = COALESCE(updated_at, NOW())
WHERE is_active IS NULL OR created_at IS NULL OR updated_at IS NULL;

-- Step 5: Clean up - delete test projects (optional)
-- DELETE FROM projects WHERE name LIKE '%test%' OR name LIKE '%Test%';
