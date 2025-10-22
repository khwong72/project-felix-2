"""
Debug script to check what LinkedIn URLs are in the database
and what posts are being scraped.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.supabase import get_supabase

def main():
    supabase = get_supabase()

    print("=" * 80)
    print("DEBUGGING SCRAPING ISSUE")
    print("=" * 80)

    # Check all executives with their LinkedIn URLs
    print("\n1. EXECUTIVES IN DATABASE:")
    print("-" * 80)

    executives = supabase.table("executives").select(
        "id, name, linkedin_url, scraping_status, posts_scraped_count"
    ).order("id").execute()

    if not executives.data:
        print("❌ No executives found!")
        return

    for exec in executives.data:
        print(f"\nID: {exec['id']}")
        print(f"Name: {exec['name']}")
        print(f"LinkedIn URL: {exec.get('linkedin_url', 'NONE')}")
        print(f"Status: {exec.get('scraping_status', 'NOT SCRAPED')}")
        print(f"Posts: {exec.get('posts_scraped_count', 0)}")

    # Check if all URLs are the same (this would be the problem!)
    urls = [e.get('linkedin_url') for e in executives.data if e.get('linkedin_url')]
    unique_urls = set(urls)

    print("\n" + "=" * 80)
    print(f"TOTAL EXECUTIVES: {len(executives.data)}")
    print(f"WITH LINKEDIN URLS: {len(urls)}")
    print(f"UNIQUE URLS: {len(unique_urls)}")
    print("=" * 80)

    if len(urls) > 0 and len(unique_urls) == 1:
        print("\n⚠️  WARNING: ALL EXECUTIVES HAVE THE SAME LINKEDIN URL!")
        print(f"   URL: {list(unique_urls)[0]}")
        print("   THIS IS THE PROBLEM - Apollo imported duplicate URLs")
        print("\n   Solution: Update each executive with their correct LinkedIn URL")
    elif len(unique_urls) < len(urls):
        print(f"\n⚠️  WARNING: {len(urls) - len(unique_urls)} duplicate URLs found!")
        print("   Some executives share the same LinkedIn URL")

    # Check posts to see if they're duplicated across executives
    print("\n" + "=" * 80)
    print("2. CHECKING FOR DUPLICATE POSTS:")
    print("-" * 80)

    # Find posts that appear under multiple executives
    duplicate_query = """
    SELECT
        content,
        COUNT(DISTINCT executive_id) as exec_count,
        ARRAY_AGG(DISTINCT executive_id) as exec_ids
    FROM executive_posts
    WHERE platform = 'linkedin'
    GROUP BY content
    HAVING COUNT(DISTINCT executive_id) > 1
    LIMIT 5
    """

    try:
        # Use raw SQL query
        duplicates = supabase.rpc('exec_raw_sql', {'query': duplicate_query}).execute()
        print("Found duplicate posts:")
        print(duplicates)
    except:
        # If RPC doesn't work, do it manually
        print("Checking for duplicates manually...")

        # Get all posts
        all_posts = supabase.table("executive_posts").select(
            "id, executive_id, content"
        ).eq("platform", "linkedin").limit(200).execute()

        if all_posts.data:
            # Group by content
            content_map = {}
            for post in all_posts.data:
                content = post['content'][:100]  # First 100 chars
                exec_id = post['executive_id']

                if content not in content_map:
                    content_map[content] = []
                content_map[content].append(exec_id)

            # Find duplicates
            duplicates = {k: v for k, v in content_map.items() if len(set(v)) > 1}

            if duplicates:
                print(f"\n❌ FOUND {len(duplicates)} DUPLICATE POSTS!")
                print("\nSample duplicates:")
                for i, (content, exec_ids) in enumerate(list(duplicates.items())[:3]):
                    print(f"\n{i+1}. Post: {content[:80]}...")
                    print(f"   Found in {len(set(exec_ids))} different executives: {set(exec_ids)}")
            else:
                print("\n✅ No duplicate posts found (good!)")

    # Sample posts from different executives
    print("\n" + "=" * 80)
    print("3. SAMPLE POSTS FROM EACH EXECUTIVE:")
    print("-" * 80)

    for exec in executives.data[:5]:  # First 5 executives
        posts = supabase.table("executive_posts").select(
            "content"
        ).eq("executive_id", exec['id']).eq("platform", "linkedin").limit(1).execute()

        print(f"\n{exec['name']} ({exec.get('linkedin_url', 'NO URL')}):")
        if posts.data and len(posts.data) > 0:
            print(f"  Sample: {posts.data[0]['content'][:100]}...")
        else:
            print("  NO POSTS")

    # Final diagnosis
    print("\n" + "=" * 80)
    print("DIAGNOSIS:")
    print("=" * 80)

    if len(urls) > 0 and len(unique_urls) == 1:
        print("\n🔴 ROOT CAUSE: All executives have the SAME LinkedIn URL")
        print("   The Apollo import or manual entry set everyone to the same profile")
        print("\n   FIX: Manually update each executive's linkedin_url in Supabase")
    elif len(unique_urls) > 1:
        print("\n✅ Executives have DIFFERENT LinkedIn URLs (good)")
        print("\n   If you're still getting same posts:")
        print("   1. Check backend logs to see what URL is sent to Apify")
        print("   2. The Apify actor might be broken - try switching to harvestapi/linkedin-profile-posts")
        print("   3. Apify might be caching results - wait 10 minutes between scrapes")
    else:
        print("\n⚠️  No LinkedIn URLs found in any executive")

if __name__ == "__main__":
    main()
