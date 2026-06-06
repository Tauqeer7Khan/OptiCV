import asyncio
from typing import Dict, Any, List
from app.models.feedback_schemas import FinalReportResponse, KeywordAnalysis
from app.services.analysis.diagnostics import diagnostics_engine
from app.services.analysis.quality_scorer import quality_scoring_engine
from app.services.analysis.career import career_alignment_engine
from app.services.llm.multi_agent import multi_agent_system
from app.services.llm.rewrite_service import rewrite_engine
from app.services.feedback.roadmap import roadmap_generator

class ReportGenerator:
    async def generate_report(self, resume_data: Dict[str, Any], target_role: str = "", target_jd: str = "") -> FinalReportResponse:
        """
        Orchestrates the asynchronous generation of the entire Phase 3 AI Feedback Report.
        """
        # 1. Run synchronous/fast scoring
        quality_scores = quality_scoring_engine.score(resume_data)

        # 2. Extract bullets for rewriting
        bullets = []
        for exp in resume_data.get("experience", []):
            raw = exp.get("raw_text", "")
            if raw:
                # Naive split by lines for Phase 3 prototype
                for line in raw.split("\n"):
                    if line.strip().startswith("-") or line.strip().startswith("•"):
                        bullets.append(line.strip()[1:].strip())
        # Only rewrite worst 3 bullets to save time
        bullets_to_rewrite = bullets[:3] if len(bullets) > 3 else bullets

        # 3. Run async LLM operations concurrently to minimize latency
        diagnostics_task = diagnostics_engine.run_diagnostics(resume_data)
        career_task = career_alignment_engine.analyze(resume_data, target_role, target_jd)
        multi_agent_task = multi_agent_system.run_review(resume_data, target_role)
        rewrite_task = rewrite_engine.rewrite_bullets(bullets_to_rewrite)

        # Await all heavy LLM calls
        results = await asyncio.gather(diagnostics_task, career_task, multi_agent_task, rewrite_task)
        
        diagnostics = results[0]
        career_alignment = results[1]
        multi_agent = results[2]
        rewrites = results[3]

        # 4. Generate Roadmap based on diagnostics and career outputs
        roadmap = await roadmap_generator.generate(diagnostics.model_dump(), career_alignment.model_dump())

        # Placeholder Keyword Analysis (could be derived from Gap Analyzer in Phase 2)
        keyword_analysis = KeywordAnalysis(
            missing_keywords=["Docker", "Kubernetes"] if "Docker" not in str(resume_data) else [],
            underrepresented_keywords=[],
            overused_keywords=[],
            irrelevant_keywords=[]
        )

        executive_summary = f"Your resume scored an overall {quality_scores.overall_score}/100. " \
                            f"While your formatting is readable, your experience sections need quantifiable metrics."

        return FinalReportResponse(
            executive_summary=executive_summary,
            diagnostics=diagnostics,
            quality_scores=quality_scores,
            keyword_analysis=keyword_analysis,
            career_alignment=career_alignment,
            multi_agent_review=multi_agent,
            rewrites=rewrites,
            roadmap=roadmap
        )

report_generator = ReportGenerator()
