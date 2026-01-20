# Backend Architecture Overview

## Project: Flywheel (Project Felix)
**Last Updated:** November 28, 2025

---

## 🎯 What This System Does

Flywheel is an AI-powered content generation platform that creates authentic LinkedIn and Twitter posts for executives. The system:

1. **Learns** the executive's unique writing voice from sample posts
2. **Researches** topics using real-time web data
3. **Generates** content that matches their authentic voice
4. **Validates** quality through fact-checking and style analysis
5. **Maintains** a rolling 7-day buffer of scheduled posts

---

## 🏗️ Architecture Overview

### Tech Stack

- **Framework:** FastAPI (async Python web framework)
- **Database:** Supabase (PostgreSQL + pgvector for embeddings)
- **AI Model:** Claude 3.5 Sonnet (via Anthropic SDK)
- **Research:** Perplexity API (real-time web research)
- **Scraping:** Apify (LinkedIn post collection)
- **Company Data:** Apollo.io (company enrichment)

### Core Components

```
┌─────────────────────────────────────────────────────┐
│                  FastAPI Backend                    │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │         Multi-Agent Orchestrator             │  │
│  │                                               │  │
│  │  • Voice Analysis Agent                      │  │
│  │  • Research Agent (Perplexity)               │  │
│  │  • Writer Agent (Claude)                     │  │
│  │  • Fact Checker Agent                        │  │
│  │  • Style Validator Agent                     │  │
│  │  • Voice Comparison Agent                    │  │
│  │  • Platform Formatter Agent                  │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │              Services Layer                   │  │
│  │                                               │  │
│  │  • Voice Profile Service (caching)           │  │
│  │  • Vector Service (RAG embeddings)           │  │
│  │  • Quality Service (scoring)                 │  │
│  │  • Cost Tracker (API usage)                  │  │
│  │  • Topic Suggester (AI-powered)              │  │
│  │  • Auto Generation Scheduler (daily)         │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │              API Endpoints                    │  │
│  │                                               │  │
│  │  • /api/projects                             │  │
│  │  • /api/executives                           │  │
│  │  • /api/sample-posts                         │  │
│  │  • /api/generation                           │  │
│  │  • /api/posts                                │  │
│  │  • /api/onboarding                           │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────┐
│              Supabase Database                      │
│  (PostgreSQL + pgvector extension)                  │
└─────────────────────────────────────────────────────┘
```

---

## 📊 Database Schema (Supabase)

### Core Tables

#### 1. **users**
```sql
- id: UUID (primary key)
- email: TEXT (unique)
- api_key: TEXT (unique)
- tier: TEXT (default: 'free')
- is_active: BOOLEAN
- created_at, updated_at: TIMESTAMP
```

**Purpose:** User accounts for API authentication

---

#### 2. **projects**
```sql
- id: SERIAL (primary key, INTEGER)
- user_id: INTEGER (nullable - no auth mode)
- name: TEXT
- description: TEXT
- tags: JSONB (company topics/themes)
- is_active: BOOLEAN
- created_at, updated_at: TIMESTAMP
```

**Purpose:** Client projects/companies

**Example:**
```json
{
  "id": 1,
  "name": "TechCorp Inc",
  "description": "AI-powered SaaS platform",
  "tags": ["AI", "SaaS", "Enterprise"],
  "is_active": true
}
```

---

#### 3. **executives**
```sql
- id: SERIAL (primary key, INTEGER)
- project_id: INTEGER (FK → projects.id)
- name: TEXT
- title: TEXT
- linkedin_url: TEXT
- twitter_url: TEXT
- bio: TEXT
- default_style: TEXT
- style_presets: JSONB
- voice_metadata: JSONB (CACHED voice profile)
- is_active: BOOLEAN
- scraping_status: TEXT (pending, in_progress, completed, failed)
- scraping_error: TEXT
- posts_scraped_count: INTEGER
- last_scraped_at: TIMESTAMP
- created_at, updated_at: TIMESTAMP
```

**Purpose:** Executive profiles with cached voice analysis

