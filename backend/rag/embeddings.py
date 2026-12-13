from sentence_transformers import SentenceTransformer
from config import config

class EmbeddingModel:
    def __init__(self, model_name=None):
        self.model_name = model_name or config.EMBEDDING_MODEL
        self.model = SentenceTransformer(self.model_name)
    
    def embed_text(self, text):
        """Generate embedding for a single text"""
        return self.model.encode(text).tolist()
    
    def embed_texts(self, texts):
        """Generate embeddings for multiple texts"""
        embeddings = self.model.encode(texts)
        return [emb.tolist() for emb in embeddings]
    
    def get_embedding_dimension(self):
        """Get the dimension of embeddings"""
        return self.model.get_sentence_embedding_dimension()
