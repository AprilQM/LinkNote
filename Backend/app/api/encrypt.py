from fastapi import APIRouter, Depends, HTTPException

from app.cores import encrypt
from app.cores.log import LoggedRoute

from app.redis_client import get_redis

router = APIRouter(prefix="/api/encrypt", tags=["encrypt"], route_class=LoggedRoute)


@router.get("/public_key")
def get_public_key(identification: str):
    """
        获取动态公钥
    """
    r = get_redis()

    if r.hget(f"rsa_key:{identification}", "private_key") is not None:
        raise HTTPException(400, detail="识别码已被使用")

    private_pem, public_pem = encrypt.get_key()

    r.hset(f"rsa_key:{identification}", mapping={
        "private_key": private_pem,
        "public_key": public_pem
    })
    r.expire(f"rsa_key:{identification}", 60*2)  # 2分钟

    return {
        "message": "success",
        "data": public_pem
    }

