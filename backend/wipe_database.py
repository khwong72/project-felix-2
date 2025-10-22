"""
Wipe all projects and stop all scraping jobs.
This will delete all data from the database.
"""
import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Try to import dependencies
try:
    from app.core.supabase import get_supabase
    from app.core.logging import logger
except ImportError as e:
    print(f"Error: Could not import app modules: {e}")
    print("Make sure you're in the backend directory and dependencies are installed.")
    sys.exit(1)


async def wipe_database():
    """Delete all projects, executives, and posts from the database."""
    supabase = get_supabase()

    print("=" * 60)
    print("DATABASE WIPE - This will delete ALL data!")
    print("=" * 60)

    # Ask for confirmation
    confirm = input("\nType 'DELETE ALL' to confirm: ")
    if confirm != "DELETE ALL":
        print("Cancelled.")
        return

    print("\nStarting cleanup...")

    try:
        # Step 1: Get count of current data
        print("\n1. Checking current data...")

        projects_result = supabase.table("projects").select("id", count="exact").execute()
        executives_result = supabase.table("executives").select("id", count="exact").execute()
        posts_result = supabase.table("executive_posts").select("id", count="exact").execute()

        project_count = projects_result.count if hasattr(projects_result, 'count') else len(projects_result.data or [])
        executive_count = executives_result.count if hasattr(executives_result, 'count') else len(executives_result.data or [])
        post_count = posts_result.count if hasattr(posts_result, 'count') else len(posts_result.data or [])

        print(f"   - Projects: {project_count}")
        print(f"   - Executives: {executive_count}")
        print(f"   - Posts: {post_count}")

        if project_count == 0 and executive_count == 0 and post_count == 0:
            print("\nDatabase is already empty!")
            return

        # Step 2: Stop all active scraping jobs
        print("\n2. Stopping all active scraping jobs...")

        # Get all executives with active scraping
        active_scrapes = supabase.table("executives").select("id, name, scraping_status").in_(
            "scraping_status", ["pending", "in_progress"]
        ).execute()

        if active_scrapes.data and len(active_scrapes.data) > 0:
            print(f"   Found {len(active_scrapes.data)} active scraping jobs")

            for exec_data in active_scrapes.data:
                exec_id = exec_data["id"]
                exec_name = exec_data["name"]
                status = exec_data["scraping_status"]

                print(f"   - Cancelling scrape for: {exec_name} (status: {status})")

                # Update status to cancelled
                supabase.table("executives").update({
                    "scraping_status": "failed",
                    "scraping_error": "Manually cancelled via wipe_database.py"
                }).eq("id", exec_id).execute()

            print("   All scraping jobs cancelled!")
        else:
            print("   No active scraping jobs found")

        # Step 3: Delete all posts
        print("\n3. Deleting all posts...")
        if post_count > 0:
            delete_posts = supabase.table("executive_posts").delete().neq("id", 0).execute()
            print(f"   Deleted {post_count} posts")

        # Step 4: Delete all executives (will cascade delete posts if any remain)
        print("\n4. Deleting all executives...")
        if executive_count > 0:
            delete_execs = supabase.table("executives").delete().neq("id", 0).execute()
            print(f"   Deleted {executive_count} executives")

        # Step 5: Delete all projects
        print("\n5. Deleting all projects...")
        if project_count > 0:
            delete_projects = supabase.table("projects").delete().neq("id", 0).execute()
            print(f"   Deleted {project_count} projects")

        print("\n" + "=" * 60)
        print("✓ DATABASE WIPED SUCCESSFULLY!")
        print("=" * 60)
        print("\nAll data has been deleted:")
        print(f"  - {project_count} projects removed")
        print(f"  - {executive_count} executives removed")
        print(f"  - {post_count} posts removed")
        print("\nYou can now start fresh with new projects.")

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        logger.error(f"Error wiping database: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(wipe_database())
