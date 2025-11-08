Your system is like a publishing house where 7 specialized editors (agents) work on your content step-by-step (pipeline), with a project manager (orchestrator) deciding if it's good enough or needs another draft, and they reference your past writing (RAG) to match your voice. Does this make sense? Any specific part you want me to dive deeper into?

⚙️ What FastAPI Does

FastAPI is a backend framework written in Python.
It:
	•	Listens for requests from your frontend (e.g., React).
	•	Runs the right function or logic (like “generate content” or “train voice”).
	•	Returns a response (usually JSON data) to the frontend.

In other words, it’s the middleman between your React app (the user interface) and all the deeper logic (AI agents, databases, APIs).

⸻

🔗 What Are REST Endpoints?

Endpoints are specific URLs or routes that your frontend can call to do something.
Each endpoint corresponds to an action or resource.
Examples (from your system):
	•	POST /generate → the frontend sends text prompts; backend generates content using AI.
	•	POST /train-voice → sends sample text or voice data to train a voice profile.
	•	GET /projects → fetches a list of stored projects from the database.
	•	GET /content/{id} → retrieves a specific generated post by ID.

Each one is a REST “endpoint” that defines how data can be accessed or modified.

⸻

🌐 What Is REST?

REST (Representational State Transfer) is a standard way for systems to communicate over the web using HTTP.
It’s what makes web APIs predictable and consistent.

A REST API usually uses these HTTP methods:

Method	Purpose	Example
GET	Retrieve data	Get all posts
POST	Create new data	Generate a new piece of content
PUT	Update existing data	Edit a project name
DELETE	Remove data	Delete a draft

Each request is stateless (the server doesn’t remember past requests) and communicates via JSON (lightweight data format).

⸻

🧠 In Context of Your Diagram

When your React frontend makes a request like:

POST https://api.flywheel.com/generate

FastAPI:
	1.	Receives it.
	2.	Passes it to the right internal function or AI agent.
	3.	Waits for results (e.g. from Claude, Supabase, or Perplexity).
	4.	Returns the finished content to React as JSON.

⸻

TL;DR:
	•	FastAPI = backend brain handling requests/responses.
	•	REST = the communication style between frontend ↔ backend.
	•	Endpoints = the specific “doors” (URLs) to trigger backend actions.

Would you like me to show what a simple FastAPI endpoint looks like in code?

⸻

# 🔄 What "Check News & Generate" Actually Does

When you click the "Check News & Generate" button, here's the complete flow:

## Frontend → Backend Flow

### 1. **Frontend Button Click** (`PostCalendar.jsx`)
```javascript
// Button calls handleRefreshPosts()
handleRefreshPosts() → 
  apiService.refreshPostsForExecutive(executiveId, false)
```

This makes a POST request to:
```
POST /api/posts/executive/{executive_id}/refresh-posts
Body: { clear_existing: false }
```

### 2. **Backend Endpoint** (`posts.py`)
The endpoint `refresh_posts_for_executive()` does:

**Step 1: Verify Executive Exists**
- Checks database for executive details
- Gets LinkedIn/Twitter URLs
- Gets project_id

**Step 2: For Each Platform (LinkedIn & Twitter)**
- Checks if executive has URL for that platform
- Counts existing queued posts in the past 7 days
- Calculates: `needed = 7 - queued_count`
- If buffer is full (7 posts already queued), skips generation

**Step 3: Generate Missing Posts**
- Calls `scheduler._generate_posts_for_executive()`
- Generates enough posts to fill 7-day buffer

### 3. **Auto Generation Scheduler** (`auto_generation_scheduler.py`)

The `_generate_posts_for_executive()` method:

**Step 1: Calculate Schedule Dates**
- Creates evenly distributed dates over past 7 days
- Example: If generating 7 posts, one per day (backdated)

**Step 2: For Each Date, Generate One Post**
```
For each scheduled date (e.g., 7 days ago, 6 days ago, etc.):
  ↓
  Get Topic Suggestion for THAT SPECIFIC DATE
  ↓
  Generate Content
  ↓
  Save to Database
```

### 4. **Topic Suggester** (`topic_suggester.py`)

Called with `suggest_topics(prioritize_news=True, specific_date=<date>)`

**Step 1: Get Company Tags**
- Fetches project tags from database (e.g., "AI", "SaaS", "cybersecurity")

**Step 2: Get Recent Topics (Avoid Duplicates)**
- Fetches topics used in last 30 days
- Prevents repeating same topics

**Step 3: Check for News-Based Topics**
```
If prioritize_news == True:
  ↓
  Call news_checker.check_recent_news(tags, specific_date)
  ↓
  Returns news items relevant to company tags
  ↓
  Convert news items to content topics
```

**Step 4: Fill Remaining with Generic Topics**
- If news doesn't provide enough topics
- Uses Perplexity to generate thought leadership topics
- Based on company tags

