"""
速率限制模块
基于 Redis 的简单速率限制实现
"""
import time
from typing import Optional
from fastapi import Request, HTTPException, Depends
from app.redis_client import get_redis


class RateLimiter:
    """速率限制器"""

    def __init__(self, redis_client=None):
        self.redis = redis_client

    def is_allowed(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> tuple[bool, Optional[int]]:
        """
        检查是否允许请求

        Args:
            key: 速率限制的键（通常是 IP 或用户ID）
            max_requests: 时间窗口内允许的最大请求数
            window_seconds: 时间窗口（秒）

        Returns:
            (是否允许, 剩余等待时间秒数)
        """
        if not self.redis:
            # 如果 Redis 不可用，允许所有请求（降级处理）
            return True, None

        try:
            current_time = int(time.time())
            window_start = current_time - window_seconds

            # 使用 Redis 的有序集合来存储请求时间戳
            pipe = self.redis.pipeline()
            pipe.zremrangebyscore(key, 0, window_start)  # 移除过期的记录
            pipe.zcard(key)  # 获取当前窗口内的请求数
            pipe.zadd(key, {str(current_time): current_time})  # 添加当前请求
            pipe.expire(key, window_seconds)  # 设置过期时间
            results = pipe.execute()

            request_count = results[1]

            if request_count > max_requests:
                # 超过限制，计算需要等待的时间
                oldest_request = self.redis.zrange(key, 0, 0, withscores=True)
                if oldest_request:
                    oldest_time = oldest_request[0][1]
                    wait_time = int(oldest_time + window_seconds - current_time) + 1
                    return False, wait_time
                return False, window_seconds

            return True, None

        except Exception as e:
            # Redis 出错时降级，允许请求
            print(f"速率限制检查失败: {e}")
            return True, None


# 创建全局速率限制器实例
rate_limiter = RateLimiter()


def get_client_ip(request: Request) -> str:
    """获取客户端 IP 地址"""
    # 尝试从 X-Forwarded-For 获取真实 IP
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()

    # 尝试从 X-Real-IP 获取
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    # 使用直接连接的 IP
    return request.client.host


async def check_rate_limit(
    request: Request,
    max_requests: int = 60,
    window_seconds: int = 60,
    key_prefix: str = "rate_limit"
):
    """
    速率限制依赖函数

    Args:
        request: FastAPI 请求对象
        max_requests: 时间窗口内允许的最大请求数
        window_seconds: 时间窗口（秒）
        key_prefix: 键前缀

    Raises:
        HTTPException: 超过速率限制时抛出 429 错误
    """
    redis_client = get_redis()
    limiter = RateLimiter(redis_client)

    # 获取客户端 IP
    client_ip = get_client_ip(request)

    # 构建速率限制键
    key = f"{key_prefix}:{client_ip}"

    # 检查是否允许
    allowed, wait_time = limiter.is_allowed(key, max_requests, window_seconds)

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"请求过于频繁，请 {wait_time} 秒后再试",
            headers={
                "Retry-After": str(wait_time),
                "X-RateLimit-Limit": str(max_requests),
                "X-RateLimit-Window": str(window_seconds)
            }
        )


# 预定义的速率限制依赖
# 登录/注册：5次/分钟
def limit_auth(request: Request):
    return check_rate_limit(request, max_requests=5, window_seconds=60, key_prefix="auth")

# 文件上传：10次/分钟
def limit_upload(request: Request):
    return check_rate_limit(request, max_requests=10, window_seconds=60, key_prefix="upload")

# 搜索：20次/分钟
def limit_search(request: Request):
    return check_rate_limit(request, max_requests=20, window_seconds=60, key_prefix="search")

# 发帖：3次/分钟
def limit_post(request: Request):
    return check_rate_limit(request, max_requests=3, window_seconds=60, key_prefix="post")

# 评论：10次/分钟
def limit_comment(request: Request):
    return check_rate_limit(request, max_requests=10, window_seconds=60, key_prefix="comment")

# 通用API：60次/分钟
def limit_general(request: Request):
    return check_rate_limit(request, max_requests=60, window_seconds=60, key_prefix="general")