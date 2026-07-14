"""
显示模块
控制ST7735 TFT显示屏

引脚配置（根据小链.md）：
- SCL: IO18 (SPI时钟线)
- SDA: IO19 (SPI数据线)
- RES: IO08 (复位控制)
- DC:  IO09 (数据/命令选择)
- CS:  IO10 (片选控制)
- BLK: IO11 (背光控制)
"""

import machine
import time


class Display:
    """ST7735 TFT显示屏类"""

    # SPI引脚定义 - 使用稳定的引脚
    SCL_PIN = 12
    SDA_PIN = 13
    RES_PIN = 8
    DC_PIN = 9
    CS_PIN = 10
    BLK_PIN = 11

    # 屏幕尺寸（横屏）
    WIDTH = 160
    HEIGHT = 128

    # 颜色定义 (RGB565格式)
    COLOR_BLACK = 0x0000
    COLOR_WHITE = 0xFFFF
    COLOR_RED = 0xF800
    COLOR_GREEN = 0x07E0
    COLOR_BLUE = 0x001F
    COLOR_YELLOW = 0xFFE0
    COLOR_CYAN = 0x07FF
    COLOR_MAGENTA = 0xF81F

    def __init__(self, sda=None, scl=None, res=None, dc=None, cs=None, blk=None):
        """
        初始化显示屏

        Args:
            sda: SPI MOSI引脚，默认为19
            scl: SPI SCK引脚，默认为18
            res: 复位引脚，默认为8
            dc: 数据/命令选择引脚，默认为9
            cs: 片选引脚，默认为10
            blk: 背光引脚，默认为11
        """
        self._sda = sda if sda is not None else self.SDA_PIN
        self._scl = scl if scl is not None else self.SCL_PIN
        self._res = res if res is not None else self.RES_PIN
        self._dc = dc if dc is not None else self.DC_PIN
        self._cs = cs if cs is not None else self.CS_PIN
        self._blk = blk if blk is not None else self.BLK_PIN

        self._spi = None
        self._res_pin = None
        self._dc_pin = None
        self._cs_pin = None
        self._blk_pin = None
        self._initialized = False

    def init(self):
        """
        初始化显示屏

        Returns:
            bool: 初始化是否成功
        """
        try:
            # 初始化SPI - 使用 SPI(1)
            self._spi = machine.SPI(
                1,
                baudrate=8000000,
                polarity=0,
                phase=0,
                sck=machine.Pin(self._scl),
                mosi=machine.Pin(self._sda)
            )

            # 初始化控制引脚
            self._res_pin = machine.Pin(self._res, machine.Pin.OUT)
            self._dc_pin = machine.Pin(self._dc, machine.Pin.OUT)
            self._cs_pin = machine.Pin(self._cs, machine.Pin.OUT)
            self._blk_pin = machine.Pin(self._blk, machine.Pin.OUT)

            # 复位显示屏
            self._res_pin.value(0)
            time.sleep_ms(10)
            self._res_pin.value(1)
            time.sleep_ms(10)

            # 启用背光
            self._blk_pin.value(1)

            # 初始化ST7735
            self._init_st7735()

            self._initialized = True
            print("✅ 显示屏初始化成功")
            return True
        except Exception as e:
            print(f"❌ 显示屏初始化失败: {e}")
            return False

    def _init_st7735(self):
        """初始化ST7735寄存器 - 1.8英寸 128x160 屏幕"""
        # 复位后等待更长时间
        time.sleep_ms(150)

        commands = [
            (0x01, b''),  # SWRESET - 软件复位
            (0x11, b''),  # SLPOUT - 退出睡眠模式
            (0xB1, b'\x01\x2C\x2D'),  # FRMCTR1 - 帧率控制
            (0xB2, b'\x01\x2C\x2D'),  # FRMCTR2 - 帧率控制
            (0xB3, b'\x01\x2C\x2D\x01\x2C\x2D'),  # FRMCTR3 - 帧率控制
            (0xB4, b'\x07'),  # INVCTR - 显示反转控制
            (0xC0, b'\xA2\x02\x84'),  # PWCTR1 - 电源控制1
            (0xC1, b'\xC5'),  # PWCTR2 - 电源控制2
            (0xC2, b'\x0A\x00'),  # PWCTR3 - 电源控制3
            (0xC3, b'\x8A\x2A'),  # PWCTR4 - 电源控制4
            (0xC4, b'\x8A\xEE'),  # PWCTR5 - 电源控制5
            (0xC5, b'\x0E'),  # VMCTR1 - VCOM 控制
            (0x20, b''),  # INVOFF - 关闭显示反转
            (0x36, b'\x60'),  # MADCTL - 内存访问控制 (横屏: MV=1, MX=1, MY=0, RGB=1)
            (0x3A, b'\x05'),  # COLMOD - 16位颜色模式
            (0xE0, b'\x02\x1C\x07\x12\x37\x32\x29\x2D\x29\x25\x2B\x39\x00\x01\x03\x01'),  # GAMCTRP1 - 正伽马校正
            (0xE1, b'\x03\x1D\x07\x06\x2E\x2C\x29\x2D\x2E\x2E\x37\x3F\x00\x00\x02\x10'),  # GAMCTRN1 - 负伽马校正
            (0x13, b''),  # NORON - 正常显示模式
            (0x29, b''),  # DISPON - 开启显示
        ]

        for cmd, data in commands:
            self._write_command(cmd, data)
            if cmd in [0x01, 0x11]:
                time.sleep_ms(150)
            else:
                time.sleep_ms(10)

        # 设置窗口偏移 (128x160屏幕)
        self._set_window(0, 0, self.WIDTH - 1, self.HEIGHT - 1)
        time.sleep_ms(10)

        # 清屏为黑色
        self.clear(self.COLOR_BLACK)
        time.sleep_ms(100)

    def _write_command(self, cmd, data=None):
        """写入命令"""
        self._cs_pin.value(0)
        self._dc_pin.value(0)  # 命令模式
        self._spi.write(bytes([cmd]))
        if data:
            self._dc_pin.value(1)  # 数据模式
            self._spi.write(data)
        self._cs_pin.value(1)

    def _write_data(self, data):
        """写入数据"""
        self._cs_pin.value(0)
        self._dc_pin.value(1)  # 数据模式
        self._spi.write(data)
        self._cs_pin.value(1)

    def _set_window(self, x0, y0, x1, y1):
        """设置显示窗口"""
        # ST7735 128x160 尝试无偏移
        self._write_command(0x2A, bytes([0x00, x0, 0x00, x1]))  # CASET - 列地址设置
        self._write_command(0x2B, bytes([0x00, y0, 0x00, y1]))  # RASET - 行地址设置
        self._write_command(0x2C, b'')  # RAMWR - 内存写入

    def clear(self, color=None):
        """
        清屏

        Args:
            color: 颜色，默认为黑色
        """
        if color is None:
            color = self.COLOR_BLACK

        self._set_window(0, 0, self.WIDTH - 1, self.HEIGHT - 1)
        self._cs_pin.value(0)
        self._dc_pin.value(1)

        total_pixels = self.WIDTH * self.HEIGHT
        # 批量写入以提高速度
        buffer = bytes([(color >> 8) & 0xFF, color & 0xFF]) * 64  # 每次写入64个像素
        remaining = total_pixels

        while remaining > 0:
            chunk_size = min(64, remaining)
            self._spi.write(buffer[:chunk_size * 2])
            remaining -= chunk_size

        self._cs_pin.value(1)

    def show_logo(self):
        """显示Logo"""
        self.clear(self.COLOR_BLACK)
        # 简单绘制Logo
        self._draw_text(64, 70, "LinkNote", self.COLOR_WHITE, 2)
        self._draw_text(64, 100, "ESP32-C3", self.COLOR_CYAN, 1)

    def show_welcome(self):
        """显示欢迎信息"""
        self.clear(self.COLOR_BLACK)
        self._draw_text(64, 50, "LinkNote", self.COLOR_CYAN, 2)

    def show_notification(self, message, color=None):
        """
        显示通知消息

        Args:
            message: 消息文本
            color: 颜色，默认为白色
        """
        if color is None:
            color = self.COLOR_WHITE

        self.clear(self.COLOR_BLACK)
        self._draw_text(64, 80, message, color, 1)

    def show_tilt_action(self, action):
        """
        显示倾斜动作

        Args:
            action: 动作描述
        """
        self.clear(self.COLOR_BLACK)
        self._draw_text(64, 70, "动作:", self.COLOR_WHITE, 2)
        self._draw_text(64, 100, action, self.COLOR_YELLOW, 2)

    def update_status(self, wifi_connected, ssid, ip, voice_listening=False, last_update=""):
        """
        更新状态显示

        Args:
            wifi_connected: WiFi是否连接
            ssid: SSID
            ip: IP地址
            voice_listening: 是否在监听语音
            last_update: 最后更新时间
        """
        self.clear(self.COLOR_BLACK)

        # WiFi图标
        if wifi_connected:
            self._draw_wifi_icon(5, 5, True)
        else:
            self._draw_wifi_icon(5, 5, False)

        # WiFi信息
        y = 25
        self._draw_text(64, y, ssid if ssid else "未连接", self.COLOR_WHITE, 1)
        y += 20
        self._draw_text(64, y, ip if ip else "192.168.4.1", self.COLOR_CYAN, 1)

        # 语音状态
        y += 30
        voice_status = "🎤 监听中" if voice_listening else "💤 待机"
        voice_color = self.COLOR_GREEN if voice_listening else self.COLOR_RED
        self._draw_text(64, y, voice_status, voice_color, 1)

        # 最后更新时间
        if last_update:
            y += 20
            self._draw_text(64, y, f"更新: {last_update}", self.COLOR_YELLOW, 0)

    def set_backlight(self, brightness):
        """
        设置背光亮度

        Args:
            brightness: 亮度 (0-255)
        """
        if self._blk_pin:
            # 使用PWM控制亮度
            pwm = machine.PWM(self._blk_pin)
            pwm.freq(1000)
            pwm.duty_u16(int(brightness * 257))

    def _draw_wifi_icon(self, x, y, connected):
        """绘制WiFi图标"""
        color = self.COLOR_GREEN if connected else self.COLOR_RED
        # 简单绘制WiFi图标
        self._draw_pixel(x + 10, y + 15, color)
        self._draw_pixel(x + 5, y + 10, color)
        self._draw_pixel(x + 15, y + 10, color)
        self._draw_pixel(x + 0, y + 5, color)
        self._draw_pixel(x + 20, y + 5, color)

    def _draw_text(self, x, y, text, color, scale=1):
        """
        绘制文本（优先使用font_12.bin字体文件）

        Args:
            x: X坐标
            y: Y坐标
            text: 文本
            color: 颜色
            scale: 缩放比例
        """
        try:
            # 尝试使用font_12.bin字体文件
            try:
                self._draw_text_from_file(x, y, text, color, scale)
                return
            except:
                print("字体文件加载失败，使用备用字体")
                pass

            # 备用8x8像素字体
            font = {
                '0': [0x3C, 0x66, 0x66, 0x66, 0x66, 0x66, 0x66, 0x3C],
                '1': [0x18, 0x38, 0x18, 0x18, 0x18, 0x18, 0x18, 0x7E],
                '2': [0x3C, 0x66, 0x06, 0x0C, 0x30, 0x60, 0x66, 0x7E],
                '3': [0x3C, 0x66, 0x06, 0x1C, 0x06, 0x06, 0x66, 0x3C],
                '4': [0x0C, 0x1C, 0x3C, 0x6C, 0x66, 0x7E, 0x0C, 0x0C],
                '5': [0x7E, 0x60, 0x60, 0x7C, 0x06, 0x06, 0x66, 0x3C],
                '6': [0x1C, 0x30, 0x60, 0x7C, 0x66, 0x66, 0x66, 0x3C],
                '7': [0x7E, 0x06, 0x0C, 0x18, 0x30, 0x30, 0x30, 0x30],
                '8': [0x3C, 0x66, 0x66, 0x3C, 0x66, 0x66, 0x66, 0x3C],
                '9': [0x3C, 0x66, 0x66, 0x66, 0x3E, 0x06, 0x0C, 0x38],
                ':': [0x00, 0x00, 0x18, 0x18, 0x00, 0x18, 0x18, 0x00],
                ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
                'T': [0x7E, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18],
                'I': [0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18],
                'M': [0x7E, 0x66, 0x66, 0x66, 0x66, 0x66, 0x66, 0x66],
                'E': [0x7E, 0x60, 0x60, 0x7C, 0x60, 0x60, 0x60, 0x7E],
                'N': [0x7E, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06, 0x06],
                'o': [0x3C, 0x66, 0x66, 0x66, 0x66, 0x66, 0x66, 0x3C],
                'g': [0x3C, 0x66, 0x66, 0x66, 0x3E, 0x06, 0x06, 0x3C],
                'e': [0x3C, 0x66, 0x66, 0x7E, 0x60, 0x60, 0x60, 0x3C],
                '-': [0x00, 0x00, 0x00, 0x7E, 0x00, 0x00, 0x00, 0x00],
            }

            # 计算文本宽度
            char_width = 8
            text_width = len(text) * char_width * scale

            # 居中显示
            start_x = x - text_width // 2

            # 绘制每个字符
            current_x = start_x
            for char in text:
                char_upper = char.upper()
                if char_upper in font:
                    char_data = font[char_upper]

                    # 绘制8x8字符（8行）
                    for row in range(8):
                        byte_data = char_data[row]
                        for col in range(8):
                            if byte_data & (0x80 >> col):  # 位顺序：MSB在前
                                # 像素点
                                for sx in range(scale):
                                    for sy in range(scale):
                                        px = current_x + col * scale + sx
                                        py = y + row * scale + sy
                                        if 0 <= px < self.WIDTH and 0 <= py < self.HEIGHT:
                                            self._draw_pixel(px, py, color)

                    current_x += char_width * scale

        except Exception as e:
            print(f"文字绘制失败: {e}")

    def _draw_text_from_file(self, x, y, text, color, scale=1):
        """从字体文件绘制文本（支持中文）"""
        try:
            # 读取字体索引文件
            with open('/resources/fonts/font_index.txt', 'r', encoding='utf-8') as f:
                font_index = f.read().strip()

            # 简化实现：这里需要实际的字体解析逻辑
            # 由于复杂度限制，暂时跳过
            raise Exception("字体文件解析未实现")

        except Exception as e:
            raise e

    def _draw_pixel(self, x, y, color):
        """绘制像素"""
        if 0 <= x < self.WIDTH and 0 <= y < self.HEIGHT:
            self._set_window(x, y, x, y)
            self._cs_pin.value(0)
            self._dc_pin.value(1)
            self._spi.write(bytes([(color >> 8) & 0xFF, color & 0xFF]))
            self._cs_pin.value(1)

    def _set_pixel(self, x, y, color):
        """设置像素（简化版本）"""
        self._draw_pixel(x, y, color)

    def _draw_circle(self, cx, cy, radius, color):
        """绘制圆形（使用中点圆算法）"""
        x = 0
        y = radius
        d = 1 - radius

        while x <= y:
            # 绘制8个对称点
            self._draw_pixel(cx + x, cy + y, color)
            self._draw_pixel(cx - x, cy + y, color)
            self._draw_pixel(cx + x, cy - y, color)
            self._draw_pixel(cx - x, cy - y, color)
            self._draw_pixel(cx + y, cy + x, color)
            self._draw_pixel(cx - y, cy + x, color)
            self._draw_pixel(cx + y, cy - x, color)
            self._draw_pixel(cx - y, cy - x, color)

            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1

    def _fill_circle(self, cx, cy, radius, color):
        """填充圆形"""
        for y in range(-radius, radius + 1):
            for x in range(-radius, radius + 1):
                if x * x + y * y <= radius * radius:
                    self._draw_pixel(cx + x, cy + y, color)

    def _draw_line(self, x0, y0, x1, y1, color):
        """绘制直线"""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy

        while True:
            self._draw_pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def _draw_rect(self, x, y, w, h, color):
        """绘制矩形"""
        for i in range(w):
            self._draw_pixel(x + i, y, color)
            self._draw_pixel(x + i, y + h - 1, color)
        for i in range(h):
            self._draw_pixel(x, y + i, color)
            self._draw_pixel(x + w - 1, y + i, color)

    def _fill_rect(self, x, y, w, h, color):
        """填充矩形"""
        for i in range(w):
            for j in range(h):
                self._draw_pixel(x + i, y + j, color)


# 全局显示屏实例
_display = None


def get_display():
    """获取全局显示屏实例"""
    global _display
    if _display is None:
        _display = Display()
    return _display