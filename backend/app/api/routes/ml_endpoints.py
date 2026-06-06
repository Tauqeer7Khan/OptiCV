from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.ml_schemas import (
    SkillExtractRequest, SkillExtractResponse,
    JDParseRequest, JobDescriptionParseResult,
    MatchRequest, ATSMatchResponse
)
from app.ml.skills.extraction import skill_extractor
from app.ml.jd.jd_parser import jd_parser
from app.ml.matching.ats_scorer import ats_scorer

router = APIRouter()

@router.post("/extract-skills", response_model=SkillExtractResponse)
async def extract_skills(request: SkillExtractRequest):
    try:
        skills, confs = skill_extractor.extract(request.text)
        return SkillExtractResponse(skills=skills, confidence_scores=confs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/parse-jd", response_model=JobDescriptionParseResult)
async def parse_jd(request: JDParseRequest):
    try:
        return jd_parser.parse(request.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ats-score", response_model=ATSMatchResponse)
async def compute_ats_score(request: MatchRequest):
    try:
        return ats_scorer.score(request.resume_data, request.jd_data, request.weights)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
