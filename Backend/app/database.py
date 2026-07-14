import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.orm import sessionmaker
from typing import Generator
from contextlib import contextmanager

# ======================
# 数据库配置
# ======================
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "link_note")

# ======================
# 连接池配置
# ======================
POOL_SIZE = int(os.getenv("POOL_SIZE", "20"))
MAX_OVERFLOW = int(os.getenv("MAX_OVERFLOW", "40"))
POOL_RECYCLE = int(os.getenv("POOL_RECYCLE", "3600"))
POOL_TIMEOUT = int(os.getenv("POOL_TIMEOUT", "30"))

# 完整的数据库 URL（用于正常操作）
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# ======================
# 自动创建数据库（如果不存在）
# ======================
def _create_database_if_not_exists():
    """连接 MySQL 系统库，创建目标数据库（仅在需要时）"""
    # 先连到 'mysql' 系统库（不能连不存在的库）
    init_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/mysql"
    init_engine = create_engine(init_url, pool_pre_ping=True)

    with init_engine.connect() as conn:
        # noinspection SqlNoDataSourceInspection
        conn.execute(
            text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))


# 只在环境变量明确要求时才自动创建
if os.getenv("AUTO_CREATE_DB", "false").lower() == "true":
    _create_database_if_not_exists()

# ======================
# 正常引擎和会话（连到 link_note 库）
# ======================
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_size=POOL_SIZE,
    max_overflow=MAX_OVERFLOW,
    pool_recycle=POOL_RECYCLE,
    pool_timeout=POOL_TIMEOUT
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ======================
# 会话获取函数
# ======================

def get_db() -> Generator[Session, None, None]:
    """FastAPI 路由依赖注入使用"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_direct_db() -> Session:
    """测试/脚本/初始化使用，支持 with 语句"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# ======================
# ORM 基类
# ======================
Base = declarative_base()
