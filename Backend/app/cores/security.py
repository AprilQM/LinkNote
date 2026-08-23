from passlib.context import CryptContext
import os

# bcrypt 只读取前72字节，新版严格模式拒绝超长密码，设置 truncate_error=False 允许安全截断
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__truncate_error=False,
)


def hash_password(password: str) -> str:
    salt = os.getenv("PASSWORD_SALT", "")
    combined = (password + salt)[:72]
    return pwd_context.hash(combined)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    salt = os.getenv("PASSWORD_SALT", "")
    combined = (plain_password + salt)[:72]
    return pwd_context.verify(combined, hashed_password)


if __name__ == "__main__":
    pass
