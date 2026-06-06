import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from app.ml.embeddings.embedding_service import embedding_service
from typing import List

class SemanticMatcher:
    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Computes cosine similarity between two texts.
        """
        if not text1 or not text2:
            return 0.0
            
        emb1 = embedding_service.get_embedding(text1)
        emb2 = embedding_service.get_embedding(text2)
        
        sim = cosine_similarity(emb1.reshape(1, -1), emb2.reshape(1, -1))[0][0]
        return float(sim)

    def compute_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """
        Computes aggregate similarity between two lists of items (e.g., skills).
        """
        if not list1 or not list2:
            return 0.0
            
        embs1 = embedding_service.get_batch_embeddings(list1)
        embs2 = embedding_service.get_batch_embeddings(list2)
        
        sim_matrix = cosine_similarity(embs1, embs2)
        
        # Average of maximum similarities for each item in list1 against list2
        max_sims = sim_matrix.max(axis=1)
        return float(np.mean(max_sims))

semantic_matcher = SemanticMatcher()
