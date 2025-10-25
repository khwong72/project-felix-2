# Project-Felix (Flywheel) - AI Executive Content Platform

An AI-powered platform that generates authentic, voice-matched LinkedIn content for business executives using a sophisticated multi-agent system powered by Claude 3.5 Sonnet.

## Quick Reference

| Aspect | Technology | Location |
|--------|-----------|----------|
| **Backend** | FastAPI (Python) | [backend/app/](backend/app/) |
| **Frontend** | React 19 + Vite | [frontend/src/](frontend/src/) |
| **Database** | Supabase (PostgreSQL + pgvector) | Cloud-hosted |
| **AI Model** | Claude 3.5 Sonnet (Anthropic) | API-based |
| **Research** | Perplexity API | API-based |
| **State Management** | Zustand | [frontend/src/store/](frontend/src/store/) |
| **Styling** | Tailwind CSS + shadcn/ui | [frontend/src/ui/](frontend/src/ui/) |

---

## Project Structure

```
Project-Felix/
├── backend/
│   ├── app/
│   │   ├── api/              # REST API endpoints (6 modules)
│   │   ├── agents/           # Multi-agent AI system (7 agents)
│   │   ├── services/         # Business logic (15+ services)
│   │   ├── models/           # Pydantic schemas & validation
│   │   ├── core/             # Configuration & utilities
│   │   └── main.py           # FastAPI application entry
│   └── requirements.txt      # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── components/       # React components (JSX/TSX mix)
│   │   ├── services/         # API communication layer
│   │   ├── store/            # Zustand state management
│   │   ├── hooks/            # Custom React hooks
│   │   ├── ui/               # shadcn/ui components
│   │   └── App.jsx           # Main application
│   ├── vite.config.js        # Vite build configuration
│   └── package.json          # Frontend dependencies
│
└── Notes/                    # Project documentation
```

---

## Core Functionality

### 1. Project Management
- Create and manage client projects
- Track project-level themes, goals, and tags
- Organize multiple executives per project

### 2. Executive Profile Management
- Store executive profiles (LinkedIn URL, title, bio)
- Cache voice fingerprints for consistent writing style
- Platform-specific voice profiles (LinkedIn, Twitter)
- Automated LinkedIn post scraping via Apify

### 3. Voice Training System
- Upload 3-5 sample posts per executive
- AI analyzes writing patterns:
  - Tone markers (formality, warmth, confidence)
  - Sentence structure and vocabulary
  - Content patterns (storytelling, data-driven)
  - Formatting preferences
- Profiles cached in database for performance
- Uses pgvector for semantic similarity search

### 4. AI Content Generation
- Multi-agent orchestration pipeline (7 agents)
- Iterative refinement (up to 3 iterations)
- Quality thresholds:
  - Minimum confidence: 70%
  - Minimum voice match: 8.0/10
- Real-time web research integration
- Fact-checking with source citations
- Cost tracking per operation (~$0.03-0.08 per post)

### 5. Content Calendar
- Visual calendar interface for scheduled posts
- Track posting history and engagement
- Multi-platform support (LinkedIn, Twitter)

---

## Technology Stack

### Backend
- **FastAPI 0.115.0** - Web framework
- **Claude 3.5 Sonnet** - AI content generation
- **Supabase 2.10.0** - PostgreSQL database + auth
- **pgvector** - Vector embeddings for voice matching
- **Perplexity API** - Real-time web research
- **Pydantic 2.9.0** - Data validation
- **httpx 0.27.0** - Async HTTP client
- **Apify** - LinkedIn scraping automation

### Frontend
- **React 19.1** - UI framework
- **Vite 7.1.7** - Build tool and dev server
- **Zustand 5.0.8** - State management
- **Tailwind CSS 3.4.17** - Styling
- **shadcn/ui** - Component library
- **Axios 1.12.2** - HTTP client
- **React Hook Form 7.65.0** - Form handling
- **Zod 4.1.12** - Schema validation

