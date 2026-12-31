# 🔬 Academic Novelty Checker Agent

An autonomous Full-Stack AI Agent designed to streamline academic literature reviews and assess the novelty of proposed research pipelines. Built with a modern Agentic Workflow, this tool leverages live internet search and Large Language Models to compare user-provided abstracts against published papers.

## 🚀 Features

- **Agentic AI Workflow:** Utilizes **LangGraph** to autonomously formulate search queries and execute function calls.
- **Live Literature Search:** Integrates **SerpApi** to dynamically scrape and analyze abstracts from Google Scholar.
- **Novelty Assessment:** Automatically generates detailed, cited Markdown reports outlining structural similarities, novelty ratings, and recommendations for improvement.
- **Full-Stack Architecture:** 
  - **Backend:** A robust **FastAPI** Python server handling the LangChain/LangGraph agent loops.
  - **Frontend:** A modern, responsive **React (Vite)** web application featuring a sleek Glassmorphism UI.

## 🛠️ Tech Stack

- **AI Framework:** LangChain, LangGraph
- **LLM:** Google Gemini Flash (3.6) / OpenAI GPT-4o-mini
- **Backend Server:** Python, FastAPI, Uvicorn
- **Frontend UI:** React, Vite, CSS (Glassmorphism), React-Markdown
- **External Tools:** SerpApi (Google Scholar Search)

## ⚙️ Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/JohnAnnish/academic-novelty-agent.git
cd academic-novelty-agent
```

### 2. Set up the Backend (FastAPI + AI Agent)
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```
*Create a `.env` file in the root directory and add your API keys:*
```env
GOOGLE_API_KEY="your_gemini_key"
SERPAPI_API_KEY="your_serpapi_key"
```
Set optional `GOOGLE_MODEL` or `OPENAI_MODEL` in the backend environment to a model available to your provider account. A configured OpenAI key takes precedence over Google; the existing default model names are retained.

*Start the backend server:*
```bash
python api.py
```

### 3. Set up the Frontend (React UI)
Open a new terminal window from the repository root:
```bash
cd frontend
npm ci
npm run dev
```
The frontend defaults to `http://127.0.0.1:8000`. To use another backend, set `VITE_API_BASE_URL` in `frontend/.env.local` before starting Vite or building the frontend. Do not store secrets in Vite environment variables.

## 💡 How it Works
1. The user inputs a proposed research pipeline (e.g., *“Hybrid AI model using FCM, EfficientNet, and XGBoost for Leukemia detection”*).
2. The React frontend sends the payload to the FastAPI backend.
3. The LangGraph Agent extracts key methodologies and triggers the SerpApi tool to search Google Scholar.
4. The Agent cross-references the findings with the user's proposal and returns a Markdown-formatted Novelty Report to the frontend UI.

## Changelog

### 2026-12-10
- Google Scholar search rejects blank queries, distinguishes provider failures from no matching papers, and avoids exposing provider exception details.
- Failed analyses return HTTP 502 with a generic message; the frontend handles failed and malformed responses and displays all returned text blocks.
- Made the frontend backend URL configurable using `VITE_API_BASE_URL`; corrected clone and frontend setup commands.

### 2026-12-12
- Restrict browser CORS access to local Vite origins by default; set comma-separated `CORS_ORIGINS` in the backend environment for other deployments. Added `GET /health` for liveness without an LLM or search request. CORS is not authentication; keep the service private unless access controls are added.
- Strengthened report instructions to distinguish limited search evidence from verified novelty, avoid fabricated citations and treat retrieved text as untrusted. Added offline mocked search regression tests; run `python -m unittest test_scholar_tool -v` after installing dependencies.

### 2026-12-16
- Normalize provider report content into a typed Markdown string, omit non-text provider blocks, and return HTTP 502 for empty reports. Added mocked API tests (`python -m unittest test_api -v`; requires `httpx`).
- Validate Scholar result lists, skip malformed records without losing valid papers, cap field lengths and return at most five readable papers. Distinguish unreadable provider data from genuinely empty search results; added regression coverage.

### 2026-12-18
- Deduplicate repeated Scholar titles before applying the result limit; add mocked regression coverage.
- Omit malformed or non-HTTP(S) Scholar citation links; add mocked link validation coverage.

### 2026-12-19
- Protect unpublished research text: use generic validation errors without submitted abstracts, and mark analysis responses non-cacheable. Added API privacy tests. These headers do not replace access controls or provider data-handling policies.

### 2026-12-20
- Limit each LangGraph analysis to 24 graph steps to bound repeated tool/model loops; exhausted runs fail through existing error handling. Missing dependencies now surface as ordinary import errors instead of terminating the importing process.
- Reject Scholar queries longer than 500 characters before sending them to the provider, and omit citation links containing embedded credentials. Added mocked regressions.

### 2026-12-22
- Enforce the 20,000-character raw proposal limit before trimming in both API and agent entry points; reject oversized padded text before contacting providers.
- Require a final assistant message with no pending tool calls before returning a report, preventing raw search outputs or unfinished exchanges from being presented as completed analyses.
- Omit overlong or whitespace/control-bearing citation links rather than truncating them into different destinations; keep valid citations intact.

### 2026-12-24
- Allow backend `OPENAI_MODEL` and `GOOGLE_MODEL` overrides, retain defaults, and disregard whitespace-only keys when selecting a provider.
- Use the same text-only provider report formatter in the API and CLI, and avoid printing raw provider exception details in CLI errors.
- Treat an absent Scholar result list as a provider failure instead of evidence of no papers; deduplicate compatibility-Unicode title variants before applying the five-paper limit.

### 2026-12-27
- Bound provider report normalization to 100 content blocks and 100,000 characters; reject oversized outputs rather than forwarding unbounded model content. Added regression tests for both limits. Existing empty-report handling is unchanged.

### 2026-12-28
- Enforce the normalized report character limit incrementally while collecting provider text blocks, before joining them into a combined report. This prevents oversized aggregate block content from creating an avoidable large intermediate string; added regression coverage for aggregate size and separator accounting.

- Check raw provider text-block length before trimming, preventing oversized whitespace-padded blocks from causing unnecessary intermediate copies. Added a regression test for a single oversized block.
