import spacy
from typing import List, Dict, Tuple
from app.ml.embeddings.embedding_service import embedding_service
from sklearn.metrics.pairwise import cosine_similarity
from app.core.logging import logger

# Hardcoded taxonomy for Phase 2 demonstration. In production, load from DB.
HARDCODED_TAXONOMY = [
    "Python", "Java", "C++", "Docker", "Kubernetes", "AWS", "Machine Learning",
    "Deep Learning", "React", "Node.js", "SQL", "PostgreSQL", "NoSQL",
    "NLP", "Computer Vision", "FastAPI", "Django", "Flask", "TypeScript"
]

class SkillExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
            logger.warning("Spacy model not loaded for skill extraction.")
            
        # Precompute taxonomy embeddings
        self.taxonomy = HARDCODED_TAXONOMY
        self.taxonomy_embeddings = embedding_service.get_batch_embeddings(self.taxonomy)

    def extract(self, text: str) -> Tuple[List[str], Dict[str, float]]:
        """
        Hybrid Extraction: 
        1. Dictionary/NER matching.
        2. Semantic similarity against a known taxonomy.
        """
        extracted_skills = set()
        confidences = {}

        # Approach 1: Simple Dictionary Matching (Exact/Case-Insensitive)
        text_lower = text.lower()
        for skill in self.taxonomy:
            if skill.lower() in text_lower:
                extracted_skills.add(skill)
                confidences[skill] = 1.0 # 100% confidence for exact match

        # Approach 2: Semantic Similarity for unseen/variational terms
        # Tokenize text into chunks (e.g., noun chunks)
        if self.nlp:
            doc = self.nlp(text)
            chunks = [chunk.text for chunk in doc.noun_chunks if len(chunk.text) > 2]
            
            if chunks:
                chunk_embs = embedding_service.get_batch_embeddings(chunks)
                # Compute similarity between chunks and taxonomy
                sim_matrix = cosine_similarity(chunk_embs, self.taxonomy_embeddings)
                
                # Check for high similarity matches
                threshold = 0.85
                for i, chunk_sims in enumerate(sim_matrix):
                    best_match_idx = chunk_sims.argmax()
                    best_score = chunk_sims[best_match_idx]
                    if best_score >= threshold:
                        skill = self.taxonomy[best_match_idx]
                        if skill not in extracted_skills:
                            extracted_skills.add(skill)
                            confidences[skill] = float(best_score)

        return list(extracted_skills), confidences

skill_extractor = SkillExtractor()
