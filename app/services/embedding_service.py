"""Simple embedding service (single model load, no extra logic)."""
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    _model = None
    _model_name = 'sentence-transformers/LaBSE'

    def __init__(self, model_name: str = None):
        if model_name:
            EmbeddingService._model_name = model_name
        if EmbeddingService._model is None:
            EmbeddingService._model = SentenceTransformer(EmbeddingService._model_name)

    def embed_text(self, text: str):
        return EmbeddingService._model.encode(text).tolist()

    # Backwards compatibility
    def embed(self, text: str):
        return self.embed_text(text)
