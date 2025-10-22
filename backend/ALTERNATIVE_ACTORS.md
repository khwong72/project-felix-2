# Alternative Apify Actors (if HarvestAPI doesn't work)

If `harvestapi~linkedin-profile-posts` gives you 404 or other errors, try these alternatives:

## Option 1: Curious Coder's LinkedIn Profile Scraper

Edit `backend/app/services/apify_service.py` line 21:

```python
self.actor_id = "curious_coder~linkedin-profile-scraper"
```

**Also update payload format** (around line 85-88):

```python
payload = {
    "profiles": [linkedin_url],  # Different format!
    "maxPosts": limit
}
```

**Pros:**
- Free tier available
- Good reliability
- Active maintenance

**Cons:**
- Different data format might require parsing adjustments

---

## Option 2: Back to apimaestro (but try batch version)

Edit `backend/app/services/apify_service.py` line 21:

```python
self.actor_id = "apimaestro~linkedin-batch-profile-posts-scraper"
```

**Keep payload format:**
```python
payload = {
    "profileUrls": [linkedin_url],
    "maxPosts": limit
}
```

**Pros:**
- Same creator as old actor
- Batch version might be more stable

**Cons:**
- Same creator had issues with the original actor

---

## Option 3: Use the Direct Actor ID (most reliable)

If you know the HarvestAPI actor exists but tilde doesn't work, we can find its actual ID:

### Step 1: Get the Actor ID

Visit: https://apify.com/harvestapi/linkedin-profile-posts

Look for the actor ID in the page source or URL. It should be something like `abc123XYZ456`.

### Step 2: Update the code

```python
self.actor_id = "ABC123XYZ456"  # The actual ID from the page
```

---

## Option 4: Test with apimaestro's exact ID

Revert to the old actor ID to confirm it's an actor issue, not your code:

```python
self.actor_id = "LQQIXN9Othf8f7R5n"  # apimaestro original

# AND revert payload format:
payload = {
    "urls": [linkedin_url],
    "maxPosts": limit
}
```

If this works but returns wrong posts → Actor is broken, need different actor
If this gives 404 → API token or connection issue

---

## Debugging the 404

The 404 could mean:

1. **Actor doesn't exist** - Wrong name or ID
2. **API token issue** - Token doesn't have access
3. **Network/proxy issue** - Can't reach Apify

### Check Your Apify Console

Visit: https://console.apify.com/actors

- Can you see the HarvestAPI actor listed?
- Can you manually run it in the web UI?
- Does your API token have the right permissions?

### Test Your API Token

Run this quick test:

```python
# backend/test_apify_token.py
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

api_token = os.getenv("APIFY_API_TOKEN")

# Test 1: List your actors (should work if token is valid)
print("Testing API token...")
try:
    response = httpx.get(
        f"https://api.apify.com/v2/acts?token={api_token}&limit=5"
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ API token is valid")
        actors = response.json()
        print(f"You have access to {len(actors.get('data', {}).get('items', []))} actors")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Try to access HarvestAPI actor specifically
print("\nTesting HarvestAPI actor access...")
try:
    response = httpx.get(
        f"https://api.apify.com/v2/acts/harvestapi~linkedin-profile-posts?token={api_token}"
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ HarvestAPI actor is accessible")
    elif response.status_code == 404:
        print("❌ Actor not found - try different actor ID format")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")
```

Run it:
```bash
cd backend
python test_apify_token.py
```

---

## Recommended Approach

1. **First**, restart backend with the tilde fix (`harvestapi~linkedin-profile-posts`)
2. **If still 404**, run the test script above to check API access
3. **If actor not found**, try `curious_coder~linkedin-profile-scraper`
4. **If all else fails**, revert to original actor and report the wrong data issue to Apify support

---

## Quick Reference: Actor Formats

```python
# Format 1: Username and actor name with tilde
self.actor_id = "harvestapi~linkedin-profile-posts"

# Format 2: Direct actor ID (most reliable)
self.actor_id = "LQQIXN9Othf8f7R5n"

# Format 3: Username and actor name with slash (DOESN'T WORK in API)
self.actor_id = "harvestapi/linkedin-profile-posts"  # ❌ Causes 404
```
