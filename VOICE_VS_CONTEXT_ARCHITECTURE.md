# Voice vs. Context Architecture in Project Felix

## Overview

The system separates **VOICE** (how the executive writes) from **CONTEXT** (what they write about) to enable authentic content generation. Here's the breakdown:

---

## 🎯 VOICE - "How to Write"

Voice represents the **writing style, tone, and patterns** that make an executive's content unique and recognizable.

### Database Storage

#### `executives` table:
```sql
voice_metadata JSONB  -- Cached voice analysis profile
```

The `voice_metadata` field stores:
- **Platform-specific profiles**: `linkedin_profile`, `twitter_profile`
- **General fallback profile** (for backward compatibility)
- **Generated timestamp** and **sample count**

Structure:
```json
{
  "linkedin_profile": {
    "profile": { /* voice analysis */ },
    "statistical_metrics": { /* sentence/word stats */ },
    "usage": { /* token counts */ },
    "sample_count": 15,
    "generated_at": "2025-01-15T10:30:00"
  },
  "twitter_profile": { /* similar structure */ }
}
```

### Voice Components

#### 1. **Subjective Analysis** (from `VoiceAnalysisAgent`)
Located in: `backend/app/agents/voice_analysis_agent.py`

Extracts through AI analysis:
- **Tone Scores** (HIGHEST PRIORITY):
  - `formality_score` (1-10): casual vs formal
  - `warmth_score` (1-10): distant vs personal
  - `confidence_score` (1-10): humble vs assertive
  - Contractions usage frequency
  - Passive voice frequency
  - Example phrases (formal, casual, signature)

- **Sentence Structure**:
  - Average length patterns
  - Question usage frequency
  - Short punchy vs long flowing style
  - Paragraph patterns

- **Vocabulary**:
  - Common phrases and favorite words
  - Metaphor and jargon usage
  - Technical level

- **Content Patterns**:
  - Storytelling style
  - Data/statistics usage
  - Rhetorical questions
  - Opening/closing styles
  - Calls to action

- **Formatting**:
  - Line break frequency
  - Emoji usage
  - Bullet points/lists
  - Hashtag patterns

#### 2. **Statistical Metrics** (from `StyleMetricsService`)
Located in: `backend/app/services/style_metrics_service.py`

Calculates objective measurements:
- **Sentence statistics**: avg/min/max length, variance
- **Word statistics**: avg word length, syllable patterns
- **Lexical diversity**: vocabulary richness
- **Readability scores**: complexity metrics
- **Punctuation patterns**: question marks, exclamations, etc.

### Voice Generation Flow

```
Sample Posts (executive_posts table)
    ↓
VoiceAnalysisAgent.analyze_voice()
    → Claude analyzes posts for subjective patterns
    → Returns tone, structure, vocabulary patterns
    ↓
StyleMetricsService.analyze_samples()
    → Calculates statistical metrics
    → Returns quantifiable patterns
    ↓
Combined into voice_profile
    ↓
Stored in executives.voice_metadata (with platform key)
    ↓
Cached for 30 days (regenerated if sample count changes)
```

### Voice Retrieval & Caching

Managed by: `VoiceProfileService` (`backend/app/services/voice_profile_service.py`)

**Cache Strategy**:
- Checks if valid cached profile exists
- Valid if:
  - voice_metadata exists
  - Sample count hasn't changed significantly (±1)
  - Platform-specific profile exists (if requested)
  - Profile is recent (<30 days - optional)

**Platform-Specific Profiles**:
- Profiles can be generated per platform (LinkedIn, Twitter)
- Stored as separate keys: `linkedin_profile`, `twitter_profile`
- Uses only samples from that platform for better accuracy
- Falls back to general profile if platform-specific unavailable

---

## 📚 CONTEXT - "What to Write About"

Context represents the **subject matter, research, and environmental information** that informs the content.

### Database Storage

#### `generated_posts` table:
```sql
research_data JSONB         -- Raw research insights
research_sources JSONB      -- Source URLs and citations
fact_check_results JSONB    -- Verification results
```

### Context Components

#### 1. **Research Data** (from `ResearchAgent`)
Located in: `backend/app/agents/research_agent.py`

Provides topic insights:
- Perplexity API search results
- Claude synthesis of research
- Key facts and statistics
- Different perspectives
- Current trends
- Source URLs for citation

#### 2. **RAG Context** (from `VectorService`)
Located in: `backend/app/services/vector_service.py`

Retrieves relevant background:

**Executive's Past Posts** (`executive_posts` table):
```sql
content TEXT                -- Post content
platform TEXT               -- linkedin/twitter
posted_date DATE           -- When published
embedding vector(1536)     -- For semantic search (future)
```

**Competitor Patterns** (`competitor_posts` table):
- Competitor post content
- Style analysis
- Helps differentiate voice

**Company Assets** (`company_assets` table):
- White papers
- Case studies
- Reports
- Filtered by topic relevance

#### 3. **Current News** (from `NewsService`)
Located in: `backend/app/services/news_service.py`

Provides timely context:
- Recent industry news (last 7 days)
- Trending topics
- Newsworthy angles

