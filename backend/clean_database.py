"""
Clean database - Delete all projects, executives, posts, and generated content.
"""
import os
import sys

try:
    from supabase import create_client, Client
    from dotenv import load_dotenv
except ImportError:
    print("Installing dependencies...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "supabase", "python-dotenv"])
    from supabase import create_client, Client
    from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("[ERROR] Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in .env")
    sys.exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print("=" * 70)
print("  DATABASE CLEANUP - Delete All Projects and Voices")
print("=" * 70)

confirm = input("\nType 'YES DELETE' to confirm: ")
if confirm != "YES DELETE":
    print("Cancelled.")
    sys.exit(0)

print("\nCleaning database...\n")

try:
    # Count current data
    projects = supabase.table("projects").select("id", count="exact").execute()
    executives = supabase.table("executives").select("id", count="exact").execute()
    posts = supabase.table("executive_posts").select("id", count="exact").execute()

    p_count = len(projects.data or [])
    e_count = len(executives.data or [])
    posts_count = len(posts.data or [])

    print(f"Found:")
    print(f"  - {p_count} projects")
    print(f"  - {e_count} executives")
    print(f"  - {posts_count} posts")

    if p_count == 0 and e_count == 0 and posts_count == 0:
        print("\nDatabase is already empty!")
        sys.exit(0)

    # Cancel active scraping jobs
    print("\n[1/5] Cancelling active scraping jobs...")
    active = supabase.table("executives").select("id, name").in_(
        "scraping_status", ["pending", "in_progress"]
    ).execute()

    if active.data and len(active.data) > 0:
        for exec in active.data:
            supabase.table("executives").update({
                "scraping_status": "failed",
                "scraping_error": "Cancelled by cleanup script"
            }).eq("id", exec["id"]).execute()
        print(f"  Cancelled {len(active.data)} active jobs")
    else:
        print("  No active jobs")

    # Delete generated posts
    print("\n[2/5] Deleting generated content...")
    try:
        gen_posts = supabase.table("generated_posts").select("id").execute()
        if gen_posts.data and len(gen_posts.data) > 0:
            supabase.table("generated_posts").delete().gte("id", 0).execute()
            print(f"  Deleted {len(gen_posts.data)} generated posts")
        else:
            print("  No generated posts")
    except Exception as e:
        print(f"  No generated_posts table or error: {e}")

    # Delete executive posts
    print("\n[3/5] Deleting executive posts...")
    if posts_count > 0:
        supabase.table("executive_posts").delete().gte("id", 0).execute()
        print(f"  Deleted {posts_count} executive posts")
    else:
        print("  No executive posts")

    # Delete executives (voice profiles)
    print("\n[4/5] Deleting executives and voice profiles...")
    if e_count > 0:
        supabase.table("executives").delete().gte("id", 0).execute()
        print(f"  Deleted {e_count} executives")
    else:
        print("  No executives")

    # Delete projects
    print("\n[5/5] Deleting projects...")
    if p_count > 0:
        supabase.table("projects").delete().gte("id", 0).execute()
        print(f"  Deleted {p_count} projects")
    else:
        print("  No projects")

    print("\n" + "=" * 70)
    print("  CLEANUP COMPLETE!")
    print("=" * 70)
    print(f"\nDeleted:")
    print(f"  - {p_count} projects")
    print(f"  - {e_count} executives (voice profiles)")
    print(f"  - {posts_count} posts")
    print("\nDatabase is now clean.")

except Exception as e:
    print(f"\n[ERROR] {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
