import litellm
import json
from app.core.llm_config import llm_settings
from app.core.logging import logger
import os

# Set environment variables for LiteLLM so it can route correctly
os.environ["OPENAI_API_KEY"] = llm_settings.OPENAI_API_KEY
os.environ["ANTHROPIC_API_KEY"] = llm_settings.ANTHROPIC_API_KEY
os.environ["GEMINI_API_KEY"] = llm_settings.GEMINI_API_KEY

# Optional: Langfuse for Observability
if llm_settings.LANGFUSE_PUBLIC_KEY:
    litellm.success_callback = ["langfuse"]
    os.environ["LANGFUSE_PUBLIC_KEY"] = llm_settings.LANGFUSE_PUBLIC_KEY
    os.environ["LANGFUSE_SECRET_KEY"] = llm_settings.LANGFUSE_SECRET_KEY
    os.environ["LANGFUSE_HOST"] = llm_settings.LANGFUSE_HOST

class LLMProvider:
    def __init__(self, default_model: str = None):
        self.default_model = default_model or llm_settings.DEFAULT_LLM_PROVIDER

    async def generate(self, prompt: str, system_prompt: str = "You are a helpful AI.", model: str = None, temperature: float = 0.2) -> str:
        """
        Generates text using the litellm router, providing abstraction over OpenAI, Anthropic, Gemini.
        """
        active_model = model or self.default_model
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = await litellm.acompletion(
                model=active_model,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM Generation failed for model {active_model}: {str(e)}")
            raise e

    async def generate_json(self, prompt: str, system_prompt: str, model: str = None, temperature: float = 0.1) -> dict:
        """
        Forces JSON output, returning a parsed dictionary.
        """
        # Force JSON structure in system prompt
        json_system_prompt = system_prompt + "\n\nYou MUST return ONLY valid JSON."
        
        active_model = model or self.default_model
        try:
            # Note: For strict JSON, newer models support response_format={"type": "json_object"}
            kwargs = {
                "model": active_model,
                "messages": [
                    {"role": "system", "content": json_system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "temperature": temperature
            }
            if "gpt" in active_model:
                kwargs["response_format"] = {"type": "json_object"}
                
            response = await litellm.acompletion(**kwargs)
            content = response.choices[0].message.content
            
            # Simple cleanup if the model wraps it in markdown blocks
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
                
            return json.loads(content)
        except Exception as e:
            logger.error(f"JSON Parsing failed from LLM: {str(e)}")
            # Fallback or raise
            raise ValueError(f"Failed to parse JSON from LLM: {str(e)}")

llm_provider = LLMProvider()
