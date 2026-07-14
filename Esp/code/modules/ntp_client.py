"""
NTP时间同步模块
负责从NTP服务器获取时间并更新RTC
"""

import socket
import struct
import time
import machine
from . import config


# NTP服务器列表
NTP_SERVERS = [
    'ntp.aliyun.com',
    'cn.ntp.org.cn',
    'pool.ntp.org',
    'time.nist.gov'
]

# NTP请求包（48字节）
NTP_PACKET = b'\x1b' + 47 * b'\0'

# NTP时间戳基准（1900-01-01 00:00:00）
NTP_DELTA = 2208988800


class NTPClient:
    """NTP客户端类"""
    
    def __init__(self, cfg=None, server_index=0, timezone=8):
        """初始化NTP客户端
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
            server_index: 默认NTP服务器索引
            timezone: 时区（小时，东八区为8）
        """
        self.config = cfg if cfg else config.get_config()
        self.server_index = server_index
        self.timezone = timezone
        self._last_sync = None
        self._sync_count = 0
    
    def sync(self, server=None, timeout=5):
        """同步NTP时间
        
        Args:
            server: NTP服务器地址，如果为None则使用默认服务器
            timeout: 超时时间（秒）
        
        Returns:
            bool: 同步是否成功
        """
        try:
            # 获取NTP服务器
            if server is None:
                server = NTP_SERVERS[self.server_index]
            
            print(f"🕐 正在从 {server} 同步时间...")
            
            # 创建UDP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # MicroPython的socket不支持settimeout，使用非阻塞模式
            sock.setblocking(False)
            
            # 发送NTP请求
            sock.sendto(NTP_PACKET, (server, 123))
            
            # 接收NTP响应（使用简单的轮询）
            start_time = time.time()
            while True:
                try:
                    data, addr = sock.recvfrom(48)
                    break
                except:
                    if time.time() - start_time > timeout:
                        sock.close()
                        raise socket.timeout()
                    time.sleep(0.1)
            
            sock.close()
            
            # 解析NTP响应（提取时间戳）
            if len(data) < 48:
                print("❌ NTP响应数据不完整")
                return False
            
            # 解析传输时间戳（第40-47字节）
            ntp_time = struct.unpack('!I', data[40:44])[0]
            
            # 转换为Unix时间戳
            unix_time = ntp_time - NTP_DELTA
            
            # 应用时区
            unix_time += self.timezone * 3600
            
            # 更新RTC
            rtc = machine.RTC()
            rtc.datetime(time.gmtime(unix_time)[:6] + (0,))
            
            self._last_sync = time.time()
            self._sync_count += 1
            
            # 打印同步结果
            local_time = self.get_time()
            print(f"✅ 时间同步成功: {local_time}")
            print(f"   Unix时间戳: {unix_time}")
            print(f"   同步次数: {self._sync_count}")
            
            return True
            
        except Exception as e:
            if "timeout" in str(e).lower() or time.time() - start_time > timeout:
                print(f"❌ NTP同步超时（{timeout}秒）")
            else:
                print(f"❌ NTP同步失败: {e}")
            return False
    
    def get_time(self):
        """获取当前时间
        
        Returns:
            str: 格式化的时间字符串（HH:MM:SS）
        """
        try:
            rtc = machine.RTC()
            year, month, day, weekday, hour, minute, second, _ = rtc.datetime()
            return f"{hour:02d}:{minute:02d}:{second:02d}"
        except:
            return "--:--:--"
    
    def get_datetime(self):
        """获取当前日期时间
        
        Returns:
            str: 格式化的日期时间字符串（YYYY-MM-DD HH:MM:SS）
        """
        try:
            rtc = machine.RTC()
            year, month, day, weekday, hour, minute, second, _ = rtc.datetime()
            return f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{second:02d}"
        except:
            return "----/--/-- --:--:--"
    
    def get_timestamp(self):
        """获取当前Unix时间戳
        
        Returns:
            int: Unix时间戳
        """
        try:
            rtc = machine.RTC()
            year, month, day, weekday, hour, minute, second, _ = rtc.datetime()
            # 使用当前时间估算（不精确）
            return int(time.mktime((year, month, day, hour, minute, second, 0, 0)))
        except:
            return 0
    
    def set_timezone(self, timezone):
        """设置时区
        
        Args:
            timezone: 时区（小时，东八区为8）
        """
        self.timezone = timezone
        print(f"✅ 时区已设置为: UTC{timezone:+d}")
    
    def get_timezone(self):
        """获取时区
        
        Returns:
            int: 时区（小时）
        """
        return self.timezone
    
    def get_last_sync(self):
        """获取上次同步时间
        
        Returns:
            int: 上次同步的Unix时间戳，None表示从未同步
        """
        return self._last_sync
    
    def get_sync_count(self):
        """获取同步次数
        
        Returns:
            int: 同步次数
        """
        return self._sync_count
    
    def auto_sync(self, interval=3600):
        """自动同步时间
        
        Args:
            interval: 同步间隔（秒，默认1小时）
        """
        while True:
            # 从配置读取时区
            self.timezone = self.config.get('system.timezone', 8)
            
            # 尝试同步
            if self.sync():
                # 同步成功，等待下一次
                time.sleep(interval)
            else:
                # 同步失败，尝试下一个服务器
                self.server_index = (self.server_index + 1) % len(NTP_SERVERS)
                print(f"⚠️  切换到NTP服务器: {NTP_SERVERS[self.server_index]}")
                time.sleep(60)  # 1分钟后重试
    
    def check_and_sync(self, interval=3600):
        """检查并同步时间（如果需要）
        
        Args:
            interval: 同步间隔（秒）
        
        Returns:
            bool: 是否执行了同步
        """
        if self._last_sync is None:
            # 从未同步，立即同步
            return self.sync()
        
        # 检查是否需要重新同步
        elapsed = time.time() - self._last_sync
        if elapsed >= interval:
            return self.sync()
        
        return False
    
    def format_time(self, timestamp=None):
        """格式化时间戳为可读字符串
        
        Args:
            timestamp: Unix时间戳，如果为None则使用当前时间
        
        Returns:
            str: 格式化的时间字符串
        """
        if timestamp is None:
            return self.get_datetime()
        
        try:
            # 简单格式化（MicroPython的time.localtime可能不支持）
            # 这里简化处理
            return f"Timestamp: {timestamp}"
        except:
            return str(timestamp)


# 全局NTP客户端实例
_ntp_client = None


def get_ntp_client(cfg=None):
    """获取全局NTP客户端实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        NTPClient: NTP客户端实例
    """
    global _ntp_client
    if _ntp_client is None:
        _ntp_client = NTPClient(cfg)
    return _ntp_client