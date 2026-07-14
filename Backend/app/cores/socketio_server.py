# socketio_server.py
# Socket.IO 服务器配置

import os
import socketio

# 创建 Socket.IO 服务器实例（单 worker 模式，使用内存存储）
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins='*',
    ping_timeout=60,
    ping_interval=25,
    max_http_buffer_size=10 * 1024 * 1024,
)

# 不要在这里创建 ASGIApp，在 main.py 中创建
