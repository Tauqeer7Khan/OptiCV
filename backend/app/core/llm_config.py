from pydantic_settings import BaseSettings

class LLMSettings(BaseSettings):
    # Provider keys
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    
    # Defaults
    DEFAULT_LLM_PROVIDER: str = "openai/gpt-4o"
    DEFAULT_FAST_LLM_PROVIDER: str = "openai/gpt-3.5-turbo" # fallback/fast model
    
    # Observability (Langfuse or similar)
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

llm_settings = LLMSettings()
