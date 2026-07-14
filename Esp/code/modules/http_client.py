"""
HTTP客户端模块
封装HTTP请求，支持GET、POST、错误处理和重试机制
"""

import urequests
import ujson
import time
from . import config


class HttpClient:
    """HTTP客户端类"""
    
    def __init__(self, cfg=None, timeout=10, max_retries=3):
        """初始化HTTP客户端
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
        """
        self.config = cfg if cfg else config.get_config()
        self.timeout = timeout
        self.max_retries = max_retries
        self._default_headers = {
            'User-Agent': 'LinkNote-ESP32C3/1.0',
            'Content-Type': 'application/json'
        }
    
    def get(self, url, params=None, headers=None):
        """发送GET请求
        
        Args:
            url: 请求URL
            params: URL参数（字典）
            headers: 请求头（字典）
        
        Returns:
            dict: {'success': bool, 'status_code': int, 'data': dict, 'error': str}
        """
        return self._request('GET', url, params=params, headers=headers)
    
    def post(self, url, data=None, headers=None):
        """发送POST请求
        
        Args:
            url: 请求URL
            data: POST数据（字典）
            headers: 请求头（字典）
        
        Returns:
            dict: {'success': bool, 'status_code': int, 'data': dict, 'error': str}
        """
        return self._request('POST', url, data=data, headers=headers)
    
    def put(self, url, data=None, headers=None):
        """发送PUT请求
        
        Args:
            url: 请求URL
            data: PUT数据（字典）
            headers: 请求头（字典）
        
        Returns:
            dict: {'success': bool, 'status_code': int, 'data': dict, 'error': str}
        """
        return self._request('PUT', url, data=data, headers=headers)
    
    def delete(self, url, headers=None):
        """发送DELETE请求
        
        Args:
            url: 请求URL
            headers: 请求头（字典）
        
        Returns:
            dict: {'success': bool, 'status_code': int, 'data': dict, 'error': str}
        """
        return self._request('DELETE', url, headers=headers)
    
    def _request(self, method, url, params=None, data=None, headers=None):
        """发送HTTP请求（内部方法）
        
        Args:
            method: HTTP方法（GET、POST、PUT、DELETE）
            url: 请求URL
            params: URL参数（字典）
            data: 请求体数据（字典）
            headers: 请求头（字典）
        
        Returns:
            dict: 响应结果
        """
        # 合并请求头
        request_headers = self._default_headers.copy()
        if headers:
            request_headers.update(headers)
        
        # 构建完整URL（添加参数）
        full_url = url
        if params:
            query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
            full_url = f"{url}?{query_string}"
        
        # 准备请求体
        body = None
        if data:
            body = ujson.dumps(data)
        
        # 重试逻辑
        last_error = None
        for attempt in range(self.max_retries):
            try:
                print(f"🌐 {method} {full_url} (尝试 {attempt + 1}/{self.max_retries})")
                
                # 发送请求
                response = None
                try:
                    if method == 'GET':
                        response = urequests.get(full_url, headers=request_headers, timeout=self.timeout)
                    elif method == 'POST':
                        response = urequests.post(full_url, data=body, headers=request_headers, timeout=self.timeout)
                    elif method == 'PUT':
                        response = urequests.put(full_url, data=body, headers=request_headers, timeout=self.timeout)
                    elif method == 'DELETE':
                        response = urequests.delete(full_url, headers=request_headers, timeout=self.timeout)
                    else:
                        return {
                            'success': False,
                            'status_code': 0,
                            'data': None,
                            'error': f'不支持的HTTP方法: {method}'
                        }
                except Exception as e:
                    print(f"⚠️  网络错误: {e}")
                    last_error = str(e)
                    # 等待后重试
                    time.sleep(1)
                    continue
                
                # 读取响应
                status_code = response.status_code
                response_text = response.text
                
                # 关闭响应
                response.close()
                response = None
                
                # 解析响应
                if response_text:
                    try:
                        response_data = ujson.loads(response_text)
                    except:
                        response_data = {'raw': response_text}
                else:
                    response_data = None
                
                # 检查状态码
                if 200 <= status_code < 300:
                    print(f"✅ 请求成功: {status_code}")
                    return {
                        'success': True,
                        'status_code': status_code,
                        'data': response_data,
                        'error': None
                    }
                else:
                    print(f"⚠️  请求失败: {status_code}")
                    return {
                        'success': False,
                        'status_code': status_code,
                        'data': response_data,
                        'error': f'HTTP错误: {status_code}'
                    }
                    
            except OSError as e:
                last_error = str(e)
                print(f"⚠️  网络错误: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(1)  # 重试前等待
            except Exception as e:
                last_error = str(e)
                print(f"⚠️  请求错误: {e}")
                break  # 非网络错误，不重试
        
        # 所有重试都失败
        return {
            'success': False,
            'status_code': 0,
            'data': None,
            'error': last_error or '请求失败'
        }
    
    def set_timeout(self, timeout):
        """设置请求超时时间
        
        Args:
            timeout: 超时时间（秒）
        """
        self.timeout = timeout
    
    def set_max_retries(self, max_retries):
        """设置最大重试次数
        
        Args:
            max_retries: 最大重试次数
        """
        self.max_retries = max_retries
    
    def add_header(self, key, value):
        """添加默认请求头
        
        Args:
            key: 请求头键
            value: 请求头值
        """
        self._default_headers[key] = value
    
    def clear_headers(self):
        """清除所有默认请求头"""
        self._default_headers = {}
    
    def get_from_server(self, endpoint, params=None):
        """从配置的服务器发送GET请求
        
        Args:
            endpoint: API端点（如 '/api/esp/message'）
            params: URL参数
        
        Returns:
            dict: 响应结果
        """
        # 从配置获取服务器信息
        server_ip = self.config.get('server.ip', '')
        server_port = self.config.get('server.port', 8080)
        
        if not server_ip:
            return {
                'success': False,
                'status_code': 0,
                'data': None,
                'error': '服务器IP未配置'
            }
        
        # 添加认证参数
        username = self.config.get('server.username', '')
        password = self.config.get('server.password', '')
        
        if params is None:
            params = {}
        
        if username:
            params['username'] = username
        if password:
            params['password'] = password
        
        # 构建完整URL
        url = f"http://{server_ip}:{server_port}{endpoint}"
        
        return self.get(url, params=params)
    
    def post_to_server(self, endpoint, data=None):
        """向配置的服务器发送POST请求
        
        Args:
            endpoint: API端点（如 '/api/esp/status'）
            data: POST数据
        
        Returns:
            dict: 响应结果
        """
        # 从配置获取服务器信息
        server_ip = self.config.get('server.ip', '')
        server_port = self.config.get('server.port', 8080)
        
        if not server_ip:
            return {
                'success': False,
                'status_code': 0,
                'data': None,
                'error': '服务器IP未配置'
            }
        
        # 构建完整URL
        url = f"http://{server_ip}:{server_port}{endpoint}"
        
        return self.post(url, data=data)


# 全局HTTP客户端实例
_http_client = None


def get_http_client(cfg=None):
    """获取全局HTTP客户端实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        HttpClient: HTTP客户端实例
    """
    global _http_client
    if _http_client is None:
        _http_client = HttpClient(cfg)
    return _http_client