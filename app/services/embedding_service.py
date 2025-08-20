"""Simple embedding service (single model load, no extra logic)."""
from sentence_transformers import SentenceTransformer

class EmbeddingService:
    _model = None
   
    _model_name = 'sentence-transformers/LaBSE'

    def __init__(self, model_name: str = None):
        """Initializes the embedding service, loading the model if not already loaded."""
        if model_name:
            EmbeddingService._model_name = model_name
        if EmbeddingService._model is None:
            print(f"Loading SentenceTransformer model: {EmbeddingService._model_name}")
            EmbeddingService._model = SentenceTransformer(EmbeddingService._model_name)

            print(f"Model loaded. Embedding dimension: {EmbeddingService._model.get_sentence_embedding_dimension()}")

    def embed_text(self, text: str):
        """Encodes a string of text into a vector."""
        return EmbeddingService._model.encode(text).tolist()

    def embed(self, text: str):
        """Alias for embed_text for backwards compatibility."""
        return self.embed_text(text)