---

## API Endpoints

Base URL: `http://localhost:8000/api`

### Projects
```
POST   /api/projects                    # Create project
GET    /api/projects                    # List projects
GET    /api/projects/{id}               # Get project
PATCH  /api/projects/{id}               # Update project
DELETE /api/projects/{id}               # Delete project
PUT    /api/projects/{id}/tags          # Update tags
```

### Executives
```
POST   /api/executives                  # Create executive
GET    /api/executives/{id}             # Get executive
GET    /api/executives/project/{project_id}  # List by project
PATCH  /api/executives/{id}             # Update executive
DELETE /api/executives/{id}             # Delete executive
POST   /api/executives/{id}/scrape      # Trigger LinkedIn scraping
GET    /api/executives/{id}/scraping-status  # Check status
```

### Content Generation
```
POST   /api/generate                    # Generate content (main endpoint)
POST   /api/posts/executive/{id}/refresh-posts  # Bulk generation
POST   /api/posts/executive/{id}/test-generate  # Test generation
```

### Sample Posts (Voice Training)
```
POST   /api/sample-posts                # Add sample post
GET    /api/sample-posts/executive/{id} # Get samples
DELETE /api/sample-posts/{id}           # Delete sample
```

### Generated Posts
```
POST   /api/posts                       # Create/publish post
GET    /api/posts/executive/{id}        # List posts
GET    /api/posts/{id}                  # Get post details
PATCH  /api/posts/{id}                  # Update post
DELETE /api/posts/{id}                  # Delete post
GET    /api/posts/executive/{id}/calendar  # Calendar view
```

---

## Multi-Agent AI Architecture

### 7-Agent Orchestration Pipeline

The `ContentOrchestrator` coordinates these agents:

1. **Research Agent** (~$0.005-0.01)
   - Queries Perplexity API for real-time web research
   - Synthesizes insights with Claude

2. **Voice Analysis Agent** (~$0.015, cached)
   - Analyzes sample posts to extract writing patterns
   - Creates voice profile (tone, vocabulary, structure)

3. **Writer Agent** (~$0.02-0.05)
   - Generates content guided by voice profile
   - Uses research data and style presets

4. **Style Agent** (~$0.008)
   - Validates against style rules
   - Identifies AI markers, forbidden words

5. **Fact Checker Agent** (~$0.010)
   - Verifies claims against research sources
   - Generates citations with confidence scores

6. **Voice Comparison Agent** (~$0.008)
   - Uses vector similarity (pgvector + RAG)
   - Scores voice match 0-10

7. **Platform Formatter Agent** (~$0.005)
   - Applies platform-specific formatting
   - LinkedIn emojis, hashtags, etc.

### Generation Loop

```
1. Research (once)
2. Fetch similar posts from vector DB (RAG context)
3. Loop up to 3 times:
   a. Writer generates content
   b. Style validation
   c. Fact checking
   d. Calculate confidence score
   e. IF confidence >= 0.7 → BREAK
   f. ELSE → Provide feedback, iterate
4. Apply platform formatting
5. Return best result
```

**Total cost per post**: $0.03-0.08 USD
**Generation time**: 8-15 seconds

---

## Database Schema

### Key Tables

**projects**
- `id` (PK), `user_id` (FK), `name`, `description`, `tags` (jsonb), `is_active`

**executives**
- `id` (PK), `project_id` (FK), `name`, `title`, `linkedin_url`, `bio`
- `voice_metadata` (jsonb) - Cached voice profile
- `scraping_status`, `posts_scraped_count`, `last_scraped_at`

**executive_posts** (sample posts for voice training)
- `id` (PK), `executive_id` (FK), `content`, `platform`, `posted_date`
- `embedding` (vector(1536)) - For pgvector semantic search

**generated_posts**
- `id` (PK), `executive_id` (FK), `topic`, `content`, `hook`, `platform`
- `status` (DRAFT, PUBLISHED, ARCHIVED, QUEUED)
- `confidence_score`, `burstiness_score`, `research_data` (jsonb)
- `fact_check_results` (jsonb), `research_sources` (jsonb)
- `scheduled_for`

