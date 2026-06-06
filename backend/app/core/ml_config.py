from pydantic_settings import BaseSettings

class MLSettings(BaseSettings):
    # Model settings
    EMBEDDING_MODEL: str = "BAAI/bge-large-en-v1.5"
    NER_MODEL_PATH: str = "en_core_web_trf" # fallback/custom path
    
    # Redis settings for caching embeddings and skills
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    
    # MLflow tracking
    MLFLOW_TRACKING_URI: str = "http://localhost:5000"
    EXPERIMENT_NAME: str = "resume_ner_training"

    # Thresholds
    SIMILARITY_THRESHOLD: float = 0.75
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

ml_settings = MLSettings()
