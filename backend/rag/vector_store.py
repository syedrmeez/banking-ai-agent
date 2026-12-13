import chromadb
from chromadb.config import Settings
import os
from config import config

class VectorStore:
    def __init__(self):
        os.makedirs(config.CHROMA_DIR, exist_ok=True)
        self.client = chromadb.PersistentClient(path=config.CHROMA_DIR)
        self.collection = self.client.get_or_create_collection(
            name="banking_policies",
            metadata={"description": "Banking policy documents (DEMO - FICTIONAL)"}
        )
    
    def add_documents(self, documents, embeddings, ids):
        """Add documents to vector store"""
        metadatas = []
        texts = []
        for i, doc in enumerate(documents):
            metadatas.append({
                'filename': doc['filename'],
                'page': doc['page']
            })
            texts.append(doc['text'])
        
        # Avoid duplicates by checking existing ids
        try:
            existing = self.collection.get(ids=ids, include=[])
            if existing['ids']:
                # Filter out existing ids
                new_docs, new_embeddings, new_metadatas, new_texts, new_ids = [], [], [], [], []
                existing_set = set(existing['ids'])
                for i, doc_id in enumerate(ids):
                    if doc_id not in existing_set:
                        new_ids.append(doc_id)
                        new_embeddings.append(embeddings[i])
                        new_metadatas.append(metadatas[i])
                        new_texts.append(texts[i])
                if new_ids:
                    self.collection.add(
                        documents=new_texts,
                        embeddings=new_embeddings,
                        metadatas=new_metadatas,
                        ids=new_ids
                    )
            else:
                self.collection.add(
                    documents=texts,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids
                )
        except Exception:
            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
    
    def search(self, query_embedding, n_results=4):
        """Search for similar documents"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=['documents', 'metadatas', 'distances']
        )
        return results
    
    def get_count(self):
        """Get number of documents in collection"""
        return self.collection.count()
    
    def clear_collection(self):
        """Clear all documents from collection"""
        self.client.delete_collection("banking_policies")
        self.collection = self.client.get_or_create_collection(
            name="banking_policies",
            metadata={"description": "Banking policy documents (DEMO - FICTIONAL)"}
        )
