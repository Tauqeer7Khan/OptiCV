from app.models.ml_schemas import JobDescriptionParseResult, ATSMatchResponse, ScoreBreakdown
from app.ml.matching.semantic_matcher import semantic_matcher
from typing import Dict, Any

class ATSScorer:
    def __init__(self):
        self.default_weights = {
            "skills": 0.40,
            "experience": 0.30,
            "projects": 0.15,
            "education": 0.10,
            "certifications": 0.05
        }

    def score(self, resume_data: Dict[str, Any], jd_data: JobDescriptionParseResult, custom_weights: Dict[str, float] = None) -> ATSMatchResponse:
        weights = custom_weights or self.default_weights
        
        # 1. Skills Match
        resume_skills = resume_data.get("skills", [])
        jd_skills = jd_data.required_skills + jd_data.preferred_skills
        skills_score = semantic_matcher.compute_list_similarity(resume_skills, jd_skills) * 100 if jd_skills else 100.0
        
        # Missing Critical Skills
        missing_skills = []
        if jd_data.required_skills:
            # Simple check: if a required skill has no semantic match > 0.7, consider it missing
            import numpy as np
            if resume_skills:
                embs_req = semantic_matcher.embedding_service.get_batch_embeddings(jd_data.required_skills)
                embs_res = semantic_matcher.embedding_service.get_batch_embeddings(resume_skills)
                from sklearn.metrics.pairwise import cosine_similarity
                sim_matrix = cosine_similarity(embs_req, embs_res)
                max_sims = sim_matrix.max(axis=1)
                for i, sim in enumerate(max_sims):
                    if sim < 0.70:
                        missing_skills.append(jd_data.required_skills[i])
            else:
                missing_skills = jd_data.required_skills

        # 2. Experience Match
        # Combine all experience texts
        exp_text = " ".join([exp.get("raw_text", "") for exp in resume_data.get("experience", [])])
        # Instead of raw text, compare against JD keywords/required skills conceptually
        jd_text = " ".join(jd_data.required_skills + jd_data.keywords)
        experience_score = semantic_matcher.compute_similarity(exp_text, jd_text) * 100 if jd_text and exp_text else 50.0

        # 3. Projects Match
        proj_text = " ".join([proj.get("raw_text", "") for proj in resume_data.get("projects", [])])
        projects_score = semantic_matcher.compute_similarity(proj_text, jd_text) * 100 if jd_text and proj_text else 50.0

        # 4. Education Match (placeholder heuristic)
        education_score = 100.0 if resume_data.get("education") else 0.0

        # Calculate weighted overall score
        overall_score = (
            (skills_score * weights.get("skills", 0.40)) +
            (experience_score * weights.get("experience", 0.30)) +
            (projects_score * weights.get("projects", 0.15)) +
            (education_score * weights.get("education", 0.10))
        )

        breakdown = ScoreBreakdown(
            skills_match=round(skills_score, 2),
            experience_match=round(experience_score, 2),
            projects_match=round(projects_score, 2),
            education_match=round(education_score, 2),
            missing_critical_skills=missing_skills
        )

        return ATSMatchResponse(
            overall_score=round(overall_score, 2),
            confidence=0.92, # Estimated confidence
            breakdown=breakdown,
            gaps=["Missing Docker experience" if "Docker" in missing_skills else ""] # Example gap
        )

ats_scorer = ATSScorer()
