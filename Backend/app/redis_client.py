import redis
import os

if os.getenv('REDIS_PASSWORD'):
    REDIS_POOL = redis.ConnectionPool(
        host=os.getenv("REDIS_HOST", "127.0.0.1"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        password=os.getenv('REDIS_PASSWORD'),
        decode_responses=True,
        max_connections=20,
        retry_on_timeout=True,
        protocol=2
    )
else:
    REDIS_POOL = redis.ConnectionPool(
        host=os.getenv("REDIS_HOST", "127.0.0.1"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True,
        max_connections=20,
        retry_on_timeout=True,
        protocol=2
    )


def get_redis():
    return redis.Redis(connection_pool=REDIS_POOL)