**Key Field - voice_metadata:**
```json
{
  "tone": ["conversational", "authoritative"],
  "sentence_structure": {
    "avg_length": 15,
    "question_usage": "frequent"
  },
  "vocabulary": {
    "common_phrases": ["I've learned", "Here's why"],
    "favorite_words": ["innovation", "growth"]
  },
  "content_patterns": {
    "storytelling": true,
    "data_usage": "moderate"
  }
}
```

---

#### 4. **executive_posts** (Sample Posts for Voice Training)
```sql
- id: SERIAL (primary key, INTEGER)
- executive_id: INTEGER (FK → executives.id)
- content: TEXT (the actual post)
- platform: TEXT (default: 'linkedin')
- posted_date: DATE
- engagement_metrics: JSONB (likes, comments, shares)
- embedding: vector(1536) (pgvector for RAG)
- created_at: TIMESTAMP
```

**Purpose:** Sample posts used to train voice matching

**Example:**
```json
{
  "id": 5,
  "executive_id": 2,
  "content": "Just wrapped up an amazing quarter...",
  "platform": "linkedin",
  "engagement_metrics": {
    "likes": 450,
    "comments": 23,
    "shares": 12
  }
}
```

---

#### 5. **generated_posts**
```sql
- id: SERIAL (primary key, INTEGER)
- executive_id: INTEGER (FK → executives.id)
- topic: TEXT
- content: TEXT (generated post)
- hook: TEXT (opening hook/headline)
- platform: TEXT (default: 'linkedin')
- status: TEXT (DRAFT, PUBLISHED, ARCHIVED, QUEUED)
- content_mode: TEXT (CREATE_FOR_YOU, AUTOMATIC_NEWS, QUEUE)
- confidence_score: DECIMAL(3,2) (0.00 to 1.00)
- burstiness_score: DECIMAL(4,2) (sentence variety)
- research_data: JSONB (raw research)
- research_sources: JSONB (array of Perplexity sources)
- fact_check_results: JSONB
- style_issues: JSONB
- scheduled_for: TIMESTAMP
- created_at, updated_at: TIMESTAMP
```

**Purpose:** AI-generated posts ready for publishing

**Key Field - research_sources:**
```json
[
  {
    "url": "https://example.com/article",
    "title": "AI Trends 2025",
    "snippet": "Recent data shows..."
  }
]
```

---

#### 6. **citations**
```sql
- id: SERIAL (primary key)
- post_id: INTEGER (FK → generated_posts.id)
- claim: TEXT
- source_url: TEXT
- confidence: DECIMAL(3,2)
- created_at: TIMESTAMP
```

**Purpose:** Fact-checked claims with sources

---

#### 7. **cost_tracking**
```sql
- id: UUID (primary key)
- user_id: UUID (nullable)
- operation: TEXT (voice_analysis, research, generation, etc.)
- tokens_used: INTEGER
- cost_usd: DECIMAL(10,6)
- created_at: TIMESTAMP
```

**Purpose:** Track API costs per operation

**Typical Costs:**
- Voice Analysis: $0.015 (one-time, cached)
- Research (Perplexity): $0.002-0.01
- Content Generation: $0.025
- Total per post: $0.03-0.08

---

## 🔄 Content Generation Flow

### Step-by-Step Process

```
1. User Request
   ↓
2. Get/Create Voice Profile (from cache or analyze samples)
   ↓
3. Research Agent (Perplexity API)
   ↓
4. ITERATIVE LOOP (max 3 iterations):
   ┌─────────────────────────────────┐
   │ a. Writer Agent (Claude)        │
   │ b. Style Validator              │
   │ c. Fact Checker                 │
   │ d. Voice Comparison (score)     │
   │ e. Quality Metrics              │
   │                                 │
   │ IF confidence >= 0.7 → DONE     │
   │ ELSE → Feedback & Retry         │
   └─────────────────────────────────┘
   ↓
5. Platform Formatting
   ↓
6. Save to Database
   ↓
7. Return Result
```

### Code Example (Orchestrator)

**File:** `backend/app/services/orchestrator.py`

