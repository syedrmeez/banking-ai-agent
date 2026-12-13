from rag.document_loader import DocumentLoader
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore
from config import config
import hashlib
import os

class RAGRetriever:
    def __init__(self):
        self.loader = DocumentLoader(config.DOCUMENTS_DIR)
        self.embedder = EmbeddingModel()
        self.vector_store = VectorStore()
    
    def chunk_text(self, text, chunk_size=None, overlap=None):
        """Split text into overlapping chunks"""
        chunk_size = chunk_size or config.CHUNK_SIZE
        overlap = overlap or config.CHUNK_OVERLAP
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start += (chunk_size - overlap)
        
        return chunks
    
    def ingest_documents(self):
        """Ingest all PDFs from documents directory"""
        docs = self.loader.load_all_pdfs()
        if not docs:
            return 0, "No documents found or no extractable text."
        
        all_chunks = []
        all_embeddings = []
        all_ids = []
        
        for doc in docs:
            chunks = self.chunk_text(doc['text'])
            for i, chunk in enumerate(chunks):
                # Create unique id
                chunk_id = hashlib.md5(f"{doc['filename']}_{doc['page']}_{i}_{chunk[:50]}".encode()).hexdigest()
                all_chunks.append({
                    'filename': doc['filename'],
                    'page': doc['page'],
                    'text': chunk
                })
                all_ids.append(chunk_id)
        
        if all_chunks:
            embeddings = self.embedder.embed_texts([c['text'] for c in all_chunks])
            self.vector_store.add_documents(all_chunks, embeddings, all_ids)
            return len(all_chunks), f"Successfully ingested {len(all_chunks)} chunks from {len(set(d['filename'] for d in docs))} documents."
        
        return 0, "No chunks created."
    
    def retrieve(self, query, top_k=None):
        """Retrieve relevant documents for a query"""
        top_k = top_k or config.TOP_K
        query_embedding = self.embedder.embed_text(query)
        results = self.vector_store.search(query_embedding, n_results=top_k)
        
        retrieved = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                retrieved.append({
                    'text': doc,
                    'filename': results['metadatas'][0][i].get('filename', 'Unknown'),
                    'page': results['metadatas'][0][i].get('page', 'Unknown'),
                    'distance': results['distances'][0][i] if results['distances'] else None
                })
        return retrieved
    
    def get_stats(self):
        """Get vector store statistics"""
        return {
            'count': self.vector_store.get_count(),
            'documents_dir': config.DOCUMENTS_DIR
        }
