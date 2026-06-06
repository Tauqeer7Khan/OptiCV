import json
from typing import Dict, Any
from app.models.feedback_schemas import RoadmapTimeline
from app.services.llm.provider import llm_provider
from app.core.logging import logger

class RoadmapGenerator:
    async def generate(self, diagnostics_data: Dict[str, Any], career_data: Dict[str, Any]) -> RoadmapTimeline:
        """
        Generates a personalized action plan based on diagnostics and career gaps.
        """
        prompt = f"""Based on the following diagnostics and career gaps, generate an actionable roadmap for the candidate.
Diagnostics: {json.dumps(diagnostics_data)}
Career Gaps: {json.dumps(career_data)}

Return a JSON object:
{{
  "today": ["Fix X", "Update Y"],
  "this_week": ["Rewrite Z", "Add metric to A"],
  "this_month": ["Complete cert", "Network"],
  "next_3_months": ["Build portfolio", "Apply to roles"]
}}"""
        try:
            result_json = await llm_provider.generate_json(
                prompt=prompt,
                system_prompt="You are a tactical Career Coach. Output ONLY JSON."
            )
            return RoadmapTimeline(**result_json)
        except Exception as e:
            logger.error(f"Roadmap Generator failed: {str(e)}")
            return RoadmapTimeline(today=[], this_week=[], this_month=[], next_3_months=[])

roadmap_generator = RoadmapGenerator()
