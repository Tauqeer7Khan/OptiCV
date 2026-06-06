import asyncio
import json
from typing import Dict, Any
from app.services.llm.provider import llm_provider
from app.services.llm.prompts import prompts
from app.models.feedback_schemas import MultiAgentReview

class MultiAgentSystem:
    async def run_review(self, resume_data: Dict[str, Any], target_role: str = "") -> MultiAgentReview:
        """
        Runs parallel reviews using different AI Personas.
        """
        resume_json = json.dumps(resume_data)
        
        # Define the task prompt
        task_prompt = f"""Review this resume for the role of '{target_role}'.
Provide a JSON response with:
- "strengths": [list]
- "weaknesses": [list]
- "recommendations": [list]

Resume: {resume_json}"""

        # Run agents concurrently
        results = await asyncio.gather(
            llm_provider.generate_json(task_prompt, system_prompt=prompts.ATS_EXPERT),
            llm_provider.generate_json(task_prompt, system_prompt=prompts.TECHNICAL_RECRUITER),
            llm_provider.generate_json(task_prompt, system_prompt=prompts.HIRING_MANAGER),
            llm_provider.generate_json(task_prompt, system_prompt=prompts.CAREER_COACH),
            return_exceptions=True
        )

        def safe_result(res):
            if isinstance(res, Exception):
                return {"error": str(res)}
            return res

        return MultiAgentReview(
            ats_reviewer=safe_result(results[0]),
            technical_recruiter=safe_result(results[1]),
            hiring_manager=safe_result(results[2]),
            career_coach=safe_result(results[3])
        )

multi_agent_system = MultiAgentSystem()
