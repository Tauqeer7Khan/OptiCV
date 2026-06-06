from app.models.ml_schemas import JobDescriptionParseResult
from typing import Dict, Any, List

class GapAnalyzer:
    def analyze(self, resume_data: Dict[str, Any], jd_data: JobDescriptionParseResult) -> Dict[str, Any]:
        """
        Detects skill gaps, missing keywords, education mismatches, etc.
        """
        resume_skills = set(resume_data.get("skills", []))
        req_skills = set(jd_data.required_skills)
        pref_skills = set(jd_data.preferred_skills)

        # Exact string difference (for semantic gap, see ats_scorer)
        missing_required = list(req_skills - resume_skills)
        missing_preferred = list(pref_skills - resume_skills)

        # Experience Gap Check (Basic heuristic)
        # Parse resume experience years if possible (Phase 2 placeholder)
        resume_exp_years = 0.0 # Would be extracted via NER DATE mapping in production
        exp_gap = max(0.0, jd_data.experience_years - resume_exp_years)

        # Keyword Gap Check
        resume_text = str(resume_data).lower()
        missing_keywords = [kw for kw in jd_data.keywords if kw.lower() not in resume_text]

        return {
            "missing_required_skills": missing_required,
            "missing_preferred_skills": missing_preferred,
            "experience_gap_years": exp_gap,
            "missing_domain_keywords": missing_keywords,
            "career_alignment_warning": exp_gap > 2.0 or len(missing_required) > 3
        }

gap_analyzer = GapAnalyzer()