```python
async def generate_content(
    self,
    executive_id: int,
    topic: str,
    platform: str = "linkedin",
    style_preset: str = "thought_leadership"
) -> Dict[str, Any]:
    """
    Pipeline:
    1. Research agent runs ONCE
    2. Get RAG context (executive's sample posts filtered by platform)
    3. LOOP (max 3 iterations):
       a. Writer agent generates content
       b. Style agent validates
       c. Fact checker verifies claims
       d. Quality service calculates metrics
       e. Calculate confidence score
       f. IF confidence >= 0.7 → DONE
       g. ELSE → Provide feedback and retry
    4. Apply platform-specific formatting
    5. Return best result
    """
```

---

## 🎯 Multi-Agent System

### Agent Responsibilities

#### 1. **Voice Analysis Agent**
- **Input:** Sample posts from `executive_posts` table
- **Output:** Voice profile (tone, structure, vocabulary)
- **Caching:** Stored in `executives.voice_metadata` (JSONB)
- **Cost:** ~$0.015 (one-time per executive)

#### 2. **Research Agent**
- **Input:** Topic string
- **Output:** Facts, statistics, insights with sources
- **API:** Perplexity API (real-time web search)
- **Cost:** ~$0.002-0.01 per query

#### 3. **Writer Agent**
- **Input:** Topic, voice profile, research data
- **Output:** Generated content
- **API:** Claude 3.5 Sonnet
- **Features:** 
  - Voice-guided prompting
  - Style presets
  - Platform-specific formatting
- **Cost:** ~$0.02-0.05 per generation

#### 4. **Fact Checker Agent**
- **Input:** Generated content
- **Output:** Verified claims with confidence scores
- **Stores:** Results in `fact_check_results` JSONB field
- **Cost:** ~$0.010 per check

#### 5. **Style Agent**
- **Input:** Generated content
- **Output:** Style violations (forbidden words, AI markers)
- **Checks:**
  - Forbidden words: "delve", "tapestry", "leverage", etc.
  - Forbidden characters: "—" (m-dash)
  - Sentence variety (burstiness score)

#### 6. **Voice Comparison Agent**
- **Input:** Generated content + sample posts
- **Output:** Similarity score (0-10)
- **Threshold:** Must score ≥8.0 to pass
- **Cost:** ~$0.008 per iteration

---

## 🔌 API Endpoints

### Base URL: `http://localhost:8000`

### Projects API (`/api/projects`)

| Method | Endpoint | Description | Body |
|--------|----------|-------------|------|
| POST | `/api/projects` | Create project | `{name, description}` |
| GET | `/api/projects` | List all projects | - |
| GET | `/api/projects/{id}` | Get project details | - |
| PATCH | `/api/projects/{id}` | Update project | `{name?, description?, tags?}` |
| DELETE | `/api/projects/{id}` | Delete project | - |

### Executives API (`/api/executives`)

| Method | Endpoint | Description | Body |
|--------|----------|-------------|------|
| POST | `/api/executives` | Create executive | `{project_id, name, title, linkedin_url, bio}` |
| GET | `/api/executives/{id}` | Get executive | - |
| GET | `/api/executives/project/{project_id}` | List executives | - |
| PATCH | `/api/executives/{id}` | Update executive | `{name?, title?, bio?}` |
| DELETE | `/api/executives/{id}` | Delete executive | - |
| POST | `/api/executives/{id}/voice-profile/regenerate` | Regenerate voice profile | - |

### Sample Posts API (`/api/sample-posts`)

| Method | Endpoint | Description | Body |
|--------|----------|-------------|------|
| POST | `/api/sample-posts` | Add sample post | `{executive_id, content, platform}` |
| GET | `/api/sample-posts/executive/{id}` | Get sample posts | - |
| DELETE | `/api/sample-posts/{id}` | Delete sample post | - |

### Generation API (`/api/generation`)

| Method | Endpoint | Description | Body |
|--------|----------|-------------|------|
| POST | `/api/generation/generate` | Generate content | `{executive_id, topic, platform, style_preset}` |

