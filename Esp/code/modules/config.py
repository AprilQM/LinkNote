"""
配置管理模块
负责配置文件的读取、写入、验证和重置
"""

import ujson
import os


# 默认配置
DEFAULT_CONFIG = {
    # WiFi配置
    "wifi": {
        "ssid": "",
        "password": "",
        "timeout": 30
    },
    # 服务器配置
    "server": {
        "ip": "",
        "port": 8080,
        "username": "",
        "password": "",
        "poll_interval": 60
    },
    # 系统配置
    "system": {
        "volume": 70,
        "backlight": 200,
        "animation": True,
        "language": "zh-CN",
        "timezone": 8
    },
    # AP配置（配置模式）
    "ap": {
        "ssid": "小链",
        "password": "12345678",
        "ip": "192.168.4.1",
        "port": 80
    }
}


class Config:
    """配置管理类"""
    
    def __init__(self, config_path="/config.json"):
        """初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self._config = None
        self._loaded = False
    
    def load(self):
        """从文件加载配置
        
        Returns:
            bool: 加载是否成功
        """
        try:
            # 检查配置文件是否存在
            if not self._config_exists():
                print("⚠️  配置文件不存在，使用默认配置")
                self._config = self._deep_copy(DEFAULT_CONFIG)
                self._loaded = True
                return True
            
            # 读取配置文件
            with open(self.config_path, 'r') as f:
                content = f.read()
                self._config = ujson.loads(content)
            
            # 验证配置
            if not self.validate():
                print("⚠️  配置验证失败，使用默认配置")
                self._config = self._deep_copy(DEFAULT_CONFIG)
            else:
                print("✅ 配置加载成功")
            
            self._loaded = True
            return True
            
        except Exception as e:
            print(f"❌ 配置加载失败: {e}")
            self._config = self._deep_copy(DEFAULT_CONFIG)
            self._loaded = True
            return False
    
    def save(self):
        """保存配置到文件
        
        Returns:
            bool: 保存是否成功
        """
        if not self._loaded:
            print("❌ 配置未加载，无法保存")
            return False
        
        try:
            # 验证配置
            if not self.validate():
                print("❌ 配置验证失败，无法保存")
                return False
            
            # 写入配置文件
            with open(self.config_path, 'w') as f:
                ujson.dump(self._config, f)
            
            print("✅ 配置保存成功")
            return True
            
        except Exception as e:
            print(f"❌ 配置保存失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取配置项
        
        Args:
            key: 配置键，支持点号分隔的嵌套键（如 'wifi.ssid'）
            default: 默认值
        
        Returns:
            配置值或默认值
        """
        if not self._loaded:
            self.load()
        
        if not self._config:
            return default
        
        # 处理嵌套键
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """设置配置项
        
        Args:
            key: 配置键，支持点号分隔的嵌套键（如 'wifi.ssid'）
            value: 配置值
        
        Returns:
            bool: 设置是否成功
        """
        if not self._loaded:
            self.load()
        
        if not self._config:
            return False
        
        # 处理嵌套键
        keys = key.split('.')
        config = self._config
        
        # 导航到目标字典
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # 设置值
        config[keys[-1]] = value
        return True
    
    def reset(self):
        """重置为默认配置
        
        Returns:
            bool: 重置是否成功
        """
        try:
            self._config = self._deep_copy(DEFAULT_CONFIG)
            print("✅ 配置已重置为默认值")
            return True
        except Exception as e:
            print(f"❌ 配置重置失败: {e}")
            return False
    
    def validate(self):
        """验证配置有效性
        
        Returns:
            bool: 配置是否有效
        """
        if not self._config:
            return False
        
        try:
            # 验证WiFi配置
            wifi = self._config.get('wifi', {})
            if not isinstance(wifi, dict):
                return False
            
            # 验证服务器配置
            server = self._config.get('server', {})
            if not isinstance(server, dict):
                return False
            if not isinstance(server.get('port', 0), int):
                return False
            if not isinstance(server.get('poll_interval', 0), int):
                return False
            
            # 验证系统配置
            system = self._config.get('system', {})
            if not isinstance(system, dict):
                return False
            volume = system.get('volume', 0)
            if not isinstance(volume, int) or volume < 0 or volume > 100:
                return False
            backlight = system.get('backlight', 0)
            if not isinstance(backlight, int) or backlight < 0 or backlight > 255:
                return False
            
            # 验证AP配置
            ap = self._config.get('ap', {})
            if not isinstance(ap, dict):
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ 配置验证失败: {e}")
            return False
    
    def get_all(self):
        """获取所有配置
        
        Returns:
            dict: 完整配置字典
        """
        if not self._loaded:
            self.load()
        return self._deep_copy(self._config) if self._config else {}
    
    def _config_exists(self):
        """检查配置文件是否存在

        Returns:
            bool: 配置文件是否存在
        """
        try:
            # 尝试打开文件，如果失败则认为文件不存在
            with open(self.config_path, 'r') as f:
                return True
        except:
            return False
    
    def _deep_copy(self, obj):
        """深度复制对象（简化版，仅支持dict和基本类型）
        
        Args:
            obj: 要复制的对象
        
        Returns:
            复制的对象
        """
        if isinstance(obj, dict):
            return {k: self._deep_copy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._deep_copy(item) for item in obj]
        else:
            return obj
    
    def backup(self):
        """备份配置
        
        Returns:
            bool: 备份是否成功
        """
        try:
            backup_path = self.config_path + ".bak"
            if self._config_exists():
                with open(self.config_path, 'r') as f:
                    content = f.read()
                with open(backup_path, 'w') as f:
                    f.write(content)
                print("✅ 配置备份成功")
                return True
            return False
        except Exception as e:
            print(f"❌ 配置备份失败: {e}")
            return False
    
    def restore(self):
        """恢复配置
        
        Returns:
            bool: 恢复是否成功
        """
        try:
            backup_path = self.config_path + ".bak"
            if backup_path in os.listdir('/'):
                with open(backup_path, 'r') as f:
                    content = f.read()
                with open(self.config_path, 'w') as f:
                    f.write(content)
                self.load()
                print("✅ 配置恢复成功")
                return True
            return False
        except Exception as e:
            print(f"❌ 配置恢复失败: {e}")
            return False
    
    def is_configured(self):
        """检查是否已完成配置

        Returns:
            bool: 是否已完成基本配置
        """
        if not self._loaded:
            self.load()

        # 检查配置文件是否存在
        if not self._config_exists():
            return False

        # 检查WiFi配置
        wifi_ssid = self.get('wifi.ssid', '')
        if not wifi_ssid:
            return False

        # 检查服务器配置
        server_ip = self.get('server.ip', '')
        if not server_ip:
            return False

        return True


# 全局配置实例
_config = None


def get_config(config_path="/config.json"):
    """获取全局配置实例
    
    Args:
        config_path: 配置文件路径
    
    Returns:
        Config: 配置实例
    """
    global _config
    if _config is None:
        _config = Config(config_path)
    return _config