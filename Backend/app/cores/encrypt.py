from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import os
import base64


def get_key():
    password = os.getenv("RSA_PASSWORD", "daw18HDU12dn")

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(password.encode())
    )
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return private_pem.decode(), public_pem.decode()


def rsa_decrypt_with_private_key(encrypted_b64: str, private_key_pem: str) -> str:
    """
    使用 RSA 私钥解密由 JavaScript (Web Crypto API) 加密的 Base64 密文。

    参数:
        encrypted_b64 (str): 从前端接收到的 Base64 编码密文
        private_key_pem (str): 私钥

    返回:
        str: 解密后的原始明文（UTF-8 字符串）

    异常:
        ValueError: 密文无效、Base64 错误、解密失败等
        TypeError: 私钥格式不支持
    """
    password = os.getenv("RSA_PASSWORD", "daw18HDU12dn").encode()
    try:
        # 1. Base64 解码密文
        encrypted_data = base64.b64decode(encrypted_b64)
    except Exception as e:
        raise ValueError(f"无效的 Base64 密文: {e}")

    try:
        # 2. 加载私钥
        private_key = serialization.load_pem_private_key(
            private_key_pem.encode('utf-8'),
            password=password
        )
    except ValueError as e:
        if "password" in str(e).lower():
            raise ValueError("私钥需要密码，请提供正确的 password 参数")
        else:
            raise ValueError(f"无效的私钥格式（必须是 PKCS#8 PEM）: {e}")
    except Exception as e:
        raise ValueError(f"加载私钥失败: {e}")

    try:
        # 3. 执行 RSA-OAEP 解密（与 Web Crypto API 完全兼容）
        decrypted = private_key.decrypt(
            encrypted_data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted.decode('utf-8')
    except Exception as e:
        raise ValueError(f"解密失败（可能原因：密钥不匹配、密文被篡改、长度超限）: {e}")
