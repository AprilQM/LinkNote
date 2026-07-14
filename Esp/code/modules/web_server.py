"""
Web服务器模块
提供HTTP服务，用于配置界面和API接口
"""

import socket
import ujson
import gc
from . import config


class WebServer:
    """Web服务器类"""

    def __init__(self, cfg=None, host='0.0.0.0', port=80):
        """初始化Web服务器

        Args:
            cfg: 配置实例，如果为None则使用全局配置
            host: 监听地址
            port: 监听端口
        """
        self.config = cfg if cfg else config.get_config()
        self.host = host
        self.port = port
        self._socket = None
        self._running = False
        self._routes = {}
        self._setup_routes()

    def _setup_routes(self):
        """设置路由"""
        self._routes = {
            'GET /': self._handle_index,
            'POST /save': self._handle_save_config,
        }

    def start(self):
        """启动Web服务器

        Returns:
            bool: 启动是否成功
        """
        try:
            # 清理旧的socket
            if self._socket:
                try:
                    self._socket.close()
                except:
                    pass
                self._socket = None

            # 强制垃圾回收
            gc.collect()

            # 创建socket
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            # 绑定地址和端口
            self._socket.bind((self.host, self.port))
            self._socket.listen(1)  # 减少backlog

            self._running = True
            print(f"🌐 Web服务器已启动: http://{self.host}:{self.port}")

            # 开始监听
            self._listen()

            return True

        except Exception as e:
            print(f"❌ Web服务器启动失败: {e}")
            if self._socket:
                try:
                    self._socket.close()
                except:
                    pass
                self._socket = None
            return False

    def stop(self):
        """停止Web服务器"""
        self._running = False
        if self._socket:
            try:
                self._socket.close()
            except:
                pass
            self._socket = None
        print("🌐 Web服务器已停止")

    def _listen(self):
        """监听连接"""
        while self._running:
            try:
                # 接受连接
                conn, addr = self._socket.accept()
                conn.settimeout(5)  # 设置超时

                try:
                    # 处理请求
                    self._handle_request(conn)
                except Exception as e:
                    print(f"⚠️  请求处理错误: {e}")
                finally:
                    # 确保关闭连接
                    try:
                        conn.close()
                    except:
                        pass

                # 主动垃圾回收
                gc.collect()

            except Exception as e:
                if self._running:
                    print(f"⚠️  Web服务器错误: {e}")
                    # 短暂延迟后继续
                    import time
                    time.sleep(0.1)

    def _handle_request(self, conn):
        """处理HTTP请求"""
        try:
            # 读取请求数据
            request = conn.recv(512).decode('utf-8')  # 减小缓冲区

            if not request:
                return

            # 解析请求行
            lines = request.split('\r\n')
            if len(lines) == 0:
                return

            first_line = lines[0]
            parts = first_line.split(' ')
            if len(parts) < 2:
                return

            method = parts[0]
            path = parts[1]

            # 查找路由处理器
            route_key = f'{method} {path}'
            handler = self._routes.get(route_key)

            if handler:
                response = handler(request)
            else:
                response = self._make_response(404, 'text/plain', 'Not Found')

            # 发送响应
            conn.send(response)

        except Exception as e:
            print(f"⚠️  请求处理错误: {e}")
            try:
                conn.send(self._make_response(500, 'text/plain', 'Internal Server Error'))
            except:
                pass

    def _make_response(self, status_code, content_type, body):
        """构建HTTP响应"""
        status_messages = {
            200: 'OK',
            400: 'Bad Request',
            404: 'Not Found',
            500: 'Internal Server Error'
        }

        status_message = status_messages.get(status_code, 'Unknown')

        if isinstance(body, str):
            body = body.encode('utf-8')

        response = f"HTTP/1.1 {status_code} {status_message}\r\n"
        response += f"Content-Type: {content_type}\r\n"
        response += f"Content-Length: {len(body)}\r\n"
        response += "Connection: close\r\n"
        response += "\r\n"

        return response.encode('utf-8') + body

    def _handle_index(self, request):
        """处理首页请求"""
        try:
            # 读取config.html文件
            with open('/resources/config/config.html', 'r') as f:
                html = f.read()

            # 替换变量
            html = html.replace('{{wifi_ssid}}', self.config.get('wifi.ssid', ''))
            html = html.replace('{{wifi_password}}', self.config.get('wifi.password', ''))
            html = html.replace('{{server_ip}}', self.config.get('server.ip', ''))
            html = html.replace('{{server_port}}', str(self.config.get('server.port', 8080)))
            html = html.replace('{{server_username}}', self.config.get('server.username', ''))
            html = html.replace('{{server_password}}', self.config.get('server.password', ''))

            return self._make_response(200, 'text/html', html)

        except Exception as e:
            print(f"❌ 加载配置页面失败: {e}")
            return self._make_response(500, 'text/plain', 'Failed to load config page')

    def _handle_save_config(self, request):
        """处理配置保存"""
        try:
            # 解析POST数据
            post_data = self._parse_post_data(request)

            # 更新配置
            self.config.set('wifi.ssid', post_data.get('wifi_ssid', ''))
            self.config.set('wifi.password', post_data.get('wifi_password', ''))
            self.config.set('server.ip', post_data.get('server_ip', ''))
            self.config.set('server.port', int(post_data.get('server_port', 8080)))
            self.config.set('server.username', post_data.get('server_username', ''))
            self.config.set('server.password', post_data.get('server_password', ''))

            # 保存配置
            if self.config.save():
                return self._make_response(200, 'application/json', ujson.dumps({'success': True}))
            else:
                return self._make_response(500, 'application/json', ujson.dumps({'success': False, 'error': '保存失败'}))

        except Exception as e:
            print(f"❌ 保存配置失败: {e}")
            return self._make_response(500, 'application/json', ujson.dumps({'success': False, 'error': str(e)}))

    def _parse_post_data(self, request):
        """解析POST数据"""
        try:
            # 提取POST数据
            lines = request.split('\r\n')
            post_data = lines[-1]

            # 解析表单数据
            data = {}
            for pair in post_data.split('&'):
                if '=' in pair:
                    key, value = pair.split('=', 1)
                    # URL解码
                    key = key.replace('+', ' ').replace('%20', ' ')
                    value = value.replace('+', ' ').replace('%20', ' ')
                    data[key] = value

            return data

        except Exception as e:
            print(f"⚠️  解析POST数据失败: {e}")
            return {}


# 全局Web服务器实例
_web_server = None


def get_web_server(cfg=None):
    """获取全局Web服务器实例

    Args:
        cfg: 配置实例

    Returns:
        WebServer: Web服务器实例
    """
    global _web_server
    if _web_server is None:
        _web_server = WebServer(cfg)
    return _web_server
