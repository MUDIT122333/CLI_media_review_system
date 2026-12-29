import json, os

try:
    import redis
except ImportError:
    redis = None

class ReviewCache:
    def __init__(self):
        self.client = None
        if redis:
            try:
                self.client = redis.Redis.from_url(
                    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
                    decode_responses=True, socket_connect_timeout=1)
                self.client.ping()
            except Exception:
                self.client = None

    def get(self, media_id):
        if not self.client: return None
        try:
            value = self.client.get(f"reviews:{media_id}")
            return json.loads(value) if value else None
        except Exception: return None

    def set(self, media_id, rows, ttl=300):
        if self.client:
            try: self.client.setex(f"reviews:{media_id}", ttl, json.dumps(rows))
            except Exception: pass

    def invalidate(self, media_id):
        if self.client:
            try: self.client.delete(f"reviews:{media_id}")
            except Exception: pass