**Example Request:**
```bash
curl -X POST http://localhost:8000/api/generation/generate \
  -H "Content-Type: application/json" \
  -d '{
    "executive_id": 123,
    "topic": "The future of AI in enterprise software",
    "platform": "linkedin",
    "style_preset": "thought_leadership"
  }'
```

**Example Response:**
```json
{
  "content": "Generated LinkedIn post content...",
  "hook": "Opening hook line",
  "confidence": 0.87,
  "burstiness": 8.9,
  "iterations": 2,
  "facts": [
    {
      "claim": "AI adoption increased 45% in 2024",
      "source": "https://source.com",
      "verified": true
    }
  ],
  "sources": [
    {
      "url": "https://perplexity-source.com",
      "title": "AI Trends Report"
    }
  ],
  "cost_usd": 0.045,
  "post_id": "uuid-here"
}
```

### Posts API (`/api/posts`)

| Method | Endpoint | Description | Body |
|--------|----------|-------------|------|
| GET | `/api/posts/executive/{id}` | List posts | - |
| GET | `/api/posts/{id}` | Get post | - |
| PATCH | `/api/posts/{id}` | Update post | `{content?, status?, scheduled_for?}` |
| DELETE | `/api/posts/{id}` | Delete post | - |

**Important:** Post IDs are **INTEGERS**, not UUIDs (see Backend.md notes)

---

## 🔐 Supabase Connection

### Client Setup

**File:** `backend/app/core/supabase.py`

```python
from supabase import create_client, Client

class SupabaseClient:
    _instance: Optional[Client] = None

    @classmethod
    def get_client(cls) -> Client:
        """Get or create Supabase client instance."""
        if cls._instance is None:
            cls._instance = create_client(
                supabase_url=settings.SUPABASE_URL,
                supabase_key=settings.SUPABASE_KEY
            )
        return cls._instance

def get_supabase() -> Client:
    """Convenience function to get client."""
    return SupabaseClient.get_client()
```

### Common Operations

#### Insert
```python
supabase = get_supabase()

# Create project
result = supabase.table("projects").insert({
    "name": "TechCorp",
    "description": "AI company"
}).execute()

created_project = result.data[0]
```

#### Query
```python
# Get all executives for a project
result = supabase.table("executives")\
    .select("*")\
    .eq("project_id", project_id)\
    .eq("is_active", True)\
    .execute()

executives = result.data
```

#### Update
```python
# Update post status
result = supabase.table("generated_posts")\
    .update({"status": "PUBLISHED"})\
    .eq("id", post_id)\
    .execute()
```

#### Delete
```python
# Delete post
result = supabase.table("generated_posts")\
    .delete()\
    .eq("id", post_id)\
    .execute()
```

---

## 🚀 Services Layer

### 1. Voice Profile Service
**File:** `backend/app/services/voice_profile_service.py`

**Purpose:** Create and cache voice profiles

```python
voice_profile = await voice_profile_service.get_or_create_profile(
    executive_id=123
)
# Returns cached profile from executives.voice_metadata
# or analyzes sample posts if not cached
```

### 2. Vector Service (RAG)
**File:** `backend/app/services/vector_service.py`

**Purpose:** Store and retrieve embeddings for similarity search

- Generates embeddings using OpenAI `text-embedding-ada-002`
- Stores in `executive_posts.embedding` (vector(1536))
- Uses pgvector for fast cosine similarity search

### 3. Quality Service
**File:** `backend/app/services/quality_service.py`

**Purpose:** Calculate quality metrics

**Metrics:**
- **Burstiness Score:** Sentence length variety (target: ≥8.0)
- **Confidence Score:** Overall quality (target: ≥0.7)
- **Word Count:** Range validation (200-300 words)

### 4. Cost Tracker
**File:** `backend/app/services/cost_tracker.py`

**Purpose:** Track API usage and costs

```python
await cost_tracker.track_cost(
    operation="generation",
    tokens_used=1500,
    cost_usd=0.045
)
```

### 5. Auto Generation Scheduler
**File:** `backend/app/services/auto_generation_scheduler.py`

**Purpose:** Daily job to maintain 7-day post buffer