### Context Retrieval Flow

```
Topic Input
    ↓
ResearchAgent.research(topic)
    → Perplexity search
    → Claude synthesis
    → Returns insights + sources
    ↓
VectorService.get_similar_posts(executive_id, platform)
    → Platform-filtered sample posts
    → Executive's past content on similar topics
    ↓
VectorService.get_competitor_patterns(project_id)
    → Competitor posts for differentiation
    ↓
VectorService.get_company_assets(project_id, topic)
    → Relevant company materials
    ↓
NewsService.get_recent_news(topic)
    → Timely industry news
    ↓
Combined into context package
    → Passed to WriterAgent
```

---

## 🔄 How Voice + Context Combine

### Content Generation Pipeline (Orchestrator)

Located in: `backend/app/services/orchestrator.py`

```
1. RESEARCH (Context) - Runs Once
   ↓
2. VOICE RETRIEVAL - Runs Once
   ├── Get platform-specific samples
   ├── Get/generate voice profile
   └── Get competitor patterns, assets, news
   ↓
3. GENERATION LOOP (max 3 iterations)
   ├── WriterAgent generates content
   │   ├── System prompt: VOICE profile + samples
   │   └── User message: CONTEXT (research + assets + news)
   ├── StyleAgent validates style
   ├── FactCheckerAgent verifies claims
   ├── QualityService calculates metrics
   ├── VoiceComparisonAgent checks authenticity
   └── If confidence < 0.7, retry with feedback
   ↓
4. PLATFORM FORMATTING
   ↓
5. RETURN BEST RESULT
```

### WriterAgent Prompt Structure

Located in: `backend/app/agents/writer_agent.py`

**System Prompt** (VOICE):
```
1. Executive name and ghostwriting context
2. TONE SCORES (formality, warmth, confidence)
3. Voice profile details (structure, vocabulary, formatting)
4. 5 sample posts for direct pattern matching
5. Style preset instructions
6. Forbidden words/chars (AI detection avoidance)
```

**User Message** (CONTEXT):
```
1. Topic to write about
2. Research insights (Perplexity + Claude)
3. Competitor patterns (optional)
4. Company assets (optional)
5. Recent news (optional)
6. Feedback from previous iteration (if retry)
```

### Key Separation Benefits

1. **Voice is reusable**: Once analyzed, can be applied to any topic
2. **Context is fresh**: New research for each post
3. **Platform-specific**: Voice adapts to LinkedIn vs Twitter
4. **Scalable**: Can generate multiple posts without re-analyzing voice
5. **Quality control**: Voice comparison agent validates authenticity

---

## 🔍 Quality Assurance

### Voice Matching Validation

**VoiceComparisonAgent** (`backend/app/agents/voice_comparison_agent.py`):
- Compares generated content against voice profile
- Checks tone scores match
- Verifies structural patterns
- Validates vocabulary usage
- Scores authenticity (0.0 - 1.0)

**EmbeddingService** (`backend/app/services/embedding_service.py`):
- TF-IDF semantic similarity
- Compares generated content to sample posts
- Provides similarity scores
- Lightweight MVP approach (future: transformer embeddings)

### Content Validation

**StyleAgent** (`backend/app/agents/style_agent.py`):
- Checks forbidden words/chars
- Validates word count
- Ensures natural language
- Flags AI markers

**FactCheckerAgent** (`backend/app/agents/fact_checker_agent.py`):
- Verifies claims against research sources
- Provides confidence scores
- Identifies unsupported statements

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    DATABASE (Supabase)                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  executives                    executive_posts                │
│  ├── name                      ├── content                    │
│  ├── linkedin_url              ├── platform                   │
│  └── voice_metadata (VOICE)    ├── posted_date                │
│      ├── linkedin_profile      └── embedding                  │
│      └── twitter_profile                                      │
│                                                               │
│  generated_posts               research_sources               │
│  ├── content                   ├── url                        │
│  ├── research_data (CONTEXT)   └── confidence                 │
│  ├── research_sources (CONTEXT)                               │
│  └── fact_check_results                                       │
│                                                               │
│  competitors                   company_assets                 │
│  ├── competitor_posts          ├── title                      │
│  └── style_analysis            ├── content                    │
│                                └── keywords                    │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      ORCHESTRATOR                            │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  1. ResearchAgent (CONTEXT)                                  │
│     └── Perplexity + Claude → research insights              │
│                                                               │
│  2. VoiceProfileService (VOICE)                              │
│     ├── Get platform-specific samples                        │
│     └── Get/generate voice profile (cached)                  │
│                                                               │
│  3. VectorService (CONTEXT)                                  │
│     ├── Get similar posts                                    │
│     ├── Get competitor patterns                              │
│     ├── Get company assets                                   │
│     └── Get recent news                                      │
│                                                               │
│  4. WriterAgent                                              │
│     ├── System: VOICE profile + samples                      │
│     └── User: CONTEXT (research + assets + news)             │
│                                                               │
│  5. Validation Loop                                          │
│     ├── StyleAgent                                           │
│     ├── FactCheckerAgent                                     │
│     ├── VoiceComparisonAgent                                 │
│     └── QualityService                                       │
│                                                               │
│  6. PlatformFormatterAgent                                   │
│     └── Apply platform-specific formatting                   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                              ↓
                    Generated Post (Ready to Publish)
