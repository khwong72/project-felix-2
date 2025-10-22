"""
Check what LinkedIn URLs are stored in the database.
This helps diagnose scraping issues.
"""
import asyncio
from app.core.supabase import get_supabase

async def check_urls():
    supabase = get_supabase()

    print("=== EXECUTIVES WITH LINKEDIN URLS ===\n")

    # Get all executives with LinkedIn URLs
    result = supabase.table("executives").select(
        "id, name, linkedin_url, scraping_status, posts_scraped_count"
    ).execute()

    if not result.data:
        print("❌ No executives found in database")
        return

    for exec in result.data:
        print(f"ID: {exec['id']}")
        print(f"Name: {exec['name']}")
        print(f"LinkedIn URL: {exec.get('linkedin_url', 'N/A')}")
        print(f"Scraping Status: {exec.get('scraping_status', 'N/A')}")
        print(f"Posts Scraped: {exec.get('posts_scraped_count', 0)}")
        print("-" * 60)

    # Check recent posts to see what was scraped
    print("\n\n=== RECENT SCRAPED POSTS ===\n")

    posts_result = supabase.table("executive_posts").select(
        "id, executive_id, content, created_at, platform"
    ).order("created_at", desc=True).limit(5).execute()

    if posts_result.data:
        for post in posts_result.data:
            print(f"Post ID: {post['id']}")
            print(f"Executive ID: {post['executive_id']}")
            print(f"Platform: {post.get('platform', 'N/A')}")
            print(f"Content preview: {post['content'][:150]}...")
            print(f"Created: {post.get('created_at', 'N/A')}")
            print("-" * 60)
    else:
        print("No posts found in database")

    # Get the executive with most recent scrape
    print("\n\n=== LAST SCRAPED EXECUTIVE ===\n")

    last_scraped = supabase.table("executives").select(
        "id, name, linkedin_url, posts_scraped_count"
    ).not_.is_("last_scraped_at", "null").order(
        "last_scraped_at", desc=True
    ).limit(1).execute()

    if last_scraped.data:
        exec = last_scraped.data[0]
        print(f"Name: {exec['name']}")
        print(f"LinkedIn URL: {exec.get('linkedin_url', 'N/A')}")
        print(f"Posts Count: {exec.get('posts_scraped_count', 0)}")

        # Get their posts
        exec_posts = supabase.table("executive_posts").select(
            "content"
        ).eq("executive_id", exec['id']).execute()

        if exec_posts.data:
            print(f"\nPosts from this executive:")
            for i, p in enumerate(exec_posts.data[:3], 1):
                print(f"\n{i}. {p['content'][:200]}...")

if __name__ == "__main__":
    asyncio.run(check_urls())