**citations**
- `id` (PK), `post_id` (FK), `claim`, `source_url`, `confidence`

**cost_tracking**
- `id` (PK), `user_id` (FK), `operation`, `tokens_used`, `cost_usd`

---

## Key Services

| Service | Location | Purpose |
|---------|----------|---------|
| **ContentOrchestrator** | [backend/app/agents/orchestrator.py](backend/app/agents/orchestrator.py) | Main generation pipeline |
| **VoiceProfileService** | [backend/app/services/voice_profile_service.py](backend/app/services/voice_profile_service.py) | Manage voice profiles |
| **VectorService** | [backend/app/services/vector_service.py](backend/app/services/vector_service.py) | Vector similarity search |
| **PerplexityService** | [backend/app/services/perplexity.py](backend/app/services/perplexity.py) | Web research API |
| **CostTracker** | [backend/app/services/cost_tracker.py](backend/app/services/cost_tracker.py) | Track API costs |
| **QualityService** | [backend/app/services/quality_service.py](backend/app/services/quality_service.py) | Quality metrics |
| **StyleMetricsService** | [backend/app/services/style_metrics_service.py](backend/app/services/style_metrics_service.py) | Analyze writing style |

---

## Development Setup

### Backend

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux

# 2. Install dependencies
pip install -r backend/requirements.txt

# 3. Configure environment
cp backend/.env.example backend/.env
# Edit with your API keys:
# - ANTHROPIC_API_KEY
# - SUPABASE_URL
# - SUPABASE_KEY
# - PERPLEXITY_API_KEY
# - APOLLO_API_KEY
# - APIFY_API_TOKEN

# 4. Run server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### Frontend

```bash
# 1. Install dependencies
cd frontend
npm install

# 2. Configure environment
cp .env.example .env
# Edit VITE_API_BASE_URL=http://localhost:8000

# 3. Run dev server
npm run dev
```

App: http://localhost:5173

---

## Authentication

**Development Mode**: No authentication required

**Production-Ready** (in code):
- API Key authentication via `X-API-Key` header
- Validated against `users` table
- Test credentials:
  - Email: `test@flywheel.com`
  - API Key: `flywheel-test-key-2025`

---

## Current Development Status

### Version: v1.5
**Branch**: `frontend-modernization`

**Active Modernization Initiative**:
- Converting components from JSX to TypeScript
- Migrating to shadcn/ui component library
- Extracting business logic to custom hooks
- Implementing React Hook Form for better forms
- Feature flag system: `VITE_USE_NEW_COMPONENTS`

**Completed**:
- TypeScript configuration with gradual migration support
- shadcn/ui installed and configured
- Tailwind neutral color palette (purple/pink → neutral)
- TabNavigation refactored to TypeScript ✓

**In Progress**:
- ContentForm (high priority)
- ProjectList
- ExecutiveList
- ContentDisplay
- VoiceTraining

---

## File Locations Reference

### Most Important Backend Files

- [backend/app/main.py](backend/app/main.py) - FastAPI app entry, route registration
- [backend/app/api/generation.py](backend/app/api/generation.py) - Content generation endpoint
- [backend/app/agents/orchestrator.py](backend/app/agents/orchestrator.py) - Multi-agent orchestration
- [backend/app/agents/writer_agent.py](backend/app/agents/writer_agent.py) - Content writer
- [backend/app/agents/voice_analysis_agent.py](backend/app/agents/voice_analysis_agent.py) - Voice profiling
- [backend/app/services/perplexity.py](backend/app/services/perplexity.py) - Web research
- [backend/app/services/cost_tracker.py](backend/app/services/cost_tracker.py) - Cost tracking
- [backend/app/core/config.py](backend/app/core/config.py) - Environment config

### Most Important Frontend Files

