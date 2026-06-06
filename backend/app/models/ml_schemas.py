from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class JobDescriptionParseResult(BaseModel):
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    experience_years: float = 0.0
    education: List[str] = []
    keywords: List[str] = []

class ScoreBreakdown(BaseModel):
    skills_match: float
    experience_match: float
    projects_match: float
    education_match: float
    missing_critical_skills: List[str] = []

class ATSMatchResponse(BaseModel):
    overall_score: float
    confidence: float
    breakdown: ScoreBreakdown
    gaps: List[str] = []

class SkillExtractRequest(BaseModel):
    text: str

class SkillExtractResponse(BaseModel):
    skills: List[str]
    confidence_scores: Dict[str, float]

class JDParseRequest(BaseModel):
    text: str

class MatchRequest(BaseModel):
    resume_data: Dict[str, Any]
    jd_data: JobDescriptionParseResult
    weights: Optional[Dict[str, float]] = None
