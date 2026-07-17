import time
from jose import jwt, JWTError
import os
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.users import User
from app.repositories import user_repo, group_repo
from pydantic import BaseModel
import requests

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))


class TokenData(BaseModel):
    id: int
    sub: str
    register_value: str
    is_admin: bool
    is_ban: bool


def create_access_token(data: TokenData) -> str:
    to_encode = data.model_dump()
    expire = time.time() + (ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token", auto_error=False)


async def get_current_user(
        token: str | None = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exception
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_data = TokenData.model_validate(payload)
    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    user = user_repo.get_user_by_id(db, token_data.id)
    if user is None:
        raise credentials_exception

    if group_repo.is_user_ban(db, user.id) and not group_repo.is_user_admin(db, user.id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户被封禁",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # add is_admin/is_ban from group repo
    user.is_admin = group_repo.is_user_admin(db, user.id)
    user.is_ban = group_repo.is_user_ban(db, user.id)

    return user


async def get_current_user_optional(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
) -> User | None:
    """可选的用户认证，如果没有提供token或token无效则返回None"""
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_data = TokenData.model_validate(payload)
    except (JWTError, ValueError, TypeError):
        return None

    user = user_repo.get_user_by_id(db, token_data.id)
    if user is None:
        return None
    return user


# 用爬虫检测智慧食堂是否正确
def check_smart_school_login(idcard, psw) -> dict:
    response = {
        "status": False
    }
    session = requests.session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
    })
    session.cookies.update({'encGrpId': '86B0AC41DA714DDDE050357002BE22C7'})

    session.get('http://st.hsyz.cn/weixin/getWxLoginPage.action')

    data = {
        "idcard": idcard,
        "psw": psw,
        "wxid": "",
        "serivceo": ""
    }

    response["status"] = session.post('http://st.hsyz.cn/weixin/loginWxCatering.action', data=data,
                                      allow_redirects=False).status_code == 302

    session.close()

    return response
