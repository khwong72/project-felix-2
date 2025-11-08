#!/usr/bin/env python3
"""
Quick script to check database contents.
Run from project root: python3 check_db.py
"""

import sys
import os
from pathlib import Path

# Add backend to path so we can import modules
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

# Load environment variables from backend/.env
from dotenv import load_dotenv
env_path = Path(backend_path) / '.env'
load_dotenv(env_path)

from app.core.supabase import get_supabase

def check_database():
    """Check what data exists in key tables."""
    supabase = get_supabase()

    print("=" * 60)
    print("DATABASE CONTENTS CHECK")
    print("=" * 60)
    print()

    # Tables to check
    tables_to_check = [
        ('projects', 'Projects'),
        ('executives', 'Executives'),
        ('executive_posts', 'Executive Sample Posts (Voice Training)'),
        ('generated_posts', 'Generated Posts'),
        ('competitors', 'Competitors'),
        ('competitor_posts', 'Competitor Posts'),
        ('company_assets', 'Company Assets'),
    ]

    for table_name, display_name in tables_to_check:
        try:
            # Get count
            result = supabase.table(table_name).select('id', count='exact').execute()
            count = result.count if result.count else 0

            status = "✅" if count > 0 else "❌"
            print(f"{status} {display_name:45s} {count:5d} rows")

        except Exception as e:
            print(f"❓ {display_name:45s} ERROR: {str(e)}")

    print()
    print("=" * 60)
    print("DETAILED BREAKDOWN")
    print("=" * 60)
    print()

    # Executive posts breakdown by executive
    try:
        result = supabase.table('executive_posts').select('executive_id, executives(name)').execute()
        if result.data:
            # Count posts per executive
            exec_counts = {}
            for post in result.data:
                exec_id = post['executive_id']
                exec_name = post.get('executives', {}).get('name', f'Executive {exec_id}')
                exec_counts[exec_name] = exec_counts.get(exec_name, 0) + 1

            print("Sample Posts per Executive:")
            for name, count in sorted(exec_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  • {name:35s} {count:3d} posts")
        else:
            print("No executive posts found")
    except Exception as e:
        print(f"Error checking executive posts: {e}")

    print()

    # Check if executives have LinkedIn/Twitter URLs
    try:
        result = supabase.table('executives').select('name, linkedin_url, twitter_url').execute()
        if result.data:
            print("Executives with Platform URLs:")
            for exec in result.data:
                name = exec.get('name', 'Unknown')
                has_linkedin = "✅" if exec.get('linkedin_url') else "❌"
                has_twitter = "✅" if exec.get('twitter_url') else "❌"
                print(f"  • {name:35s} LinkedIn: {has_linkedin}  Twitter: {has_twitter}")
    except Exception as e:
        print(f"Error checking executives: {e}")

    print()
    print("=" * 60)

if __name__ == "__main__":
    check_database()
