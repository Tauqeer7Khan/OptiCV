import json
from typing import Dict, Any
from app.models.feedback_schemas import DiagnosticsResult
from app.services.llm.provider import llm_provider
from app.services.llm.prompts import prompts
from app.core.logging import logger

class DiagnosticsEngine:
    async def run_diagnostics(self, resume_data: Dict[str, Any]) -> DiagnosticsResult:
        """
        Uses an ATS/Recruiter persona to diagnose structural and content flaws.
        """
        prompt = prompts.DIAGNOSTICS.format(resume_data=json.dumps(resume_data, indent=2))
        
        try:
            result_json = await llm_provider.generate_json(
                prompt=prompt,
                system_prompt=prompts.TECHNICAL_RECRUITER
            )
            
            return DiagnosticsResult(**result_json)
        except Exception as e:
            logger.error(f"Diagnostics Engine failed: {str(e)}")
            # Fallback safe response
            return DiagnosticsResult(
                issues=["Could not complete full analysis due to an error."],
                warnings=[],
                strengths=["Basic parsing succeeded."],
                priority_fixes=["Please try again later."]
            )

diagnostics_engine = DiagnosticsEngine()
