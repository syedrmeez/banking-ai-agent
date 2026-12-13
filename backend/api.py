from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Any
import os
import sys
import uuid
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db import init_db, execute_query
from database.seed import seed_database
from services.banking_service import BankingService
from rag.retrieval import RAGRetriever
from config import config

app = FastAPI(title="Banking AI Agent API", description="FastAPI backend for Banking AI Agent (DEMO - FICTIONAL DATA)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

banking_service = BankingService()
rag_retriever = RAGRetriever()

class ChatRequest(BaseModel):
    question: str
    customer_id: str
    thread_id: Optional[str] = None

class DisputeActionRequest(BaseModel):
    thread_id: str
    action: str  # approve, reject
    edited_reason: Optional[str] = None

@app.get("/")
def root():
    return {
        "name": "Banking AI Agent API",
        "status": "ok",
        "demo": True,
        "docs": "/docs",
        "health": "/health",
    }

@app.get("/health")
def health():
    return {"status": "ok", "demo": True}

@app.get("/customers")
def get_customers():
    try:
        customers = banking_service.get_all_customers()
        return {"customers": customers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/customers/{customer_id}/summary")
def get_summary(customer_id: str):
    try:
        customer = banking_service.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        summary = banking_service.get_account_summary(customer_id)
        return {"customer": customer, "summary": summary}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/customers/{customer_id}/transactions")
def get_transactions(customer_id: str, limit: int = 10):
    try:
        customer = banking_service.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        txns = banking_service.get_transaction_history(customer_id, limit)
        return {"transactions": txns}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/customers/{customer_id}/disputes")
def get_disputes(customer_id: str):
    try:
        customer = banking_service.get_customer(customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        disputes = banking_service.get_disputes(customer_id)
        return {"disputes": disputes}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audit-logs")
def get_audit_logs(limit: int = 50):
    try:
        logs = banking_service.get_audit_logs(limit)
        return {"logs": logs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        os.makedirs(config.DOCUMENTS_DIR, exist_ok=True)
        file_path = os.path.join(config.DOCUMENTS_DIR, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        return {"message": f"Uploaded {file.filename}", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents/index")
def index_documents():
    try:
        count, msg = rag_retriever.ingest_documents()
        return {"count": count, "message": msg}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
def list_documents():
    try:
        docs = []
        if os.path.exists(config.DOCUMENTS_DIR):
            for f in os.listdir(config.DOCUMENTS_DIR):
                if f.lower().endswith('.pdf'):
                    docs.append(f)
        return {"documents": docs, "count": rag_retriever.get_stats()['count']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
def chat(req: ChatRequest):
    try:
        thread_id = req.thread_id or str(uuid.uuid4())
        try:
            from agent.graph import app_graph
            from langgraph.types import Command
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Graph not available: {e}")
        
        initial_state = {
            "question": req.question,
            "customer_id": req.customer_id,
            "thread_id": thread_id,
            "messages": [],
            "intent": None,
            "retrieved_docs": [],
            "sources": [],
            "transaction_id": None,
            "dispute_reason": None,
            "proposed_dispute": None,
            "approval_decision": None,
            "edited_dispute": None,
            "request_id": None,
            "final_response": None,
            "error_message": None,
            "workflow_status": None,
        }
        result = app_graph.invoke(initial_state, config={"configurable": {"thread_id": thread_id}})
        
        if '__interrupt__' in result:
            interrupt_data = result['__interrupt__'][0].value
            return {
                "status": "pending_approval",
                "thread_id": thread_id,
                "interrupt": interrupt_data,
                "message": interrupt_data.get('message')
            }
        else:
            return {
                "status": "completed",
                "thread_id": thread_id,
                "response": result.get('final_response'),
                "sources": result.get('sources', []),
                "workflow_status": result.get('workflow_status')
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/disputes/resolve")
def resolve_dispute(req: DisputeActionRequest):
    try:
        try:
            from agent.graph import app_graph
            from langgraph.types import Command
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Graph not available: {e}")
        
        if req.action == 'approve':
            resume_data = {'decision': 'approve'}
        elif req.action == 'reject':
            resume_data = {'decision': 'reject'}
        elif req.action == 'edit':
            resume_data = {'decision': 'edit', 'edited_dispute': {'reason': req.edited_reason}}
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        result = app_graph.invoke(Command(resume=resume_data), config={"configurable": {"thread_id": req.thread_id}})
        
        if '__interrupt__' in result:
            interrupt_data = result['__interrupt__'][0].value
            return {"status": "pending_approval", "interrupt": interrupt_data}
        else:
            return {
                "status": "completed",
                "response": result.get('final_response'),
                "workflow_status": result.get('workflow_status')
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/admin/seed")
def admin_seed():
    try:
        seed_database()
        return {"message": "Database seeded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/admin/init")
def admin_init():
    try:
        init_db()
        return {"message": "Database initialized"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
