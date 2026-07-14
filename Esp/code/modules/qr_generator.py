"""
二维码生成模块
生成WiFi配置和URL二维码
"""

from . import config


class QRGenerator:
    """二维码生成器类"""
    
    def __init__(self, cfg=None):
        """初始化二维码生成器
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
        """
        self.config = cfg if cfg else config.get_config()
        self._uqr_available = self._check_uqr()
    
    def _check_uqr(self):
        """检查uqr库是否可用
        
        Returns:
            bool: uqr库是否可用
        """
        try:
            import uqr
            return True
        except ImportError:
            return False
    
    def generate_wifi_qr(self, ssid=None, password=None):
        """生成WiFi配置二维码
        
        Args:
            ssid: WiFi SSID，如果为None则从配置读取
            password: WiFi密码，如果为None则从配置读取
        
        Returns:
            str: 二维码数据（文本格式），如果失败返回None
        """
        try:
            # 获取WiFi配置
            if ssid is None:
                ssid = self.config.get('wifi.ssid', '')
            if password is None:
                password = self.config.get('wifi.password', '')
            
            if not ssid:
                print("❌ WiFi SSID为空，无法生成二维码")
                return None
            
            # 构建WiFi配置字符串（WIFI:S:SSID;T:WPA;P:PASSWORD;;）
            wifi_string = f"WIFI:S:{ssid};T:WPA;P:{password};;"
            
            print(f"✅ WiFi配置字符串: {wifi_string}")
            
            return wifi_string
            
        except Exception as e:
            print(f"❌ 生成WiFi二维码失败: {e}")
            return None
    
    def generate_url_qr(self, url):
        """生成URL二维码
        
        Args:
            url: URL地址
        
        Returns:
            str: 二维码数据（文本格式）
        """
        try:
            if not url:
                print("❌ URL为空")
                return None
            
            print(f"✅ URL字符串: {url}")
            
            return url
            
        except Exception as e:
            print(f"❌ 生成URL二维码失败: {e}")
            return None
    
    def generate_config_qr(self):
        """生成设备配置二维码（用于AP模式）
        
        Returns:
            str: 二维码数据，如果失败返回None
        """
        try:
            # 获取AP配置
            ap_ip = self.config.get('ap.ip', '192.168.4.1')
            ap_port = self.config.get('ap.port', 80)
            
            # 构建配置URL
            config_url = f"http://{ap_ip}:{ap_port}"
            
            print(f"✅ 配置URL: {config_url}")
            
            return config_url
            
        except Exception as e:
            print(f"❌ 生成配置二维码失败: {e}")
            return None
    
    def generate_qr_image(self, data, size=200):
        """生成二维码图像（需要uqr库）
        
        Args:
            data: 二维码数据（字符串）
            size: 二维码大小
        
        Returns:
            tuple: (width, height, pixels) 或 None
        """
        if not self._uqr_available:
            print("⚠️  uqr库不可用，无法生成二维码图像")
            return None
        
        try:
            import uqr
            
            # 创建二维码
            qr = uqr.QRCode()
            qr.add_data(data)
            qr.make(fit=True)
            
            # 获取二维码矩阵
            matrix = qr.get_matrix()
            module_count = len(matrix)
            
            # 计算模块大小
            module_size = size // module_count
            
            # 生成像素数据
            pixels = []
            for row in matrix:
                for col in row:
                    # 黑色=0，白色=1
                    color = 0 if col else 1
                    # 扩展到模块大小
                    for _ in range(module_size):
                        pixels.extend([color] * module_size)
            
            width = module_count * module_size
            height = module_count * module_size
            
            print(f"✅ 二维码图像生成成功: {width}x{height}")
            
            return (width, height, pixels)
            
        except Exception as e:
            print(f"❌ 生成二维码图像失败: {e}")
            return None
    
    def render_qr_on_display(self, display, data, x=0, y=0, size=200):
        """在显示屏上渲染二维码
        
        Args:
            display: Display实例
            data: 二维码数据
            x: X坐标
            y: Y坐标
            size: 二维码大小
        
        Returns:
            bool: 渲染是否成功
        """
        try:
            # 生成二维码图像
            qr_image = self.generate_qr_image(data, size)
            
            if qr_image is None:
                return False
            
            width, height, pixels = qr_image
            
            # 在显示屏上绘制
            display.clear(display.COLOR_WHITE)
            
            pixel_index = 0
            for py in range(y, y + height):
                for px in range(x, x + width):
                    if pixel_index < len(pixels):
                        color = display.COLOR_BLACK if pixels[pixel_index] == 0 else display.COLOR_WHITE
                        display._draw_pixel(px, py, color)
                        pixel_index += 1
            
            print(f"✅ 二维码已渲染到显示屏: ({x}, {y})")
            
            return True
            
        except Exception as e:
            print(f"❌ 渲染二维码失败: {e}")
            return False
    
    def is_available(self):
        """检查二维码生成功能是否可用
        
        Returns:
            bool: 是否可用
        """
        return self._uqr_available


# 全局二维码生成器实例
_qr_generator = None


def get_qr_generator(cfg=None):
    """获取全局二维码生成器实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        QRGenerator: 二维码生成器实例
    """
    global _qr_generator
    if _qr_generator is None:
        _qr_generator = QRGenerator(cfg)
    return _qr_generator