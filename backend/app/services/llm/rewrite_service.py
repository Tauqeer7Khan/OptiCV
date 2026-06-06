import json
from typing import List
from app.models.feedback_schemas import RewriteSuggestion
from app.services.llm.provider import llm_provider
from app.services.llm.prompts import prompts
from app.core.logging import logger

class RewriteEngine:
    async def rewrite_bullets(self, bullets: List[str]) -> List[RewriteSuggestion]:
        """
        Rewrites a list of bullet points using the XYZ formula.
        Enforces safety against hallucinated metrics via system prompt.
        """
        if not bullets:
            return []

        prompt = prompts.REWRITE_BULLET.format(bullets=json.dumps(bullets, indent=2))
        
        try:
            result_json = await llm_provider.generate_json(
                prompt=prompt,
                system_prompt=prompts.REWRITE_EXPERT
            )
            
            rewrites = result_json.get("rewrites", [])
            return [RewriteSuggestion(**rw) for rw in rewrites]
        except Exception as e:
            logger.error(f"Rewrite Engine failed: {str(e)}")
            return []

rewrite_engine = RewriteEngine()
