# Banking AI Agent - Demo Project (Next.js + FastAPI)

## Overview

Complete Banking AI Agent with **Next.js (TypeScript, App Router, Tailwind)** frontend and **FastAPI** backend serving the Python LangGraph agent. Uses **Neon PostgreSQL**, **Gemini**, **LangGraph with Human-in-the-Loop**, **RAG (ChromaDB + Sentence Transformers)**. All data is fictional.

**⚠️ WARNING: This is NOT a real banking service.**

## Project Structure

```
banking_ai_agent/
├── backend/          # Python AI agent, FastAPI, DB, RAG
│   ├── agent/        # LangGraph nodes/graph/state
│   ├── api.py        # FastAPI service
│   ├── config.py
│   ├── database/     # Neon/Postgres schema/seed
│   ├── documents/    # Policy PDFs
│   ├── rag/          # Embeddings, vector store, retrieval
│   ├── scripts/      # Utilities
│   ├── services/     # Gemini & banking services
│   └── tests/
├── frontend/         # Next.js app
│   └── app/          # App Router pages (dashboard, assistant, documents, disputes, audit)
└── README.md
```

## Tech Stack

- **Frontend:** Next.js 14, TypeScript, Tailwind CSS, Lucide React
- **Backend API:** FastAPI, Uvicorn
- **AI:** Google Gemini (google-genai), LangGraph, LangGraph Postgres Checkpointer
- **RAG:** ChromaDB, Sentence Transformers (all-MiniLM-L6-v2), PyMuPDF
- **Database:** Neon PostgreSQL (psycopg)
- **Storage:** ChromaDB local

## Setup Instructions (Windows PowerShell)

### 1. Navigate to project
```powershell
cd C:\Users\Hp\OneDrive\Desktop\banking_ai_agent
```

### 2. Backend setup
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
pip install -r backend\requirements.txt
```

### 3. Configure environment
Copy and edit:
```powershell
Copy-Item backend\.env.example backend\.env
notepad backend\.env
```

Set:
```
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-3.5-flash-lite
DATABASE_URL=postgresql://...neon.tech/neondb?sslmode=require
NEON_DATABASE_URL=postgresql://...neon.tech/neondb?sslmode=require
```

### 4. Generate sample policies & seed DB
```powershell
$env:PYTHONPATH="backend"
python backend\scripts\create_sample_policies.py
python backend\database\seed.py
```

### 5. Run FastAPI backend
```powershell
$env:PYTHONPATH="backend"
uvicorn backend.api:app --reload --port 8000
```
API: http://localhost:8000 (docs at /docs)

### 6. Run Next.js frontend
```powershell
cd frontend
npm install
npm run dev
```
App: http://localhost:3000


## Usage Guide

### Dashboard
View selected customer's accounts and summary.

### Banking Chat Assistant
- Ask policy questions: "What documents are needed to open a bank account?"
- Ask about account: "Show my account summary"
- View transactions: "Show my transaction history"
- Dispute: "I want to dispute transaction TX1002 because I did not make this purchase"

### Account Overview
View detailed account information.

### Transaction History
Browse transactions with filtering.

### Transaction Disputes
- When you request a dispute, the workflow pauses for human review
- Go to this tab to Approve, Edit, or Reject
- Only approved disputes create database records
- All actions are logged

### Banking Documents
- Upload PDF policy documents
- Click "Index Documents" to add to vector store
- Click "Regenerate Sample Policies" to recreate samples

### Workflow / Audit History
View all agent actions and audit logs.

## Running Tests

```powershell
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_database.py -v
pytest tests/test_rag.py -v
pytest tests/test_dispute_workflow.py -v
```

Tests mock Gemini API calls to run without API keys.

## Key Implementation Details

### Human-in-the-Loop
Uses `langgraph.types.interrupt()` to pause execution. Resume with `Command(resume=...)` using the same `thread_id`. Database writes occur only in nodes after approval.

### Checkpointing
Persistent SQLite checkpointer at `data/checkpoints.sqlite`. Thread ID is maintained in session state and passed to graph config.

### Idempotency
Disputes use unique `request_id`. `create_dispute_request` checks for existing disputes with same `request_id` and returns existing record without creating duplicates.

### Security
- Parameterized SQL queries
- Customer ownership validation on all account/transaction operations
- API keys in environment variables only
- No real financial operations
- All data clearly labeled as fictional

### RAG Grounding
Answers are generated using only retrieved documents. If insufficient information, the system states this clearly.

## Troubleshooting

**Import errors:** Make sure virtual environment is activated and dependencies installed.

**Gemini API errors:** Check API key in `.env` and ensure model name is correct.

**PDF extraction fails:** Scanned PDFs require OCR - PyMuPDF extracts text only from text-based PDFs.

**Checkpoint issues:** Ensure `data/` directory exists and is writable.

**ChromaDB issues:** Delete `data/chroma/` to reset vector store.

## Project Structure

See files in the project root for complete implementation.

## Disclaimer

This project is for educational purposes only. It simulates banking operations with fictional data. Do not use for real banking, financial transactions, or with real customer data.
