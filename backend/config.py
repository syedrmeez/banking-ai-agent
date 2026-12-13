import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
class Config:
    # Gemini
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    
    # Database (Neon/Postgres)
    DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("NEON_DATABASE_URL") or ""
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    DB_PATH = os.path.join(DATA_DIR, "banking.db")  # kept for backward compat if needed
    CHECKPOINT_DB_PATH = os.path.join(DATA_DIR, "checkpoints.sqlite")  # legacy
    CHROMA_DIR = os.path.join(DATA_DIR, "chroma")
    DOCUMENTS_DIR = os.path.join(BASE_DIR, "documents")
    
    # Embeddings
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    
    # RAG
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K = 4
    
    # App
    APP_NAME = "Banking AI Agent (DEMO - FICTIONAL DATA)"

config = Config()

# Ensure directories exist
os.makedirs(config.DATA_DIR, exist_ok=True)
os.makedirs(config.CHROMA_DIR, exist_ok=True)
os.makedirs(config.DOCUMENTS_DIR, exist_ok=True)
