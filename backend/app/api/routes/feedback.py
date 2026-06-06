from fastapi import APIRouter, HTTPException
from app.models.feedback_schemas import (
    ResumeAnalyzeRequest, FinalReportResponse,
    DiagnosticsResult, QualityScores
)
from app.services.feedback.report_generator import report_generator
from app.services.analysis.diagnostics import diagnostics_engine
from app.services.analysis.quality_scorer import quality_scoring_engine

router = APIRouter()

@router.post("/generate-feedback", response_model=FinalReportResponse)
async def generate_full_feedback(request: ResumeAnalyzeRequest):
    """
    Generates the complete Phase 3 AI Feedback report using multi-agent async orchestration.
    """
    try:
        report = await report_generator.generate_report(
            resume_data=request.resume_data,
            target_role=request.target_role or "General",
            target_jd=request.target_jd or ""
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-resume", response_model=DiagnosticsResult)
async def analyze_resume(request: ResumeAnalyzeRequest):
    """
    Standalone diagnostic endpoint for fast resume structural checks.
    """
    try:
        return await diagnostics_engine.run_diagnostics(request.resume_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/quality-score", response_model=QualityScores)
async def get_quality_score(request: ResumeAnalyzeRequest):
    """
    Synchronous scoring engine based on phase 1 JSON data.
    """
    try:
        return quality_scoring_engine.score(request.resume_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
