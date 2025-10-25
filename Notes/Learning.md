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