### 5. **News Check Service** (`news_check_service.py`)

The `check_recent_news()` method:

**Step 1: Build Perplexity Query**
```
Query: "Search for significant news related to [company tags]
        Time range: ONLY from [specific_date]
        Focus on: industry announcements, regulatory changes, 
                  market trends, technology breakthroughs, etc."
```

**Step 2: Call Perplexity API**
- Perplexity searches the web for recent news
- Returns structured news items with:
  - headline
  - summary
  - date
  - relevance_score (0-1)
  - tags
  - source

**Step 3: Filter & Sort**
- Keeps only items with relevance_score ≥ 0.7
- Sorts by relevance and date
- Returns top items

**Step 4: Convert to Topics**
```
News Item → Content Topic
Example:
  News: "OpenAI announces GPT-5 with breakthrough reasoning"
  Topic: "The implications of GPT-5's new reasoning capabilities for enterprise AI"
```

### 6. **Content Orchestrator** (`orchestrator.py`)

Once we have a topic, `orchestrator.generate_content()` runs the full pipeline:

1. **Research Agent** - Gathers context on the topic
2. **Writer Agent** - Creates initial draft
3. **Voice Analysis Agent** - Analyzes executive's writing style
4. **Voice Comparison Agent** - Checks if draft matches voice
5. **Style Agent** - Refines style and tone
6. **Platform Formatter** - Formats for LinkedIn/Twitter
7. **Fact Checker** - Verifies accuracy

If quality score < 0.7, regenerates up to 2 times.

### 7. **Save to Database** (`auto_generation_scheduler.py`)

Final post saved with:
```json
{
  "executive_id": 123,
  "topic": "The implications of GPT-5...",
  "content": "After testing GPT-5...",
  "platform": "linkedin",
  "status": "DRAFT",
  "content_mode": "AUTOMATIC_NEWS",
  "scheduled_for": "2025-10-20T10:30:00Z"
}
```

### 8. **Frontend Updates** (`PostCalendar.jsx`)

- Shows success toast: "Generated 7 posts! Check the news for updates."
- Reloads calendar to display new posts
- Posts appear organized by date and platform

⸻

## Summary: The Complete Flow

```
Click Button
   ↓
POST /api/posts/executive/{id}/refresh-posts
   ↓
For LinkedIn & Twitter:
   ↓
Calculate needed posts (7 - current_count)
   ↓
For each needed post:
   ↓
Get topic for specific date
   ↓
Check Perplexity for news on that date
   ↓
If news found → Create news-based topic
If no news → Create thought leadership topic
   ↓
Run full AI pipeline (7 agents)
   ↓
Save to database with backdated scheduled_for date
   ↓
Repeat for all needed posts
   ↓
Return to frontend with count
   ↓
Show success message & reload calendar
```

## Key Points:

1. **News-First Approach**: Always checks for real news first, falls back to generic topics
2. **Date-Specific News**: Each post queries news from its specific scheduled date
3. **7-Day Buffer**: Maintains rolling 7-day buffer per platform (14 posts total)
4. **Backdated Posts**: Posts are scheduled for past dates to fill calendar history
5. **Quality Control**: Each post goes through 7 agents + quality check
6. **Duplicate Prevention**: Tracks recent topics (30 days) to avoid repeats
7. **Platform-Specific**: Different tone/format for LinkedIn vs Twitter

⸻

## ⚠️ Important: Buffer Full Behavior

**What happens if you already have 7 days of posts?**

When you click "Check News & Generate" but your 7-day calendar is already full:

```
[RefreshPosts] linkedin: 7/7 queued, need 0
[RefreshPosts] Skipping generation - buffer full
```

**The system does NOTHING:**
- ❌ No news is checked
- ❌ No API calls are made to Perplexity
- ❌ No new posts are generated
- ✅ Returns immediately with: `"Generated 0 posts"`

**Calculation:**
```javascript
queued_count = 7  // You already have 7 posts
needed = 7 - queued_count = 0
if (needed <= 0) {
  skip_generation();
}
```

**To force new generation when buffer is full:**

You have 3 options:

1. **Wait for posts to age out**: Posts older than 7 days automatically drop out of the window
2. **Delete old posts**: Click the red trash icon (🗑️) on any post to delete it
3. **Use `clear_existing` flag**: This would require a code change (currently not exposed in UI)

**Why this design?**
- Prevents duplicate content
- Saves API costs (Perplexity/Claude calls)
- Maintains consistent posting schedule
- The 7-day window is a rolling buffer that refreshes daily

**Example Timeline:**
```
Day 1: Generate 7 posts (Oct 18-24)
Day 2: "Check News & Generate" → 0 posts (buffer full)
Day 3: "Check News & Generate" → 0 posts (buffer full)
Day 8: "Check News & Generate" → 1 post (Oct 18 post dropped out, now need 1)
```

⸻