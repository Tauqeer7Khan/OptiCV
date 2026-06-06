import redis
import json
from typing import Any, Optional
from app.core.ml_config import ml_settings
from app.core.logging import logger

class RedisCache:
    def __init__(self):
        self.client = redis.Redis(
            host=ml_settings.REDIS_HOST,
            port=ml_settings.REDIS_PORT,
            db=ml_settings.REDIS_DB,
            password=ml_settings.REDIS_PASSWORD,
            decode_responses=True
        )

    def get(self, key: str) -> Optional[Any]:
        try:
            data = self.client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.warning(f"Redis get failed for {key}: {e}")
            return None

    def set(self, key: str, value: Any, ttl: int = 3600):
        try:
            self.client.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.warning(f"Redis set failed for {key}: {e}")

redis_cache = RedisCache()
