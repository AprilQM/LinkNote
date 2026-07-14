"""
手势控制模块
使用MPU6050检测手势并触发界面切换
"""

import time
from . import mpu6050, config


class GestureController:
    """手势控制器类"""
    
    def __init__(self, cfg=None, threshold=15, debounce=2500):
        """初始化手势控制器

        Args:
            cfg: 配置实例，如果为None则使用全局配置
            threshold: 倾斜检测阈值（角度，默认15度）
            debounce: 防抖时间（毫秒，默认2.5秒）
        """
        self.config = cfg if cfg else config.get_config()
        self.mpu6050 = mpu6050.get_mpu6050()
        self.threshold = threshold
        self.debounce = debounce
        self._running = False
        self._last_direction = 0  # -1: 左, 0: 中, 1: 右
        self._last_time = 0
        self._on_left_tilt = None
        self._on_right_tilt = None
        self._stable_count = 0
        self._stable_threshold = 3  # 需要连续3次检测才触发
    
    def init(self):
        """初始化手势控制器
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            # 初始化MPU6050
            if not self.mpu6050.init():
                print("❌ MPU6050初始化失败")
                return False
            
            print("✅ 手势控制器初始化成功")
            return True
            
        except Exception as e:
            print(f"❌ 手势控制器初始化失败: {e}")
            return False
    
    def start(self):
        """启动手势检测"""
        if self._running:
            print("⚠️  手势检测已在运行")
            return
        
        self._running = True
        print("👋 手势检测已启动")
    
    def stop(self):
        """停止手势检测"""
        self._running = False
        print("👋 手势检测已停止")
    
    def set_threshold(self, threshold):
        """设置倾斜检测阈值
        
        Args:
            threshold: 倾斜检测阈值（角度）
        """
        self.threshold = threshold
        print(f"✅ 倾斜阈值设置为: {threshold}度")
    
    def set_debounce(self, debounce):
        """设置防抖时间
        
        Args:
            debounce: 防抖时间（毫秒）
        """
        self.debounce = debounce
        print(f"✅ 防抖时间设置为: {debounce}ms")
    
    def set_left_tilt_callback(self, callback):
        """设置左倾回调函数
        
        Args:
            callback: 回调函数
        """
        self._on_left_tilt = callback
    
    def set_right_tilt_callback(self, callback):
        """设置右倾回调函数
        
        Args:
            callback: 回调函数
        """
        self._on_right_tilt = callback
    
    def detect(self):
        """检测手势（单次检测）

        Returns:
            int: -1: 前翻, 0: 无动作, 1: 后翻
        """
        try:
            # 获取倾斜方向
            direction = self.mpu6050.get_tilt_direction(self.threshold)

            # 当前时间
            current_time = time.ticks_ms()

            # 检查防抖
            if direction == 0:
                # 回到中间，重置所有状态
                self._stable_count = 0
                self._last_time = 0
                self._last_direction = 0
                return 0

            # 检查是否与上次方向相同
            if direction == self._last_direction:
                self._stable_count += 1
            else:
                # 方向改变，立即触发第一次翻页
                self._stable_count = 1
                self._last_direction = direction
                self._last_time = current_time

                # 立即触发翻页
                if direction == -1 and self._on_left_tilt:
                    self._on_left_tilt()
                    print(f"⬆️ 向前翻")
                elif direction == 1 and self._on_right_tilt:
                    self._on_right_tilt()
                    print(f"⬇️ 向后翻")
                return direction

            # 检查稳定计数（需要连续检测到倾斜）
            if self._stable_count >= self._stable_threshold:
                # 检查间隔时间是否超过debounce时间
                elapsed = time.ticks_diff(current_time, self._last_time)
                if elapsed >= self.debounce:
                    # 触发翻页
                    self._last_time = current_time

                    # 调用回调函数
                    if direction == -1 and self._on_left_tilt:
                        self._on_left_tilt()
                        print(f"⬅️ 向左翻")
                    elif direction == 1 and self._on_right_tilt:
                        self._on_right_tilt()
                        print(f"➡️ 向右翻")

                    return direction

            return 0

        except Exception as e:
            print(f"⚠️  手势检测错误: {e}")
            return 0
    
    def detect_loop(self):
        """手势检测循环"""
        while self._running:
            try:
                # 检测手势
                self.detect()
                
                # 短暂延迟
                time.sleep_ms(50)
                
            except Exception as e:
                print(f"⚠️  检测循环错误: {e}")
                time.sleep_ms(100)
    
    def get_current_direction(self):
        """获取当前倾斜方向
        
        Returns:
            int: -1: 左, 0: 中, 1: 右
        """
        try:
            return self.mpu6050.get_tilt_direction(self.threshold)
        except:
            return 0
    
    def get_tilt_angle(self):
        """获取当前倾斜角度
        
        Returns:
            dict: {'pitch': 前后倾斜角度, 'roll': 左右倾斜角度}
        """
        try:
            return self.mpu6050.get_tilt_angle()
        except:
            return {'pitch': 0, 'roll': 0}
    
    def is_running(self):
        """检查是否正在运行
        
        Returns:
            bool: 是否正在运行
        """
        return self._running
    
    def get_status(self):
        """获取控制器状态
        
        Returns:
            dict: 状态信息
        """
        tilt = self.get_tilt_angle()
        direction = self.get_current_direction()
        
        return {
            'running': self._running,
            'threshold': self.threshold,
            'debounce': self.debounce,
            'direction': direction,
            'pitch': tilt.get('pitch', 0),
            'roll': tilt.get('roll', 0)
        }


# 全局手势控制器实例
_gesture_controller = None


def get_gesture_controller(cfg=None):
    """获取全局手势控制器实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        GestureController: 手势控制器实例
    """
    global _gesture_controller
    if _gesture_controller is None:
        _gesture_controller = GestureController(cfg)
    return _gesture_controller