**How it works:**
1. Runs daily at 2 AM (configurable)
2. For each active executive:
   - Check existing posts in next 7 days
   - Calculate gap (target: 7 posts per platform)
   - Generate missing posts using Topic Suggester
   - Schedule posts with `scheduled_for` timestamp

---

## ⚙️ Configuration

### Environment Variables

**File:** `backend/.env`

```bash
# API Keys
ANTHROPIC_API_KEY=sk-ant-xxxxx
PERPLEXITY_API_KEY=pplx-xxxxx
OPENAI_API_KEY=sk-xxxxx
APOLLO_API_KEY=xxxxx
APIFY_API_TOKEN=xxxxx

# Supabase
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGc...  # anon key
SUPABASE_SERVICE_ROLE_KEY=eyJhbGc...  # admin key

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
API_V1_PREFIX=/api

# AI Models
CLAUDE_MODEL=claude-sonnet-4-20250514
CLAUDE_MAX_TOKENS=2000
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002

# Quality Thresholds
MIN_CONFIDENCE_SCORE=0.7
MIN_BURSTINESS_SCORE=8.0
MAX_GENERATION_ITERATIONS=3

# Forbidden AI Markers
FORBIDDEN_WORDS=["delve", "tapestry", "leverage", "synergy"]
```

---

## 🧠 Key Learnings from Backend.md

### Post ID Type Issue (October 2025)

**Problem:** Post deletion failed with UUID type error

```
Input should be a valid UUID, invalid length: expected length 32 for simple format, found 2
Input: '49'
```

**Root Cause:** Database uses `SERIAL` (INTEGER) for post IDs, but API expected UUID

**Solution:** Changed all post endpoints from `UUID` to `int`

**Files Changed:**
- `backend/app/api/posts.py` - All 3 endpoints (GET, PATCH, DELETE)
- Removed `str(post_id)` conversions in Supabase queries

---

## 📁 File Structure

```
backend/
├── app/
│   ├── agents/                 # Multi-agent system
│   │   ├── voice_analysis_agent.py
│   │   ├── research_agent.py
│   │   ├── writer_agent.py
│   │   ├── fact_checker_agent.py
│   │   ├── style_agent.py
│   │   ├── voice_comparison_agent.py
│   │   └── platform_formatter_agent.py
│   │
│   ├── api/                    # FastAPI endpoints
│   │   ├── projects.py
│   │   ├── executives.py
│   │   ├── sample_posts.py
│   │   ├── generation.py
│   │   ├── posts.py
│   │   ├── onboarding.py
│   │   └── auth.py
│   │
│   ├── services/               # Business logic layer
│   │   ├── orchestrator.py
│   │   ├── voice_profile_service.py
│   │   ├── vector_service.py
│   │   ├── quality_service.py
│   │   ├── cost_tracker.py
│   │   ├── topic_suggester.py
│   │   ├── auto_generation_scheduler.py
│   │   ├── perplexity_service.py
│   │   ├── apify_service.py
│   │   └── apollo_service.py
│   │
│   ├── core/                   # Core utilities
│   │   ├── config.py           # Pydantic settings
│   │   ├── supabase.py         # Database client
│   │   ├── logging.py          # Structured logging
│   │   └── utils.py
│   │
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   │
│   └── main.py                 # FastAPI app entry point
│
├── database/
│   └── 001_initial_schema.sql  # Database setup
│
└── requirements.txt            # Python dependencies
```

---

## 🎯 Typical User Journey

### 1. Onboarding a New Company

```
POST /api/onboarding
{
  "company_url": "https://techcorp.com"
}

↓ System Actions:
1. Apollo.io enriches company data
2. Creates project in `projects` table
3. Extracts company tags
4. Returns project_id
```

### 2. Adding an Executive

```
POST /api/executives
{
  "project_id": 1,
  "name": "John Doe",
  "title": "CEO",
  "linkedin_url": "https://linkedin.com/in/johndoe",
  "bio": "Tech entrepreneur..."
}

↓ System Actions:
1. Creates executive record
2. Sets scraping_status = "pending"
3. Background: Apify scrapes LinkedIn posts
4. Stores posts in executive_posts table
5. Generates embeddings (pgvector)
```

