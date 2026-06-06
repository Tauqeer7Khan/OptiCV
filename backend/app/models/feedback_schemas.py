from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class DiagnosticsResult(BaseModel):
    issues: List[str]
    warnings: List[str]
    strengths: List[str]
    priority_fixes: List[str]

class QualityScores(BaseModel):
    overall_score: int
    content_score: int
    ats_score: int
    readability_score: int
    experience_score: int

class RewriteSuggestion(BaseModel):
    original: str
    suggested_rewrite: str
    reasoning: str

class KeywordAnalysis(BaseModel):
    missing_keywords: List[str]
    underrepresented_keywords: List[str]
    overused_keywords: List[str]
    irrelevant_keywords: List[str]

class CareerAlignment(BaseModel):
    career_gaps: List[str]
    role_mismatch: List[str]
    promotion_readiness: str

class RoadmapTimeline(BaseModel):
    today: List[str]
    this_week: List[str]
    this_month: List[str]
    next_3_months: List[str]

class MultiAgentReview(BaseModel):
    ats_reviewer: Dict[str, Any]
    technical_recruiter: Dict[str, Any]
    hiring_manager: Dict[str, Any]
    career_coach: Dict[str, Any]

class FinalReportResponse(BaseModel):
    executive_summary: str
    diagnostics: DiagnosticsResult
    quality_scores: QualityScores
    keyword_analysis: KeywordAnalysis
    career_alignment: CareerAlignment
    multi_agent_review: MultiAgentReview
    rewrites: List[RewriteSuggestion]
    roadmap: RoadmapTimeline

# API Request Models
class ResumeAnalyzeRequest(BaseModel):
    resume_data: Dict[str, Any]
    target_role: Optional[str] = None
    target_jd: Optional[str] = None
