"""
Simple database wipe script that works without full app dependencies.
"""
import os
import sys

# Install supabase if needed
try:
    from supabase import create_client, Client
except ImportError:
    print("Installing supabase...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "supabase"])
    from supabase import create_client, Client

# Load environment variables
try:
    from dotenv import load_dotenv
except ImportError:
    print("Installing python-dotenv...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-dotenv"])
    from dotenv import load_dotenv

load_dotenv()

# Get Supabase credentials
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("[FAIL] Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in .env file")
    sys.exit(1)

# Create Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print("=" * 60)
print("DATABASE WIPE - This will delete ALL data!")
print("=" * 60)

# Ask for confirmation
confirm = input("\nType 'DELETE ALL' to confirm: ")
if confirm != "DELETE ALL":
    print("Cancelled.")
    sys.exit(0)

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
        print("\n[INFO] Database is already empty!")
        sys.exit(0)

    # Step 2: Stop all active scraping jobs
    print("\n2. Stopping all active scraping jobs...")

    # Get all executives with active scraping
    try:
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
                    "scraping_error": "Manually cancelled via wipe script"
                }).eq("id", exec_id).execute()

            print("   [OK] All scraping jobs cancelled!")
        else:
            print("   No active scraping jobs found")
    except Exception as e:
        print(f"   [WARN] Could not cancel scraping jobs: {e}")

    # Step 3: Delete generated posts (if table exists)
    print("\n3. Deleting all generated posts...")
    try:
        generated_posts = supabase.table("generated_posts").select("id", count="exact").execute()
        gen_count = generated_posts.count if hasattr(generated_posts, 'count') else len(generated_posts.data or [])
        if gen_count > 0:
            supabase.table("generated_posts").delete().gte("id", 0).execute()
            print(f"   [OK] Deleted {gen_count} generated posts")
        else:
            print(f"   [OK] No generated posts to delete")
    except Exception as e:
        print(f"   [INFO] generated_posts table may not exist or is empty")

    # Step 4: Delete all posts
    print("\n4. Deleting all executive posts...")
    if post_count > 0:
        try:
            # Supabase requires a filter, so we use a condition that matches all
            delete_posts = supabase.table("executive_posts").delete().gte("id", 0).execute()
            print(f"   [OK] Deleted {post_count} executive posts")
        except Exception as e:
            print(f"   [WARN] Error deleting posts: {e}")

    # Step 5: Delete all executives
    print("\n5. Deleting all executives...")
    if executive_count > 0:
        try:
            delete_execs = supabase.table("executives").delete().gte("id", 0).execute()
            print(f"   [OK] Deleted {executive_count} executives")
        except Exception as e:
            print(f"   [WARN] Error deleting executives: {e}")

    # Step 6: Delete all projects
    print("\n6. Deleting all projects...")
    if project_count > 0:
        try:
            delete_projects = supabase.table("projects").delete().gte("id", 0).execute()
            print(f"   [OK] Deleted {project_count} projects")
        except Exception as e:
            print(f"   [WARN] Error deleting projects: {e}")

    print("\n" + "=" * 60)
    print("[SUCCESS] DATABASE WIPED!")
    print("=" * 60)
    print(f"\nRemoved:")
    print(f"  - {project_count} projects")
    print(f"  - {executive_count} executives")
    print(f"  - {post_count} posts")
    print("\nYou can now start fresh with new projects.")

except Exception as e:
    print(f"\n[FAIL] ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
