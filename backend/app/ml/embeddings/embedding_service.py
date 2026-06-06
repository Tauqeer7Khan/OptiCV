import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.ml_config import ml_settings
from app.core.redis_client import redis_cache
from app.core.logging import logger
from typing import List, Union

class EmbeddingService:
    def __init__(self):
        logger.info(f"Loading embedding model: {ml_settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(ml_settings.EMBEDDING_MODEL)

    def _get_cache_key(self, text: str) -> str:
        # Create a simple hash key for caching
        import hashlib
        return "emb_" + hashlib.md5(text.encode('utf-8')).hexdigest()

    def get_embedding(self, text: str, use_cache: bool = True) -> np.ndarray:
        if use_cache:
            cache_key = self._get_cache_key(text)
            cached_emb = redis_cache.get(cache_key)
            if cached_emb:
                return np.array(cached_emb)

        emb = self.model.encode(text, normalize_embeddings=True)
        
        if use_cache:
            redis_cache.set(self._get_cache_key(text), emb.tolist(), ttl=86400 * 7) # Cache for 7 days
            
        return emb

    def get_batch_embeddings(self, texts: List[str]) -> np.ndarray:
        # We can implement partial cache hits here, but for simplicity:
        return self.model.encode(texts, normalize_embeddings=True)

embedding_service = EmbeddingService()
