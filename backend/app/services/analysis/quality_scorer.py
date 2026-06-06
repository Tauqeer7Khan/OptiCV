import re
from typing import Dict, Any
from app.models.feedback_schemas import QualityScores

class QualityScoringEngine:
    def score(self, resume_data: Dict[str, Any]) -> QualityScores:
        """
        Calculates quality scores based on heuristics and extracted NLP features.
        In Phase 3, this is a deterministic rule engine operating on LLM/NLP outputs.
        """
        # Base scores
        content_score = 50
        ats_score = 50
        readability_score = 100
        experience_score = 50

        # Heuristics for Experience
        exp_list = resume_data.get("experience", [])
        if exp_list:
            experience_score += 20
            # Check for action verbs and metrics in raw text
            exp_text = " ".join([e.get("raw_text", "") for e in exp_list])
            if re.search(r'\d+%|\$\d+|\d+x', exp_text):
                experience_score += 20 # Bonus for metrics
            
            weak_verbs = ["responsible for", "worked on", "helped with"]
            if any(wv in exp_text.lower() for wv in weak_verbs):
                experience_score -= 10
                content_score -= 10
        
        # Heuristics for ATS
        if resume_data.get("skills"):
            ats_score += 20
        if resume_data.get("contact_info", {}).get("email"):
            ats_score += 10
        if resume_data.get("education"):
            ats_score += 10

        # Readability (very naive proxy: text block size)
        summary = resume_data.get("summary", "")
        if len(summary) > 500:
            readability_score -= 20 # Too long

        # Clamp scores
        def clamp(n): return max(0, min(100, n))
        
        content_score = clamp(content_score + 30) # Baseline adjustment
        ats_score = clamp(ats_score)
        readability_score = clamp(readability_score)
        experience_score = clamp(experience_score)
        
        overall = int((content_score + ats_score + readability_score + experience_score) / 4)

        return QualityScores(
            overall_score=overall,
            content_score=content_score,
            ats_score=ats_score,
            readability_score=readability_score,
            experience_score=experience_score
        )

quality_scoring_engine = QualityScoringEngine()