```

---

## 🎨 Example: How a Post is Generated

### Input
```
Executive: "Sarah Chen"
Platform: "linkedin"
Topic: "The future of remote work"
Style: "thought_leadership"
```

### Step 1: Get VOICE
```
VoiceProfileService:
  → Check cache for linkedin_profile
  → If missing/stale:
      → Get Sarah's LinkedIn posts
      → VoiceAnalysisAgent analyzes samples
      → Extract: formality=6, warmth=8, confidence=7
      → Extract: uses questions, personal stories, 15-word sentences
      → Store in voice_metadata.linkedin_profile
  → Return cached profile
```

### Step 2: Get CONTEXT
```
ResearchAgent:
  → Perplexity search: "future of remote work 2025"
  → Claude synthesis: key trends, statistics, perspectives
  
VectorService:
  → Sarah's past LinkedIn posts (15 most recent)
  → Competitor posts about remote work (5 posts)
  → Company white papers on workplace trends (2 assets)
  
NewsService:
  → Recent news about remote work (last 7 days, 5 articles)
```

### Step 3: Generate Content
```
WriterAgent:
  System Prompt (VOICE):
    "You are ghostwriting for Sarah Chen.
     TONE: Formality=6, Warmth=8, Confidence=7
     She uses questions to engage readers.
     She tells personal stories.
     Average sentence length: 15 words.
     Sample posts: [5 examples]"
  
  User Message (CONTEXT):
    "Topic: The future of remote work
     Research insights: [Perplexity results]
     Key trends: hybrid models, async collaboration
     Statistics: 73% of companies plan hybrid...
     Company assets: [white paper summaries]
     Recent news: [5 news snippets]"
  
  → Claude generates post matching Sarah's voice + using context
```

### Step 4: Validate
```
VoiceComparisonAgent:
  → Compare generated post to voice profile
  → Check tone scores match
  → Verify structural patterns
  → Score: 0.85 (good match)
  
StyleAgent:
  → Check no forbidden words
  → Validate word count
  → Check no AI markers
  
FactCheckerAgent:
  → Verify statistics cited
  → Check claims against sources
  → Confidence: 0.92
```

### Output
```json
{
  "content": "Have you noticed how remote work is evolving? \n\nLast week...",
  "confidence_score": 0.88,
  "voice_authenticity": 0.85,
  "research_sources": [
    {"url": "...", "confidence": 0.95}
  ],
  "style_issues": []
}
```

---

## 🚀 Key Takeaways

### VOICE Storage
- **Where**: `executives.voice_metadata` (JSONB)
- **What**: Tone scores, structure patterns, vocabulary, formatting
- **How**: AI analysis + statistical metrics
- **When**: Generated once, cached per platform
- **Why**: Reusable style template

### CONTEXT Storage
- **Where**: `generated_posts.research_data` (JSONB)
- **What**: Research insights, sources, facts, news
- **How**: Perplexity search + Claude synthesis + RAG retrieval
- **When**: Fresh for each generation
- **Why**: Topic-specific information

### Why Separate?
1. **Efficiency**: Voice analyzed once, used for many posts
2. **Accuracy**: Platform-specific voice profiles
3. **Quality**: Separate validation for style vs. content
4. **Scalability**: Parallel processing possible
5. **Flexibility**: Can mix any voice with any context

---

## 📁 Key Files Reference

### Voice Management
- `backend/app/agents/voice_analysis_agent.py` - AI voice analysis
- `backend/app/services/voice_profile_service.py` - Caching & retrieval
- `backend/app/services/style_metrics_service.py` - Statistical analysis
- `backend/app/agents/voice_comparison_agent.py` - Authenticity validation
- `backend/app/services/embedding_service.py` - Semantic similarity

### Context Management
- `backend/app/agents/research_agent.py` - Topic research
- `backend/app/services/vector_service.py` - RAG retrieval
- `backend/app/services/news_service.py` - Current news
- `backend/app/services/perplexity_service.py` - Web search

### Orchestration
- `backend/app/services/orchestrator.py` - Main pipeline
- `backend/app/agents/writer_agent.py` - Content generation
- `backend/app/services/quality_service.py` - Quality metrics

### Database
- `backend/database/001_initial_schema.sql` - Schema definition
- `backend/app/core/supabase.py` - DB client

---

## 💡 Future Enhancements

### Voice
- Upgrade to transformer-based embeddings (sentence-transformers)
- Real-time voice drift detection
- Multi-language voice profiles
- Voice blending for co-authored content

### Context
- pgvector semantic search (already set up in schema)
- Automatic topic clustering
- Conversation threading for engagement
- Real-time trending topic detection

### Integration
- A/B testing different voice parameters
- Engagement prediction models
- Automated feedback loop from post performance
- Cross-platform voice adaptation