### 3. Voice Training

```
POST /api/sample-posts
{
  "executive_id": 1,
  "content": "Just wrapped up an amazing quarter...",
  "platform": "linkedin"
}

↓ System Actions:
1. Stores post in executive_posts table
2. Generates embedding (OpenAI)
3. Next generation will use for RAG
4. Voice profile cached in executives.voice_metadata
```

### 4. Generating Content

```
POST /api/generation/generate
{
  "executive_id": 1,
  "topic": "Future of AI",
  "platform": "linkedin"
}

↓ System Actions:
1. Load voice profile (cached)
2. Research topic (Perplexity)
3. Get RAG context (similar posts via vector search)
4. Generate content (Claude)
5. Validate style and facts
6. Score voice match (≥8.0)
7. Iterate if needed (max 3x)
8. Save to generated_posts table
9. Return content + metadata
```

### 5. Scheduling Posts

```
Auto Scheduler (daily at 2 AM):
1. Check each executive's post buffer
2. Calculate gap to 7 days
3. Generate topics using Topic Suggester
4. Generate posts via Orchestrator
5. Set scheduled_for timestamps
6. Save with status = "QUEUED"
```

---

## 📈 Performance & Optimization

### Caching Strategy

**Voice Profiles:**
- Stored in `executives.voice_metadata` (JSONB)
- Generated once, reused for all future posts
- Saves ~$0.015 per generation

**Vector Search:**
- pgvector indexes on `executive_posts.embedding`
- Fast cosine similarity search
- Sub-100ms retrieval

### Connection Pooling

Supabase client is singleton:
```python
class SupabaseClient:
    _instance: Optional[Client] = None
    # Reused across all requests
```

---

## 🐛 Debugging Tips

### Enable Debug Logging
```bash
LOG_LEVEL=DEBUG uvicorn app.main:app --reload
```

### Check Database State
```sql
-- Count posts by status
SELECT status, COUNT(*) 
FROM generated_posts 
GROUP BY status;

-- Check scraping status
SELECT name, scraping_status, posts_scraped_count 
FROM executives;

-- View recent costs
SELECT operation, SUM(cost_usd) as total
FROM cost_tracking
WHERE created_at > NOW() - INTERVAL '1 day'
GROUP BY operation;
```

### Common Issues

1. **"Voice match score too low"**
   - Add 2-3 more diverse sample posts
   - Regenerate voice profile: `POST /api/executives/{id}/voice-profile/regenerate`

2. **"Generation timeout"**
   - Check voice profile is cached
   - Monitor Anthropic/Perplexity API rate limits

3. **"Post ID type error"**
   - Remember: Post IDs are `int`, not UUID
   - Use `post_id` directly, no `str()` conversion

---

## 🎓 Summary

### What You Need to Remember

1. **Database = Supabase (PostgreSQL)**
   - Projects → Executives → Sample Posts → Generated Posts
   - Voice profiles cached in `executives.voice_metadata`
   - Post IDs are **integers**, not UUIDs

2. **Content Flow = Multi-Agent Pipeline**
   - Research (once) → Generate/Validate Loop (3x max) → Save
   - Target: confidence ≥0.7, voice match ≥8.0

3. **Key Services**
   - Orchestrator: Coordinates all agents
   - Voice Profile: Caches executive voice analysis
   - Auto Scheduler: Maintains 7-day post buffer

4. **API Pattern**
   ```python
   supabase = get_supabase()
   result = supabase.table("table_name").select("*").eq("id", id).execute()
   data = result.data
   ```

5. **Cost Tracking**
   - Every AI operation tracked in `cost_tracking` table
   - Typical post: $0.03-0.08

---

## 📚 Related Documentation

- `Notes/Backend.md` - Bug fixes and feature notes
- `backend/database/001_initial_schema.sql` - Full schema
- `README.md` - High-level project overview
- `backend/WRITER_AGENT_IMPLEMENTATION.md` - Writer agent details

