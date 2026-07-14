"""
WiFi管理模块
负责WiFi连接、AP模式、网络扫描和自动重连
"""

import network
import time
from . import config


class WiFi:
    """WiFi管理类"""
    
    def __init__(self, cfg=None):
        """初始化WiFi管理器
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
        """
        self.config = cfg if cfg else config.get_config()
        self.sta_if = network.WLAN(network.STA_IF)
        self.ap_if = network.WLAN(network.AP_IF)
        self._connected = False
        self._ap_mode = False
    
    def connect(self, ssid=None, password=None, timeout=30):
        """连接WiFi网络

        Args:
            ssid: WiFi SSID，如果为None则从配置读取
            password: WiFi密码，如果为None则从配置读取
            timeout: 连接超时时间（秒）

        Returns:
            bool: 连接是否成功
        """
        try:
            # 获取SSID和密码
            if ssid is None:
                ssid = self.config.get('wifi.ssid', '')
            if password is None:
                password = self.config.get('wifi.password', '')

            if not ssid:
                print("❌ WiFi SSID为空，无法连接")
                return False

            # 重置WiFi接口，清除之前的状态
            self.sta_if.active(False)
            time.sleep(0.5)

            # 激活Station接口
            self.sta_if.active(True)
            time.sleep(0.5)

            # 断开现有连接
            if self.sta_if.isconnected():
                self.sta_if.disconnect()
                time.sleep(0.5)

            print(f"📡 正在连接WiFi: {ssid}")

            # 连接WiFi
            self.sta_if.connect(ssid, password)

            # 等待连接
            start_time = time.time()
            while not self.sta_if.isconnected():
                if time.time() - start_time > timeout:
                    print(f"❌ WiFi连接超时（{timeout}秒）")
                    return False
                time.sleep(0.5)

            self._connected = True
            ip, _, _, gateway = self.sta_if.ifconfig()
            print(f"✅ WiFi连接成功")
            print(f"   IP地址: {ip}")
            print(f"   网关: {gateway}")
            print(f"   信号强度: {self.get_rssi()} dBm")

            return True

        except Exception as e:
            print(f"❌ WiFi连接失败: {e}")
            self._connected = False
            return False
    
    def disconnect(self):
        """断开WiFi连接
        
        Returns:
            bool: 断开是否成功
        """
        try:
            if self.sta_if.isconnected():
                self.sta_if.disconnect()
                self._connected = False
                print("✅ WiFi已断开")
                return True
            return False
        except Exception as e:
            print(f"❌ WiFi断开失败: {e}")
            return False
    
    def is_connected(self):
        """检查WiFi连接状态
        
        Returns:
            bool: 是否已连接
        """
        try:
            self._connected = self.sta_if.isconnected()
            return self._connected
        except:
            return False
    
    def get_ip(self):
        """获取IP地址
        
        Returns:
            str: IP地址，未连接返回None
        """
        try:
            if self.sta_if.isconnected():
                ip, _, _, _ = self.sta_if.ifconfig()
                return ip
            return None
        except:
            return None
    
    def get_rssi(self):
        """获取WiFi信号强度
        
        Returns:
            int: 信号强度（dBm），未连接返回None
        """
        try:
            if self.sta_if.isconnected():
                return self.sta_if.status('rssi')
            return None
        except:
            return None
    
    def scan_networks(self):
        """扫描可用WiFi网络
        
        Returns:
            list: 网络列表，每个网络包含(ssid, bssid, channel, rssi, authmode, hidden)
        """
        try:
            # 激活Station接口
            if not self.sta_if.active():
                self.sta_if.active(True)
                time.sleep(0.5)
            
            print("🔍 正在扫描WiFi网络...")
            networks = self.sta_if.scan()
            
            # 按信号强度排序
            networks.sort(key=lambda x: x[3], reverse=True)
            
            print(f"✅ 发现 {len(networks)} 个WiFi网络")
            for net in networks:
                ssid = net[0].decode('utf-8') if isinstance(net[0], bytes) else net[0]
                rssi = net[3]
                print(f"   - {ssid}: {rssi} dBm")
            
            return networks
            
        except Exception as e:
            print(f"❌ WiFi扫描失败: {e}")
            return []
    
    def start_ap(self, ssid=None, password=None, ip=None):
        """启动AP模式（热点）
        
        Args:
            ssid: AP SSID，如果为None则从配置读取
            password: AP密码，如果为None则从配置读取
            ip: AP IP地址，如果为None则从配置读取
        
        Returns:
            bool: 启动是否成功
        """
        try:
            # 获取AP配置
            if ssid is None:
                ssid = self.config.get('ap.ssid', 'LinkNote_Config')
            if password is None:
                password = self.config.get('ap.password', '12345678')
            if ip is None:
                ip = self.config.get('ap.ip', '192.168.4.1')
            
            # 停止Station模式
            if self.sta_if.active():
                self.sta_if.active(False)
            
            # 激活AP接口
            if not self.ap_if.active():
                self.ap_if.active(True)
            
            # 配置AP
            self.ap_if.config(essid=ssid, password=password)
            self.ap_if.ifconfig((ip, '255.255.255.0', ip, ip))
            
            self._ap_mode = True
            print(f"✅ AP模式已启动")
            print(f"   SSID: {ssid}")
            print(f"   密码: {password}")
            print(f"   IP地址: {ip}")
            
            return True
            
        except Exception as e:
            print(f"❌ AP模式启动失败: {e}")
            self._ap_mode = False
            return False
    
    def stop_ap(self):
        """停止AP模式
        
        Returns:
            bool: 停止是否成功
        """
        try:
            if self.ap_if.active():
                self.ap_if.active(False)
                self._ap_mode = False
                print("✅ AP模式已停止")
                return True
            return False
        except Exception as e:
            print(f"❌ AP模式停止失败: {e}")
            return False
    
    def is_ap_active(self):
        """检查AP模式是否激活
        
        Returns:
            bool: AP模式是否激活
        """
        return self._ap_mode
    
    def get_ap_config(self):
        """获取AP配置
        
        Returns:
            dict: AP配置信息
        """
        try:
            if self.ap_if.active():
                essid = self.ap_if.config('essid')
                ip, _, _, _ = self.ap_if.ifconfig()
                return {
                    'ssid': essid,
                    'ip': ip
                }
            return None
        except:
            return None
    
    def auto_reconnect(self, retry_interval=5, max_retries=None):
        """自动重连WiFi
        
        Args:
            retry_interval: 重试间隔（秒）
            max_retries: 最大重试次数，None表示无限重试
        
        Returns:
            bool: 连接是否成功
        """
        retry_count = 0
        
        while True:
            if self.is_connected():
                return True
            
            print(f"🔄 尝试重连WiFi... (第{retry_count + 1}次)")
            
            if self.connect():
                return True
            
            retry_count += 1
            
            if max_retries is not None and retry_count >= max_retries:
                print(f"❌ 达到最大重试次数 {max_retries}")
                return False
            
            time.sleep(retry_interval)
    
    def check_connection(self):
        """检查并维护WiFi连接
        
        Returns:
            bool: 连接状态
        """
        if not self.is_connected():
            print("⚠️  WiFi连接已断开，尝试重连...")
            return self.auto_reconnect(retry_interval=5, max_retries=3)
        return True
    
    def get_status(self):
        """获取WiFi状态信息
        
        Returns:
            dict: 状态信息
        """
        status = {
            'connected': self.is_connected(),
            'ap_mode': self.is_ap_active()
        }
        
        if self.is_connected():
            status['ip'] = self.get_ip()
            status['rssi'] = self.get_rssi()
            status['ssid'] = self.config.get('wifi.ssid', '')
        
        if self.is_ap_active():
            ap_config = self.get_ap_config()
            if ap_config:
                status['ap_ssid'] = ap_config['ssid']
                status['ap_ip'] = ap_config['ip']
        
        return status


# 全局WiFi实例
_wifi = None


def get_wifi(cfg=None):
    """获取全局WiFi实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        WiFi: WiFi实例
    """
    global _wifi
    if _wifi is None:
        _wifi = WiFi(cfg)
    return _wifi