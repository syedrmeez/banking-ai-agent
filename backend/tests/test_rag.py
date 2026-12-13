import unittest
from unittest.mock import patch, MagicMock
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.document_loader import DocumentLoader
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore
from rag.retrieval import RAGRetriever

class TestRAG(unittest.TestCase):
    def test_chunk_text(self):
        """Test text chunking with overlap"""
        retriever = RAGRetriever()
        text = "a" * 2500
        chunks = retriever.chunk_text(text, chunk_size=1000, overlap=200)
        self.assertGreater(len(chunks), 1)
        # Check overlap
        self.assertTrue(len(chunks[0]) <= 1000)
    
    def test_embedding_model(self):
        """Test embedding generation"""
        embedder = EmbeddingModel()
        embedding = embedder.embed_text("test text")
        self.assertIsInstance(embedding, list)
        self.assertGreater(len(embedding), 0)
    
    def test_vector_store_operations(self):
        """Test ChromaDB indexing and retrieval"""
        vs = VectorStore()
        # Clear and test
        vs.clear_collection()
        docs = [{'filename': 'test.pdf', 'page': 1, 'text': 'This is a test document about banking policies.'}]
        embeddings = [[0.1] * 384]
        ids = ['test1']
        vs.add_documents(docs, embeddings, ids)
        self.assertEqual(vs.get_count(), 1)
        
        # Search
        results = vs.search([0.1] * 384, n_results=1)
        self.assertIsNotNone(results)
        self.assertGreater(len(results['documents'][0]), 0)

if __name__ == '__main__':
    unittest.main()
