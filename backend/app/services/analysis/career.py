import json
from typing import Dict, Any
from app.models.feedback_schemas import CareerAlignment
from app.services.llm.provider import llm_provider
from app.services.llm.prompts import prompts
from app.core.logging import logger

class CareerAlignmentEngine:
    async def analyze(self, resume_data: Dict[str, Any], target_role: str, target_jd: str = "") -> CareerAlignment:
        """
        Uses LLM to evaluate alignment between current resume and target career trajectory.
        """
        prompt = prompts.CAREER_ALIGNMENT.format(
            resume_data=json.dumps(resume_data, indent=2),
            target_role=target_role,
            target_jd=target_jd
        )
        
        try:
            result_json = await llm_provider.generate_json(
                prompt=prompt,
                system_prompt=prompts.CAREER_COACH
            )
            return CareerAlignment(**result_json)
        except Exception as e:
            logger.error(f"Career Alignment Engine failed: {str(e)}")
            return CareerAlignment(
                career_gaps=["Analysis failed due to an error."],
                role_mismatch=[],
                promotion_readiness="Unknown"
            )

career_alignment_engine = CareerAlignmentEngine()
