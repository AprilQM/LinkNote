"""
安全工具函数模块
提供 HTML 转义、输入验证等安全功能
"""
import re
import html
from typing import Optional, List


def escape_html(text: str) -> str:
    """
    对用户输入进行 HTML 转义，防止 XSS 攻击

    Args:
        text: 需要转义的文本

    Returns:
        转义后的文本
    """
    if not text:
        return ""
    return html.escape(text, quote=True)


def escape_html_for_json(data: any) -> any:
    """
    递归地对 JSON 数据中的所有字符串进行 HTML 转义

    Args:
        data: 需要处理的数据（可以是字符串、字典、列表等）

    Returns:
        处理后的数据
    """
    if isinstance(data, str):
        return escape_html(data)
    elif isinstance(data, dict):
        return {key: escape_html_for_json(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [escape_html_for_json(item) for item in data]
    else:
        return data


def validate_username(username: str) -> tuple[bool, Optional[str]]:
    """
    验证用户名是否符合安全要求

    Args:
        username: 用户名

    Returns:
        (是否有效, 错误信息)
    """
    if not username:
        return False, "用户名不能为空"

    if len(username) < 4:
        return False, "用户名长度不能小于 4"

    if len(username) > 15:
        return False, "用户名长度不能大于 15"

    # 只允许字母、数字、下划线、中文
    if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', username):
        return False, "用户名只能包含字母、数字、下划线和中文"

    # 禁止保留用户名
    reserved_names = ['admin', 'system', 'root', 'administrator', 'api', 'apiuser']
    if username.lower() in reserved_names:
        return False, "该用户名不可用"

    return True, None


def validate_keyword(keyword: str) -> tuple[bool, Optional[str]]:
    """
    验证搜索关键字

    Args:
        keyword: 搜索关键字

    Returns:
        (是否有效, 错误信息)
    """
    if not keyword:
        return False, "关键字不能为空"

    if len(keyword) < 2:
        return False, "关键字过短"

    if len(keyword) > 50:
        return False, "关键字过长"

    # 过滤特殊字符，只保留字母、数字、中文、常用符号
    if not re.match(r'^[a-zA-Z0-9\u4e00-\u9fa5\s\-_.,?!]+$', keyword):
        return False, "关键字包含非法字符"

    return True, None


def validate_filename(filename: str) -> tuple[bool, Optional[str]]:
    """
    验证文件名安全性

    Args:
        filename: 文件名

    Returns:
        (是否有效, 错误信息)
    """
    if not filename:
        return False, "文件名不能为空"

    # 移除路径遍历字符
    if '..' in filename or '/' in filename or '\\' in filename:
        return False, "文件名包含非法字符"

    # 限制文件名长度
    if len(filename) > 255:
        return False, "文件名过长"

    # 只允许字母、数字、中文、常用符号
    if not re.match(r'^[a-zA-Z0-9\u4e00-\u9fa5\s\-_.()\[\]{}]+$', filename):
        return False, "文件名包含非法字符"

    return True, None


def sanitize_error_message(message: str) -> str:
    """
    清理错误消息，移除可能泄露系统信息的敏感内容

    Args:
        message: 原始错误消息

    Returns:
        清理后的错误消息
    """
    if not message:
        return "操作失败"

    # 移除文件路径信息
    message = re.sub(r'[A-Za-z]:\\[^\\]+\\[^\\]+', '[路径已隐藏]', message)
    message = re.sub(r'/[^/]+/[^/]+', '[路径已隐藏]', message)

    # 移除数据库表名和列名
    message = re.sub(r'table\s+[a-z_]+', 'table [表名已隐藏]', message, flags=re.IGNORECASE)
    message = re.sub(r'column\s+[a-z_]+', 'column [列名已隐藏]', message, flags=re.IGNORECASE)

    # 移除 SQL 语法错误详情
    message = re.sub(r'syntax\s+error.*', 'SQL语法错误', message, flags=re.IGNORECASE)

    return message


ALLOWED_IMAGE_TYPES = {
    'image/jpeg': ['.jpg', '.jpeg'],
    'image/png': ['.png'],
    'image/gif': ['.gif'],
    'image/webp': ['.webp'],
    'image/bmp': ['.bmp'],
    'image/svg+xml': ['.svg'],
}

ALLOWED_FILE_TYPES = {
    'image/jpeg': ['.jpg', '.jpeg'],
    'image/png': ['.png'],
    'image/gif': ['.gif'],
    'image/webp': ['.webp'],
    'image/bmp': ['.bmp'],
    'image/svg+xml': ['.svg'],
    'video/mp4': ['.mp4'],
    'video/webm': ['.webm'],
    'video/ogg': ['.ogv'],
}


def validate_file_type(content_type: str, filename: str) -> tuple[bool, Optional[str], List[str]]:
    """
    验证文件类型是否允许

    Args:
        content_type: 文件的 MIME 类型
        filename: 文件名

    Returns:
        (是否有效, 错误信息, 允许的扩展名列表)
    """
    if content_type not in ALLOWED_FILE_TYPES:
        return False, f"不支持的文件类型: {content_type}", list(ALLOWED_FILE_TYPES.keys())

    return True, None, ALLOWED_FILE_TYPES[content_type]
