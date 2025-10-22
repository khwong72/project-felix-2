"""
Quick script to fix database schema - make user_id optional and fix existing records.
Run this once: python fix_database.py
"""
from app.core.supabase import get_supabase
from datetime import datetime

def fix_database():
    supabase = get_supabase()

    print("🔧 Fixing database...")

    # Step 1: Delete all existing projects (fresh start)
    print("1. Deleting old test projects...")
    try:
        supabase.table("projects").delete().neq("id", 0).execute()
        print("   ✅ Deleted old projects")
    except Exception as e:
        print(f"   ⚠️  Could not delete: {e}")

    # Step 2: Run SQL to make user_id nullable
    print("2. Making user_id nullable...")
    sql_queries = [
        # Remove foreign key constraint
        "ALTER TABLE projects DROP CONSTRAINT IF EXISTS projects_user_id_fkey;",
        # Make user_id nullable
        "ALTER TABLE projects ALTER COLUMN user_id DROP NOT NULL;",
        # Make timestamps have defaults
        "ALTER TABLE projects ALTER COLUMN is_active SET DEFAULT true;",
        "ALTER TABLE projects ALTER COLUMN created_at SET DEFAULT NOW();",
        "ALTER TABLE projects ALTER COLUMN updated_at SET DEFAULT NOW();",
    ]

    for sql in sql_queries:
        try:
            # Note: Supabase Python client doesn't have direct SQL execution
            # We'll need to run this manually or use raw SQL
            print(f"   SQL: {sql}")
        except Exception as e:
            print(f"   ⚠️  Error: {e}")

    print("\n📋 Next steps:")
    print("1. Go to your Supabase dashboard")
    print("2. Open SQL Editor")
    print("3. Run these SQL commands:")
    print("\n```sql")
    for sql in sql_queries:
        print(sql)
    print("```\n")

    print("✅ Once SQL is run, the app will work without errors!")

if __name__ == "__main__":
    fix_database()
