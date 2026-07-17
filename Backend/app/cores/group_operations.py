from functools import wraps

# 存储所有注册的组操作
_operations = {}


def group_operation(name: str):
    """
    装饰器：注册一个组操作
    name: 操作标识符（如 "add_experience", "add_tag", "send_notification"）
    被装饰的函数接收 (db, group_id, user_ids, **kwargs) 参数
    返回 True 表示成功，False 表示失败
    """
    def decorator(func):
        _operations[name] = func

        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator


def execute_operation(name: str, db, group_id: int, user_ids: list, **kwargs) -> bool:
    """
    根据操作名称执行对应的组操作
    返回 True/False
    """
    if name not in _operations:
        raise ValueError(f"未知的组操作: {name}")

    return _operations[name](db, group_id, user_ids, **kwargs)


def get_operation_list() -> list:
    """获取所有已注册的操作列表"""
    return list(_operations.keys())
