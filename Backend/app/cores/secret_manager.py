"""
敏感信息管理器
安全地存储和读取敏感配置信息
"""
import os
import json
import hashlib
from typing import Optional
from pathlib import Path


class SecretManager:
    """敏感信息管理器"""

    def __init__(self, secret_file_path: Optional[str] = None):
        """
        初始化密钥管理器

        Args:
            secret_file_path: 密钥文件路径，如果为None则从环境变量读取
        """
        if secret_file_path is None:
            secret_file_path = os.getenv("SECRET_FILE_PATH", "./.secrets/secret.key")

        self.secret_file_path = Path(secret_file_path)

    def _ensure_secret_file_exists(self) -> None:
        """确保密钥文件存在，如果不存在则创建"""
        # 确保目录存在
        self.secret_file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.secret_file_path.exists():
            # 生成默认密钥
            secrets = {
                "db_password": "Admin_888",  # 默认密码，请在生产环境修改
                "jwt_secret_key": self._generate_random_key(64),
                "rsa_password": self._generate_random_key(32),
                "password_salt": self._generate_random_key(32),
                "system_user_password": self._generate_random_key(32),
                "smtp_password": "vdvceeljuhiidhij"  # 默认密码，请在生产环境修改
            }

            # 写入密钥文件
            self.secret_file_path.write_text(json.dumps(secrets, indent=2))

            # 设置文件权限（Unix系统）
            try:
                os.chmod(self.secret_file_path, 0o600)
            except:
                pass  # Windows系统可能不支持

    def _generate_random_key(self, length: int = 32) -> str:
        """
        生成随机密钥

        Args:
            length: 密钥长度

        Returns:
            随机密钥字符串
        """
        import secrets
        import base64

        # 生成随机字节并转换为Base64
        random_bytes = secrets.token_bytes(length)
        return base64.urlsafe_b64encode(random_bytes).decode('utf-8')[:length]

    def get_secret(self, key: str) -> Optional[str]:
        """
        获取密钥

        Args:
            key: 密钥名称

        Returns:
            密钥值，如果不存在则返回None
        """
        # 确保密钥文件存在
        self._ensure_secret_file_exists()

        # 读取密钥文件
        try:
            with open(self.secret_file_path, 'r', encoding='utf-8') as f:
                secrets = json.load(f)
                return secrets.get(key)
        except Exception as e:
            print(f"读取密钥文件失败: {e}")
            return None

    def update_secret(self, key: str, value: str) -> bool:
        """
        更新密钥

        Args:
            key: 密钥名称
            value: 新的密钥值

        Returns:
            是否成功
        """
        # 确保密钥文件存在
        self._ensure_secret_file_exists()

        try:
            with open(self.secret_file_path, 'r', encoding='utf-8') as f:
                secrets = json.load(f)

            secrets[key] = value

            with open(self.secret_file_path, 'w', encoding='utf-8') as f:
                json.dump(secrets, f, indent=2)

            # 重新设置文件权限
            try:
                os.chmod(self.secret_file_path, 0o600)
            except:
                pass

            return True
        except Exception as e:
            print(f"更新密钥失败: {e}")
            return False

    def get_all_secrets(self) -> dict:
        """
        获取所有密钥

        Returns:
            密钥字典
        """
        # 确保密钥文件存在
        self._ensure_secret_file_exists()

        try:
            with open(self.secret_file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"读取密钥文件失败: {e}")
            return {}


# 创建全局密钥管理器实例
secret_manager = SecretManager()


# 便捷函数
def get_db_password() -> str:
    """获取数据库密码"""
    password = secret_manager.get_secret("db_password")
    return password or os.getenv("DB_PASSWORD", "")


def get_jwt_secret_key() -> str:
    """获取JWT密钥"""
    key = secret_manager.get_secret("jwt_secret_key")
    return key or os.getenv("JWT_SECRET_KEY", "default_key")


def get_rsa_password() -> str:
    """获取RSA密码"""
    password = secret_manager.get_secret("rsa_password")
    return password or os.getenv("RSA_PASSWORD", "default")


def get_password_salt() -> str:
    """获取密码盐值"""
    salt = secret_manager.get_secret("password_salt")
    return salt or os.getenv("PASSWORD_SALT", "")


def get_system_user_password() -> str:
    """获取系统用户密码"""
    password = secret_manager.get_secret("system_user_password")
    return password or os.getenv("SYSTEM_USER_PASSWORD", "")


def get_smtp_password() -> str:
    """获取SMTP密码"""
    password = secret_manager.get_secret("smtp_password")
    return password or os.getenv("SMTP_PASSWORD", "")