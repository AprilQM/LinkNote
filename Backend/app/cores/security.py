from passlib.context import CryptContext
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    对明文密码进行哈希
    """
    salt = os.getenv("PASSWORD_SALT", "")
    return pwd_context.hash(password+salt)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码与哈希是否匹配（用于登录）
    verify_password("111111", user_repo.get_user_by_id(db, 254297650536576).password_hash)
    """
    salt = os.getenv("PASSWORD_SALT", "")
    return pwd_context.verify(plain_password+salt, hashed_password)


if __name__ == "__main__":
    pass
