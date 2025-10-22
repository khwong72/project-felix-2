# 🚀 Flywheel MVP - Quick Start Guide

## Phase 1 Complete! Here's how to get running:

### Step 1: Set up your environment

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Step 2: Configure your .env file

```bash
# Copy the example file
copy .env.example .env

# Edit .env with your actual keys:
# - ANTHROPIC_API_KEY (get from console.anthropic.com)
# - SUPABASE_URL (already set: https://cvnpzcvikfjbpemuyonm.supabase.co)
# - SUPABASE_KEY (get from Supabase dashboard)
# - SUPABASE_SERVICE_ROLE_KEY (get from Supabase dashboard)
# - OPENAI_API_KEY (get from platform.openai.com)
```

### Step 3: Start the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Step 4: Test the API

**Option A: Use the test script**
```bash
python test_api.py
```

**Option B: Use the API docs**
1. Go to http://localhost:8000/docs
2. Click "Authorize" button
3. Enter API key: `flywheel-test-key-2025`
4. Try creating a project!

**Option C: Use curl**
```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -H "X-API-Key: flywheel-test-key-2025" \
  -d "{\"name\": \"My Company\", \"industry\": \"Tech\"}"
```

---

## ✅ What's Working

- Full CRUD for Projects, Executives, and Posts
- API key authentication
- Database with pgvector for embeddings
- Request logging and error handling
- CORS configured for frontend

---

## 🔑 Test User Credentials

A test user has been created for you:

- **Email**: test@flywheel.com
- **API Key**: `flywheel-test-key-2025`
- **Tier**: free

Use this API key in the `X-API-Key` header for all requests.

---

## 📊 Database Access

Your Supabase project: `cvnpzcvikfjbpemuyonm`

Tables created:
- users
- projects
- executives
- executive_posts (with vector embeddings)
- generated_posts
- citations
- cost_tracking

View data at: https://supabase.com/dashboard/project/cvnpzcvikfjbpemuyonm

---

## 🐛 Troubleshooting

**Server won't start:**
- Check your .env file has all required keys
- Verify Python 3.10+ is installed
- Make sure virtual environment is activated

**401 Unauthorized:**
- Add `X-API-Key: flywheel-test-key-2025` header

**500 Internal Server Error:**
- Check server logs for details
- Verify Supabase credentials in .env

**Import errors:**
- Make sure you're in the backend directory
- Run `pip install -r requirements.txt` again

---

## 📚 Next Steps

Once Phase 1 is working, you can:

1. Create your own user with a secure API key
2. Add real project and executive data
3. Move on to Phase 2: Multi-agent content generation system

---

## 🎯 Phase 2 Preview

Coming next:
- Research Agent (Tavily integration)
- Writer Agent (Claude for content generation)
- Style Agent (AI marker detection)
- Fact Checker Agent
- Vector similarity search for voice matching
- POST /api/generate endpoint

---

Need help? Check the main README.md for full documentation!
