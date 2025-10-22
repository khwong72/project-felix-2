# Flywheel - AI-Powered Executive Content Platform

> Enterprise-grade content generation platform that creates authentic, voice-matched LinkedIn content for executives using advanced multi-agent AI systems.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.1-61DAFB?logo=react)](https://react.dev/)
[![Claude](https://img.shields.io/badge/Claude-4.5%20Sonnet-8A4FFF)](https://www.anthropic.com/claude)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 🌟 Overview

Flywheel is a production-ready AI content generation platform that creates LinkedIn posts indistinguishable from an executive's authentic voice. Using advanced voice analysis, multi-agent orchestration, and RAG (Retrieval-Augmented Generation), Flywheel ensures every piece of content maintains the executive's unique style, tone, and communication patterns.

### Key Features

- **🎯 Voice Matching System**: Analyzes sample posts to create detailed voice fingerprints, achieving 85%+ similarity scores
- **🤖 Multi-Agent Architecture**: 6 specialized AI agents working in concert for research, writing, fact-checking, and style validation
- **📊 Quality Assurance**: Automated fact-checking, style validation, and confidence scoring with iterative refinement
- **💾 Smart Caching**: Voice profiles cached in database for optimal performance and cost efficiency
- **🎨 Modern UI**: Production-ready React frontend with intuitive voice training and content management
- **📈 Cost Tracking**: Comprehensive API usage monitoring and cost attribution per user

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         React Frontend                          │
│  (Project Management • Voice Training • Content Generation)     │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          │ REST API
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FastAPI Backend                           │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Multi-Agent Orchestrator                    │   │
│  │                                                          │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │   │  
│  │  │   Voice      │  │  Research    │  │   Writer     │    │   │
│  │  │  Analysis    │  │    Agent     │  │   Agent      │    │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘    │   │
│  │                                                          │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │   │
│  │  │    Fact      │  │    Style     │  │    Voice     │    │   │
│  │  │   Checker    │  │   Validator  │  │  Comparison  │    │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘    │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Services: Vector • Voice Profile • Quality • Cost       │   │ 
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│              Supabase (PostgreSQL + pgvector)                   │
│  • Projects & Executives  • Sample Posts (w/ embeddings)        │
│  • Generated Content      • Voice Profiles (cached)             │
│  • Cost Tracking          • Citations & Metadata                │
└─────────────────────────────────────────────────────────────────┘
                          │
                ┌─────────┴─────────┐
                ▼                   ▼
     ┌──────────────────┐  ┌──────────────────┐
     │  Anthropic API   │  │  Perplexity API  │
     │  (Claude 3.5)    │  │  (Research)      │
     └──────────────────┘  └──────────────────┘
```

### Technology Stack

#### Backend
- **Framework**: FastAPI 0.115.0 (async, high-performance)
- **AI Model**: Claude 3.5 Sonnet via Anthropic SDK
- **Database**: Supabase (PostgreSQL + pgvector for vector similarity)
- **Research**: Perplexity API for real-time web research
- **Validation**: Pydantic 2.9.0 for data validation
- **HTTP**: httpx for async external API calls

#### Frontend
- **Framework**: React 19.1 with Vite
- **State**: Zustand for global state management
- **HTTP**: Axios for API communication
- **UI**: Tailwind CSS + Lucide icons
- **Notifications**: React Hot Toast

#### Infrastructure
- **Database**: Supabase (managed PostgreSQL with pgvector)
- **Vector Search**: pgvector extension for RAG
- **Authentication**: API key-based authentication
- **Logging**: Structured JSON logging

---

## 📸 Screenshots

### Desktop Application
The Flywheel interface provides an intuitive dashboard for managing projects, executives, and content generation:

- **Project Management**: Create and manage multiple client projects with custom settings and goals
- **Executive Profiles**: Set up executive profiles with LinkedIn URLs and bio information
- **Voice Training**: Upload sample posts to train the AI on the executive's unique voice and writing style
- **Content Generation**: Generate authentic LinkedIn posts with voice matching and quality validation
- **Dashboard Analytics**: Track generated content, engagement metrics, and API costs in real-time

### Mobile Responsive
The platform is fully responsive and works seamlessly on mobile devices, allowing executives to generate content on the go.

---

## 🚀 Quick Start

### Prerequisites

- **Python** 3.10 or higher
- **Node.js** 18 or higher
- **Supabase** account (free tier available)
- **API Keys**:
  - Anthropic API key ([get here](https://console.anthropic.com/))
  - Perplexity API key ([get here](https://www.perplexity.ai/api-platform))

### Backend Setup

1. **Clone and navigate to backend**
```bash
git clone <repository-url>
cd flywheel-mvp/backend
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file in the `backend` directory:

```bash
# API Keys
ANTHROPIC_API_KEY=sk-ant-xxxxx
PERPLEXITY_API_KEY=pplx-xxxxx

# Supabase Configuration
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGc...
SUPABASE_SERVICE_KEY=eyJhbGc...  # Service role key for admin operations

# Optional: OpenAI for embeddings (if not using Supabase embeddings)
OPENAI_API_KEY=sk-xxxxx

# Application Settings
ENVIRONMENT=development
LOG_LEVEL=INFO
```

5. **Run the development server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd ../frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Configure environment**

Create a `.env` file in the `frontend` directory:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

4. **Run development server**
```bash
npm run dev
```

The frontend will be available at http://localhost:5173

---

## 📡 API Documentation

### Authentication

All endpoints require authentication via the `X-API-Key` header:

```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/projects
```

### Core Endpoints

#### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/projects` | Create a new project |
| GET | `/api/projects` | List all projects for user |
| GET | `/api/projects/{id}` | Get project details |
| PATCH | `/api/projects/{id}` | Update project |
| DELETE | `/api/projects/{id}` | Delete project |

#### Executives
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/executives` | Create executive profile |
| GET | `/api/executives/{id}` | Get executive details |
| GET | `/api/executives/project/{project_id}` | List executives by project |
| PATCH | `/api/executives/{id}` | Update executive |
| DELETE | `/api/executives/{id}` | Delete executive |
| POST | `/api/executives/{id}/voice-profile/regenerate` | Regenerate voice profile |

#### Sample Posts (Voice Training)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/sample-posts` | Add sample post for voice training |
| GET | `/api/sample-posts/executive/{id}` | Get sample posts for executive |
| DELETE | `/api/sample-posts/{id}` | Delete sample post |

#### Content Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/generation/generate` | Generate new content |
| GET | `/api/posts/executive/{id}` | List generated posts |
| GET | `/api/posts/{id}` | Get post details |
| PATCH | `/api/posts/{id}` | Update generated post |
| DELETE | `/api/posts/{id}` | Delete post |

### Example: Generate Content

```bash
curl -X POST http://localhost:8000/api/generation/generate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "executive_id": "123e4567-e89b-12d3-a456-426614174000",
    "topic": "The future of AI in enterprise software",
    "style_preset": "thought_leadership"
  }'
```

**Response:**
```json
{
  "content": "Generated LinkedIn post...",
  "confidence_score": 0.87,
  "iterations": 2,
  "voice_match": {
    "score": 8.5,
    "feedback": "Excellent match - captures tone and structure perfectly"
  },
  "facts": [
    {
      "claim": "AI adoption in enterprise increased 45% in 2024",
      "source": "https://source-url.com",
      "verified": true
    }
  ],
  "quality_metrics": {
    "word_count": 287,
    "burstiness": 8.9,
    "sentence_variety": "high"
  }
}
```

---

## 🎯 User Guide

### 1. Set Up Your Project

1. Create a project in the UI or via API
2. Define your project goals, industry, and content strategy

### 2. Add Executives

1. Create executive profiles with name, title, LinkedIn URL, and bio
2. Upload 3-5 high-quality sample posts for each executive
   - **Best results**: Recent posts (last 6 months)
   - **Variety**: Mix of different topics and styles
   - **Length**: Full posts, not snippets

### 3. Voice Training

The system automatically:
1. Analyzes sample posts to extract voice patterns
2. Creates a detailed voice profile (tone, structure, vocabulary)
3. Caches the profile for fast, cost-effective generation

**Voice profile includes:**
- Tone markers (conversational, authoritative, provocative, etc.)
- Sentence structure patterns (avg length, question usage)
- Vocabulary preferences (common phrases, favorite words)
- Content patterns (storytelling, data usage, formatting)
- Specific writing instructions

### 4. Generate Content

1. Select an executive
2. Enter a topic or prompt
3. Choose a style preset (optional)
4. Click "Generate"

The system will:
- Research the topic using Perplexity
- Generate content matching the executive's voice
- Fact-check all claims with citations
- Validate style and tone
- Score voice similarity (target: ≥8.0/10)
- Refine iteratively if needed (up to 3 iterations)

### 5. Review and Publish

1. Review the generated content in the UI
2. Edit if desired (maintains version history)
3. Copy to clipboard for LinkedIn
4. Track engagement metrics over time

---

## 🤖 Agent System Details

### Voice Analysis Agent
- **Purpose**: Analyze sample posts to create voice profiles
- **Output**: Structured voice fingerprint with tone, structure, vocabulary patterns
- **Caching**: Profiles cached in database, regenerated only when sample posts change

### Research Agent
- **Purpose**: Gather current information on topics via Perplexity API
- **Output**: Relevant facts, statistics, and insights with sources
- **Cost**: ~$0.002-0.01 per query

### Writer Agent
- **Purpose**: Generate content using voice profile and research
- **Features**: Voice-guided prompting, style presets, iterative refinement
- **Cost**: ~$0.02-0.05 per generation

### Fact Checker Agent
- **Purpose**: Verify factual claims and add citations
- **Output**: Verified claims with source URLs
- **Confidence**: Reports confidence level for each claim

### Style Agent
- **Purpose**: Validate content against style rules
- **Checks**: Forbidden words, AI markers, sentence variety (burstiness)
- **Standards**: Ensures natural, human-like writing

### Voice Comparison Agent
- **Purpose**: Score generated content against sample posts
- **Output**: 0-10 similarity score with detailed feedback
- **Threshold**: Content must score ≥8.0 to pass

---

## 📊 Database Schema

```sql
-- Core tables
users
├── id (uuid, PK)
├── email (text, unique)
├── api_key (text, unique)
└── tier (text)

projects
├── id (uuid, PK)
├── user_id (uuid, FK → users)
├── name (text)
├── industry (text)
└── content_goals (text)

executives
├── id (uuid, PK)
├── project_id (uuid, FK → projects)
├── name (text)
├── title (text)
├── linkedin_url (text)
├── bio (text)
├── voice_metadata (jsonb)  -- Cached voice profiles
└── default_style (text)

executive_posts (sample posts)
├── id (uuid, PK)
├── executive_id (uuid, FK → executives)
├── content (text)
├── platform (text)
├── engagement_metrics (jsonb)
└── embedding (vector(1536))  -- pgvector for RAG

generated_posts
├── id (uuid, PK)
├── executive_id (uuid, FK → executives)
├── content (text)
├── topic (text)
├── confidence_score (decimal)
├── voice_match_score (decimal)
├── burstiness_score (decimal)
└── fact_check_results (jsonb)

citations
├── id (uuid, PK)
├── post_id (uuid, FK → generated_posts)
├── claim (text)
├── source_url (text)
└── verified (boolean)

cost_tracking
├── id (uuid, PK)
├── user_id (uuid, FK → users)
├── operation_type (text)
├── tokens_used (integer)
├── cost_usd (decimal)
└── created_at (timestamp)
```

---

## 🔧 Configuration

### Environment Variables

#### Required
```bash
ANTHROPIC_API_KEY         # Anthropic API key for Claude
PERPLEXITY_API_KEY        # Perplexity API key for research
SUPABASE_URL              # Your Supabase project URL
SUPABASE_KEY              # Supabase anon key
SUPABASE_SERVICE_KEY      # Supabase service role key
```

#### Optional
```bash
OPENAI_API_KEY            # For OpenAI embeddings (alternative to Supabase)
ENVIRONMENT               # development | production (default: development)
LOG_LEVEL                 # DEBUG | INFO | WARNING | ERROR (default: INFO)
MAX_ITERATIONS            # Max refinement iterations (default: 3)
VOICE_MATCH_THRESHOLD     # Min voice match score (default: 8.0)
CONFIDENCE_THRESHOLD      # Min confidence score (default: 0.7)
```

### Style Presets

Configure default style presets in `backend/app/agents/constants.py`:

```python
STYLE_PRESETS = {
    "thought_leadership": "Authoritative, insightful, forward-thinking",
    "personal_story": "Authentic, vulnerable, narrative-driven",
    "industry_news": "Timely, analytical, newsworthy",
    "how_to": "Educational, actionable, clear",
    "hot_take": "Provocative, opinionated, bold"
}
```

---

## 💰 Cost Tracking

The system tracks costs for all AI operations:

- **Voice Analysis**: ~$0.015 (one-time per executive, cached)
- **Research (Perplexity)**: ~$0.002-0.01 per query
- **Content Generation (Claude)**: ~$0.025 per generation
- **Voice Comparison**: ~$0.008 per iteration
- **Fact Checking**: ~$0.010 per check

**Typical cost per generated post**: $0.03-0.08

View costs in the database:
```sql
SELECT
  operation_type,
  SUM(cost_usd) as total_cost,
  SUM(tokens_used) as total_tokens
FROM cost_tracking
WHERE user_id = 'your-user-id'
GROUP BY operation_type;
```

---

## 📈 Performance

### Response Times
- Voice profile generation: 3-5 seconds (cached after first run)
- Content generation: 8-15 seconds (including research and validation)
- Simple CRUD operations: <100ms

### Optimization Features
- Voice profile caching in database
- Connection pooling for database queries
- Async I/O for all external API calls
- Vector similarity search with pgvector indexes

### Scalability
- Horizontally scalable (stateless API)
- Database connection pooling
- Background job queue for long-running operations
- Rate limiting and request throttling

---

## 🔐 Security

### Implemented Security Features
- API key authentication on all endpoints
- User ownership verification for all resources
- Environment variable configuration (no secrets in code)
- Cascade deletes for data integrity
- Input validation via Pydantic schemas
- SQL injection prevention via parameterized queries
- CORS configuration for frontend integration

### Best Practices
- Rotate API keys regularly
- Use service role key only on backend
- Enable row-level security in Supabase
- Monitor API usage for anomalies
- Implement rate limiting in production

---

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest
```

### Run Frontend Tests
```bash
cd frontend
npm run test
```

### Manual Testing

Use the included test script to verify voice profile generation:
```bash
cd backend
python test_voice_prompt.py
```

---

## 📚 Additional Documentation

- **[HOW_IT_WORKS.md](HOW_IT_WORKS.md)**: Detailed system walkthrough
- **[VOICE_MATCHING_GUIDE.md](VOICE_MATCHING_GUIDE.md)**: Voice matching deep dive
- **[PROMPT_EXAMPLE.md](PROMPT_EXAMPLE.md)**: Example prompts and outputs
- **[IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)**: Development progress
- **[QUICKSTART.md](QUICKSTART.md)**: Fast setup guide

---

## 🐛 Troubleshooting

### Common Issues

#### "Voice match score too low (<8.0)"
- **Solution**: Add 2-3 more diverse sample posts
- **Check**: Are sample posts representative of executive's typical style?
- **Action**: Regenerate voice profile: `POST /api/executives/{id}/voice-profile/regenerate`

#### "API key authentication failed"
- **Solution**: Verify API key in `.env` file
- **Check**: Ensure `X-API-Key` header is set in requests
- **Action**: Create new API key if needed

#### "Connection to Supabase failed"
- **Solution**: Check `SUPABASE_URL` and `SUPABASE_KEY` in `.env`
- **Check**: Verify Supabase project is active
- **Action**: Test connection: `curl {SUPABASE_URL}/rest/v1/`

#### "Generation takes too long (>30 seconds)"
- **Solution**: Check if voice profile is cached (should be after first run)
- **Check**: Monitor API rate limits for Anthropic/Perplexity
- **Action**: Review logs for bottlenecks

### Debug Logging

Enable debug logging in `.env`:
```bash
LOG_LEVEL=DEBUG
```

View logs:
```bash
# Backend logs are written to stdout
tail -f backend/logs/app.log
```

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details
