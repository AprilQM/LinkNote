"""
显示管理模块
管理3个界面的显示和切换
"""

import time
from . import display, ntp_client, message_poller, qr_generator, config


# 界面类型
SCREEN_QRCODE = 0  # 二维码配置界面
SCREEN_TIME = 1    # 时间显示界面
SCREEN_MESSAGE = 2  # 消息列表界面


class DisplayManager:
    """显示管理器类"""
    
    def __init__(self, cfg=None, config_mode=False):
        """初始化显示管理器

        Args:
            cfg: 配置实例，如果为None则使用全局配置
            config_mode: 是否为配置模式（配置模式下不初始化手势控制器）
        """
        self.config = cfg if cfg else config.get_config()
        self.config_mode = config_mode
        self.display = display.get_display()
        self.ntp_client = ntp_client.get_ntp_client(cfg)
        self.message_poller = message_poller.get_message_poller(cfg)
        self.qr_generator = qr_generator.get_qr_generator(cfg)

        # 三个界面从左到右：二维码(0)、时间(1)、消息列表(2)
        # 默认显示时间界面
        self._current_screen = SCREEN_TIME
        self._screen_count = 3
        self._messages = []
        self._animation_enabled = True
        self.gesture_controller = None
        self._last_time_str = ""  # 添加时间缓存
        self._last_hour = -1  # 添加小时缓存，用于判断天空颜色
    
    def init(self):
        """初始化显示管理器

        Returns:
            bool: 初始化是否成功
        """
        try:
            # 初始化显示屏
            if not self.display.init():
                print("❌ 显示屏初始化失败")
                return False

            # 设置背光
            backlight = self.config.get('system.backlight', 200)
            self.display.set_backlight(backlight)

            # 只在正常模式下初始化手势控制器
            if not self.config_mode:
                from . import gesture_controller
                self.gesture_controller = gesture_controller.get_gesture_controller(self.config)
                if self.gesture_controller.init():
                    # 设置回调函数
                    # 向左倾斜：切换到上一个界面（二维码 ← 时间 ← 消息列表）
                    self.gesture_controller.set_left_tilt_callback(lambda: self.prev_screen())
                    # 向右倾斜：切换到下一个界面（二维码 → 时间 → 消息列表）
                    self.gesture_controller.set_right_tilt_callback(lambda: self.next_screen())
                    # 启动手势检测
                    self.gesture_controller.start()
                    print("✅ 手势控制器已启动，可使用手势切换界面")
                else:
                    print("⚠️  手势控制器初始化失败，手势切换功能不可用")
            else:
                print("⚠️  配置模式：手势控制器已禁用")

            # 显示欢迎界面
            self.show_welcome()
            time.sleep(1)

            # 显示默认界面（时间界面）
            self.show_time_screen()

            print("✅ 显示管理器初始化成功")
            return True

        except Exception as e:
            print(f"❌ 显示管理器初始化失败: {e}")
            return False
    
    def show_welcome(self):
        """显示欢迎界面"""
        try:
            self.display.show_welcome()
        except Exception as e:
            print(f"❌ 显示欢迎界面失败: {e}")

    def _get_sky_color(self, hour):
        """根据小时数获取天空颜色
        
        Args:
            hour: 0-23的小时数
            
        Returns:
            int: RGB565颜色值
        """
        # 默认夜间颜色（深蓝黑色）
        color = 0x00034d  # 深蓝色 RGB565
        
        # 黎明/黄昏 (5-6点, 18-19点) - 橙色
        if 5 <= hour < 7:
            color = 0xc73c00  # 橙红色 RGB565
        elif 18 <= hour < 20:
            color = 0xc73c00  # 橙红色 RGB565
        # 白天 (7-17点) - 天蓝色
        elif 7 <= hour < 18:
            color = 0xa0f7fd  # 天蓝色 RGB565
        # 夜晚 (0-4点, 20-23点) - 深蓝色
        else:
            color = 0x00034d  # 深蓝色 RGB565
            
        return color

    def _draw_moon(self, x, y, radius):
        """绘制月亮
        
        Args:
            x: 圆心x坐标
            y: 圆心y坐标
            radius: 半径
        """
        # 使用简单的方式绘制新月形状
        # 先画圆
        self.display._draw_circle(x, y, radius, self.display.COLOR_WHITE)
        # 再在旁边画一个稍大的圆覆盖
        self.display._draw_circle(x + radius // 2, y - radius // 3, radius, 0x00034d)
    
    def _draw_star(self, x, y, size):
        """绘制星星
        
        Args:
            x: x坐标
            y: y坐标
            size: 大小
        """
        # 使用十字形绘制星星
        for i in range(-size, size + 1):
            self.display._set_pixel(x + i, y, self.display.COLOR_WHITE)
        for i in range(-size, size + 1):
            self.display._set_pixel(x, y + i, self.display.COLOR_WHITE)
    
    def _draw_sun(self, x, y, radius, color):
        """绘制太阳
        
        Args:
            x: 圆心x坐标
            y: 圆心y坐标
            radius: 半径
            color: 颜色
        """
        # 画圆形太阳
        self.display._draw_circle(x, y, radius, color)
        # 画光线（简单射线）
        for angle in range(0, 360, 45):
            import math
            rad = math.radians(angle)
            end_x = x + int(math.cos(rad) * (radius + 5))
            end_y = y + int(math.sin(rad) * (radius + 5))
            self.display._draw_line(x, y, end_x, end_y, color)
    
    def _draw_half_sun(self, x, y, radius, color):
        """绘制半轮太阳
        
        Args:
            x: 圆心x坐标
            y: 圆心y坐标
            radius: 半径
            color: 颜色
        """
        # 画圆形太阳
        self.display._draw_circle(x, y, radius, color)
        # 用背景色覆盖上半部分
        for py in range(y - radius, y):
            self.display._draw_line(x - radius, py, x + radius, py, 0xc73c00)
    
    def _draw_cloud(self, x, y, width, height):
        """绘制云朵
        
        Args:
            x: 左上角x坐标
            y: 左上角y坐标
            width: 宽度
            height: 高度
        """
        # 使用多个圆形组成云朵
        cloud_color = self.display.COLOR_WHITE
        # 中心圆形
        self.display._draw_circle(x + width // 2, y + height // 2, height // 2, cloud_color)
        # 左边圆形
        self.display._draw_circle(x + width // 4, y + height // 2 + height // 4, height // 3, cloud_color)
        # 右边圆形
        self.display._draw_circle(x + 3 * width // 4, y + height // 2 + height // 4, height // 3, cloud_color)
    
    def show_qrcode_screen(self):
        """显示二维码配置界面"""
        try:
            print("📱 显示二维码配置界面")

            # 清屏
            self.display.clear(self.display.COLOR_WHITE)

            # 使用分块读取和写入来减少内存使用
            try:
                print("正在读取二维码文件...")
                width, height = 120, 120

                # 居中显示
                x = (self.display.WIDTH - width) // 2
                y = (self.display.HEIGHT - height) // 2
                print(f"显示位置: ({x}, {y}), 大小: {width}x{height}")

                # 设置显示窗口
                self.display._set_window(x, y, x + width - 1, y + height - 1)
                self.display._cs_pin.value(0)
                self.display._dc_pin.value(1)  # 数据模式

                # 分块读取文件并写入显示屏
                chunk_size = 512  # 每次读取512字节
                bytes_read = 0
                expected_size = width * height * 2

                with open('/resources/config_qr.rgb565', 'rb') as f:
                    while bytes_read < expected_size:
                        chunk = f.read(chunk_size)
                        if not chunk:
                            break
                        self.display._spi.write(chunk)
                        bytes_read += len(chunk)

                self.display._cs_pin.value(1)
                import time
                time.sleep_ms(50)
                print(f"二维码绘制完成，共读取 {bytes_read} 字节")

                # 显示提示文字
                self.display._draw_text(80, 8, "扫描配置", self.display.COLOR_BLACK, 1)
                self.display._draw_text(80, 118, "192.168.4.1", self.display.COLOR_BLACK, 0)

                # 显示WiFi连接提示
                self.display._draw_text(80, 145, "连接【小链】WiFi", self.display.COLOR_RED, 0)

            except Exception as e:
                print(f"❌ 读取二维码图片失败: {e}")
                import sys
                sys.print_exception(e)
                self.display.clear(self.display.COLOR_WHITE)
                self.display._draw_text(80, 64, "QR Error", self.display.COLOR_RED, 1)

            self._current_screen = SCREEN_QRCODE

        except Exception as e:
            print(f"❌ 显示二维码界面失败: {e}")
    
    def show_time_screen(self):
        """显示时间界面"""
        try:
            print("🕐 显示时间界面")

            # 获取当前时间
            time_str = self.ntp_client.get_time()
            print(f"获取到的时间: '{time_str}'")

            # 解析小时数
            hour = 12  # 默认中午
            if time_str and ':' in time_str:
                try:
                    hour_str = time_str.split(':')[0]
                    hour = int(hour_str)
                except:
                    pass

            # 根据时间获取天空颜色
            sky_color = self._get_sky_color(hour)
            print(f"天空颜色 (小时{hour}): 0x{sky_color:04X}")

            # 直接用天空颜色清屏（不先清成黑色）
            self.display.clear(sky_color)

            # 根据时间段绘制天体元素
            # 0-4点：带有月亮和星星
            if 0 <= hour < 5:
                # 绘制月亮
                self._draw_moon(140, 20, 8)
                # 绘制星星
                stars = [(20, 15), (40, 25), (60, 10), (100, 20), (130, 40)]
                for sx, sy in stars:
                    self._draw_star(sx, sy, 1)
            
            # 5-6点：带有右上角红日
            elif 5 <= hour < 7:
                self._draw_sun(145, 15, 10, 0xffff00)
            
            # 7-17点：带有白云
            elif 7 <= hour < 18:
                self._draw_cloud(10, 10, 30, 15)
                self._draw_cloud(100, 15, 40, 18)
                self._draw_cloud(50, 25, 35, 16)
            
            # 18-19点：半轮红日
            elif 18 <= hour < 20:
                self._draw_half_sun(145, 25, 10, 0xffff00)
            
            # 20-23点：只有星星
            elif 20 <= hour < 24:
                stars = [(20, 15), (40, 25), (60, 10), (80, 20), (100, 15), (120, 25), (140, 10)]
                for sx, sy in stars:
                    self._draw_star(sx, sy, 1)

            # 如果时间获取失败，显示默认时间
            if not time_str:
                time_str = "12:00"
                print("⚠️  时间获取失败，使用默认时间")

            # 去掉秒，只显示时:分
            if ':' in time_str:
                time_str = time_str.split(':')[:2]
                time_str = ':'.join(time_str)

            # 根据背景色选择合适的文字颜色
            if sky_color == 0x00034d:  # 深蓝色背景
                text_color = self.display.COLOR_WHITE
            else:
                text_color = self.display.COLOR_BLACK

            # 显示时间（更大更清晰）
            self.display._draw_text(80, 50, time_str, text_color, 3)

            # 显示最新消息摘要
            if self._messages:
                latest_msg = self._messages[0]
                msg_text = latest_msg.get('content', 'No Msg')
                # 截断过长的消息
                if len(msg_text) > 20:
                    msg_text = msg_text[:20] + '...'
                self.display._draw_text(80, 100, msg_text, self.display.COLOR_CYAN, 0)

            self._current_screen = SCREEN_TIME

        except Exception as e:
            print(f"❌ 显示时间界面失败: {e}")
            import sys
            sys.print_exception(e)
    
    def show_message_screen(self):
        """显示消息列表界面"""
        try:
            print("📨 显示消息列表界面")

            # 清屏
            self.display.clear(self.display.COLOR_BLACK)

            # 显示标题
            self.display._draw_text(80, 5, "MSG", self.display.COLOR_CYAN, 1)

            # 显示消息
            y = 20
            for i, msg in enumerate(self._messages[:3]):  # 最多显示3条消息
                msg_title = msg.get('title', '')
                msg_content = msg.get('content', '')
                priority = msg.get('priority', 0)

                # 根据优先级选择颜色
                if priority == 1:
                    color = self.display.COLOR_RED  # 高优先级
                else:
                    color = self.display.COLOR_WHITE  # 普通优先级

                # 显示消息标题（第一行）
                if msg_title:
                    title_display = msg_title
                    if len(title_display) > 18:
                        title_display = title_display[:18] + '..'
                    self.display._draw_text(80, y, title_display, color, 0)
                    y += 12

                # 显示消息内容（第二行）
                # 移除HTML标签
                msg_content = msg_content.replace('<br>', ' ').replace('<jump', '').replace('</jump>', '')
                if len(msg_content) > 18:
                    msg_content = msg_content[:18] + '..'
                self.display._draw_text(80, y, msg_content, self.display.COLOR_GRAY, 0)
                y += 18

            # 显示消息数量
            count = len(self._messages)
            self.display._draw_text(150, 120, f"{count}", self.display.COLOR_YELLOW, 0)

            self._current_screen = SCREEN_MESSAGE

        except Exception as e:
            print(f"❌ 显示消息界面失败: {e}")
    
    def next_screen(self):
        """切换到下一个界面（到底停止）"""
        if self._current_screen < self._screen_count - 1:
            self._current_screen += 1
            self.update_display()

    def prev_screen(self):
        """切换到上一个界面（到头停止）"""
        if self._current_screen > 0:
            self._current_screen -= 1
            self.update_display()
    
    def update_display(self):
        """更新显示"""
        if self._current_screen == SCREEN_QRCODE:
            self.show_qrcode_screen()
        elif self._current_screen == SCREEN_TIME:
            self.show_time_screen()
        elif self._current_screen == SCREEN_MESSAGE:
            self.show_message_screen()
    
    def set_messages(self, messages):
        """设置消息列表
        
        Args:
            messages: 消息列表
        """
        self._messages = messages
        
        # 如果当前是消息界面，更新显示
        if self._current_screen == SCREEN_MESSAGE:
            self.show_message_screen()
    
    def add_message(self, message):
        """添加消息
        
        Args:
            message: 消息对象
        """
        self._messages.insert(0, message)
        
        # 如果当前是消息界面，更新显示
        if self._current_screen == SCREEN_MESSAGE:
            self.show_message_screen()
    
    def update_time(self):
        """更新时间显示（只在时间改变时刷新）"""
        if self._current_screen == SCREEN_TIME:
            # 获取当前时间
            time_str = self.ntp_client.get_time()
            
            # 解析小时数，用于判断天空颜色变化
            hour = 12  # 默认中午
            if time_str and ':' in time_str:
                try:
                    hour_str = time_str.split(':')[0]
                    hour = int(hour_str)
                except:
                    pass
            
            # 只显示时:分
            if time_str and ':' in time_str:
                time_str = time_str.split(':')[:2]
                time_str = ':'.join(time_str)
            
            # 只有时间改变或小时改变（天空颜色变化）时才刷新
            if time_str and (time_str != self._last_time_str or hour != self._last_hour):
                self._last_time_str = time_str
                self._last_hour = hour
                print(f"⏰ 时间更新: {time_str} (小时: {hour})")
                self.show_time_screen()
    
    def get_current_screen(self):
        """获取当前界面
        
        Returns:
            int: 界面类型
        """
        return self._current_screen
    
    def set_animation(self, enabled):
        """设置动画效果
        
        Args:
            enabled: 是否启用动画
        """
        self._animation_enabled = enabled
    
    def set_backlight(self, brightness):
        """设置背光亮度
        
        Args:
            brightness: 亮度 (0-255)
        """
        self.display.set_backlight(brightness)
        self.config.set('system.backlight', brightness)
    
    def get_status(self):
        """获取显示管理器状态
        
        Returns:
            dict: 状态信息
        """
        return {
            'current_screen': self._current_screen,
            'screen_count': self._screen_count,
            'message_count': len(self._messages),
            'animation': self._animation_enabled
        }


# 全局显示管理器实例
_display_manager = None


def get_display_manager(cfg=None, config_mode=False):
        """获取全局显示管理器实例

        Args:
            cfg: 配置实例
            config_mode: 是否为配置模式

        Returns:
            DisplayManager: 显示管理器实例
        """
        global _display_manager
        if _display_manager is None:
            _display_manager = DisplayManager(cfg, config_mode)
        return _display_manager