- [frontend/src/App.jsx](frontend/src/App.jsx) - Main app with 3-column layout
- [frontend/src/components/ContentForm.jsx](frontend/src/components/ContentForm.jsx) - Content generation form
- [frontend/src/components/ContentDisplay.jsx](frontend/src/components/ContentDisplay.jsx) - Show generated content
- [frontend/src/components/VoiceTraining.jsx](frontend/src/components/VoiceTraining.jsx) - Upload samples
- [frontend/src/components/ProjectList.jsx](frontend/src/components/ProjectList.jsx) - Project management
- [frontend/src/components/ExecutiveList.jsx](frontend/src/components/ExecutiveList.jsx) - Executive management
- [frontend/src/components/PostCalendar.jsx](frontend/src/components/PostCalendar.jsx) - Calendar view
- [frontend/src/services/api.js](frontend/src/services/api.js) - Axios API wrapper
- [frontend/src/store/useStore.js](frontend/src/store/useStore.js) - Zustand state

### Documentation

- [README.md](README.md) - Main project documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick setup guide
- [frontend-modernization.md](frontend-modernization.md) - TypeScript migration strategy
- [Notes/Frontend.md](Notes/Frontend.md) - Frontend architecture details
- [Notes/Backend.md](Notes/Backend.md) - Backend architecture details

---

## Common Tasks

### Generate Content
```bash
# Via API
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "executive_id": 1,
    "topic": "The future of AI in enterprise",
    "platform": "linkedin",
    "style_preset": "thought_leadership"
  }'
```

### Add Sample Posts (Voice Training)
```bash
curl -X POST http://localhost:8000/api/sample-posts \
  -H "Content-Type: application/json" \
  -d '{
    "executive_id": 1,
    "content": "Sample post content...",
    "platform": "linkedin",
    "posted_date": "2024-01-15"
  }'
```

### Trigger LinkedIn Scraping
```bash
curl -X POST http://localhost:8000/api/executives/1/scrape
```

---

## Performance Metrics

- **Voice profile generation**: 3-5 seconds (cached after first generation)
- **Content generation**: 8-15 seconds
- **API CRUD operations**: <100ms
- **Vector similarity search**: <50ms (pgvector indexed)

---

## Cost Model

| Operation | Cost | Notes |
|-----------|------|-------|
| Voice Analysis | $0.015 | One-time, cached |
| Research | $0.002-0.01 | Per query |
| Content Generation | $0.025-0.05 | Per attempt |
| Voice Comparison | $0.008 | Per iteration |
| Fact Checking | $0.010 | Per check |
| **Total per post** | **$0.03-0.08** | Typical range |

---

## Testing & Debugging

### API Health Check
```bash
curl http://localhost:8000/health
```

### Check Scraping Status
```bash
curl http://localhost:8000/api/executives/1/scraping-status
```

### View API Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Known Issues & Limitations

1. **Authentication**: Currently disabled in development mode
2. **Rate Limiting**: Not implemented yet
3. **Error Handling**: Some edge cases need improvement
4. **TypeScript Migration**: Still in progress for frontend components
5. **Tests**: Test coverage needs improvement

---

## Next Steps & Roadmap

### Immediate Priorities
1. Complete TypeScript migration for remaining components
2. Implement comprehensive error handling
3. Add rate limiting for API endpoints
4. Improve test coverage (backend and frontend)
5. Enable authentication in production

### Future Enhancements
1. Multi-platform support (Twitter, Instagram)
2. Advanced analytics and engagement tracking
3. A/B testing for content variations
4. Bulk content generation workflows
5. Real-time collaboration features
6. White-label support for agencies

---

## Support & Resources

- **API Documentation**: http://localhost:8000/docs (when running)
- **Project README**: [README.md](README.md)
- **Quick Start Guide**: [QUICKSTART.md](QUICKSTART.md)
- **Frontend Migration Guide**: [frontend-modernization.md](frontend-modernization.md)

---

Last Updated: 2025-10-25
