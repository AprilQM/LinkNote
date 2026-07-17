# main.py
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import os
import socketio

# 加载环境变量
load_dotenv()

# 启动数据库相关
from app.database import engine, Base, get_direct_db
from app import models

Base.metadata.create_all(bind=engine)

from app.cores import init_project
from app.cores.log import LoggedRoute


# ====== 使用 lifespan 替代 on_event ======
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    init_project.ensure_file_storage_path()
    with get_direct_db() as db:
        try:
            init_project.ensure_system_groups(db)
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    yield


# 创建应用实例，并传入 lifespan
app = FastAPI(lifespan=lifespan)

# ================ 添加 CORS 中间件 ================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================ 注册路由 ================
from app.api import user, auth, encrypt, file, tag, post, comment, chat, notification, esp, group, analytics

app.include_router(user.router)
app.include_router(auth.router)
app.include_router(encrypt.router)
app.include_router(file.router)
app.include_router(tag.router)
app.include_router(post.router)
app.include_router(comment.router)
app.include_router(chat.router)
app.include_router(notification.router)
app.include_router(esp.router)
app.include_router(group.router)
app.include_router(analytics.router)

# ================ Socket.IO 配置 ================
# 导入 Socket.IO 服务器和事件处理器
from app.cores.socketio_server import sio
from app.cores import socketio_events

# 创建组合的 ASGI 应用
socket_app = socketio.ASGIApp(
    sio,
    other_asgi_app=app,
    socketio_path='socket.io'
)

if __name__ == "__main__":
    uvicorn.run("main:socket_app", host="0.0.0.0", port=8080, workers=int(os.getenv("WORKERS", "1")))

