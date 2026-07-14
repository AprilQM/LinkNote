"""
MPU6050 陀螺仪/加速度计模块
用于ESP32C3智能桌面助手
"""

from machine import I2C, Pin
import time
import math

# I2C引脚配置
I2C_SDA = 4
I2C_SCL = 5

# MPU6050 I2C地址
MPU6050_ADDR = 0x68

# MPU6050 寄存器地址
PWR_MGMT_1 = 0x6B
PWR_MGMT_2 = 0x6C
SMPLRT_DIV = 0x19
CONFIG = 0x1A
GYRO_CONFIG = 0x1B
ACCEL_CONFIG = 0x1C
INT_ENABLE = 0x38
ACCEL_XOUT_H = 0x3B
ACCEL_XOUT_L = 0x3C
ACCEL_YOUT_H = 0x3D
ACCEL_YOUT_L = 0x3E
ACCEL_ZOUT_H = 0x3F
ACCEL_ZOUT_L = 0x40
TEMP_OUT_H = 0x41
TEMP_OUT_L = 0x42
GYRO_XOUT_H = 0x43
GYRO_XOUT_L = 0x44
GYRO_YOUT_H = 0x45
GYRO_YOUT_L = 0x46
GYRO_ZOUT_H = 0x47
GYRO_ZOUT_L = 0x48
WHO_AM_I = 0x75


class MPU6050:
    """MPU6050 传感器驱动类"""
    
    def __init__(self, i2c=None, sda=I2C_SDA, scl=I2C_SCL, addr=MPU6050_ADDR):
        """初始化MPU6050

        Args:
            i2c: I2C实例，如果为None则创建新实例
            sda: SDA引脚号
            scl: SCL引脚号
            addr: I2C设备地址
        """
        self.addr = addr
        self.sda_pin = sda
        self.scl_pin = scl
        if i2c is None:
            # 不使用内部上拉，使用外部上拉电阻
            self.i2c = I2C(0, scl=Pin(scl), sda=Pin(sda), freq=400000)
        else:
            self.i2c = i2c
        self._initialized = False
    
    def init(self):
        """初始化MPU6050传感器
        
        Returns:
            bool: 初始化是否成功
        """
        max_retries = 3
        retry_delay = 0.1
        
        for attempt in range(max_retries):
            try:
                # 每次重试前重新初始化I2C总线
                if attempt > 0:
                    print(f"重试 {attempt + 1}/{max_retries}...")
                    # 重新创建I2C实例，使用较低频率提高稳定性
                    self.i2c = I2C(0, scl=Pin(I2C_SCL), sda=Pin(I2C_SDA), freq=100000)
                    time.sleep(retry_delay)
                
                # 检查设备是否存在
                devices = self.i2c.scan()
                
                if self.addr not in devices:
                    print(f"尝试 {attempt + 1}/{max_retries}: MPU6050 (0x{self.addr:02X}) 未在I2C总线上发现")
                    if devices:
                        print(f"已发现设备: {[hex(d) for d in devices]}")
                    else:
                        print("未发现任何设备")
                    if attempt < max_retries - 1:
                        continue
                    return False
                
                # 读取WHO_AM_I寄存器验证设备
                who_am_i = self._read_byte(WHO_AM_I)
                if who_am_i != 0x68:
                    print(f"错误: WHO_AM_I = 0x{who_am_i:02X} (期望 0x68)")
                    if attempt < max_retries - 1:
                        continue
                    return False
                
                print(f"✅ MPU6050 检测成功 (WHO_AM_I = 0x{who_am_i:02X})")
                
                # 解除睡眠模式
                self._write_byte(PWR_MGMT_1, 0x00)
                time.sleep(0.1)
                
                # 确保设备已唤醒
                power_mgmt = self._read_byte(PWR_MGMT_1)
                if power_mgmt != 0x00:
                    print(f"警告: PWR_MGMT_1 = 0x{power_mgmt:02X}, 重新设置...")
                    self._write_byte(PWR_MGMT_1, 0x00)
                    time.sleep(0.1)
                
                # 设置采样率 (1000Hz / (1 + 9) = 100Hz)
                self._write_byte(SMPLRT_DIV, 0x09)
                
                # 配置数字低通滤波器 (带宽21Hz, 延迟8.8ms)
                self._write_byte(CONFIG, 0x03)
                
                # 配置陀螺仪 (±250度/秒)
                self._write_byte(GYRO_CONFIG, 0x00)
                
                # 配置加速度计 (±2g)
                self._write_byte(ACCEL_CONFIG, 0x00)
                
                # 禁用中断
                self._write_byte(INT_ENABLE, 0x00)
                
                # 验证配置
                config = self._read_byte(CONFIG)
                gyro_config = self._read_byte(GYRO_CONFIG)
                accel_config = self._read_byte(ACCEL_CONFIG)
                print(f"配置验证: CONFIG=0x{config:02X}, GYRO=0x{gyro_config:02X}, ACCEL=0x{accel_config:02X}")
                
                self._initialized = True
                return True
                
            except Exception as e:
                print(f"尝试 {attempt + 1}/{max_retries} 出错: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return False
        
        return False
    
    def _read_byte(self, reg):
        """读取单个字节"""
        return self.i2c.readfrom_mem(self.addr, reg, 1)[0]
    
    def _write_byte(self, reg, value):
        """写入单个字节"""
        self.i2c.writeto_mem(self.addr, reg, bytes([value]))
    
    def _read_word(self, reg):
        """读取16位有符号整数"""
        high = self._read_byte(reg)
        low = self._read_byte(reg + 1)
        value = (high << 8) | low
        if value > 32767:
            value -= 65536
        return value
    
    def read_accelerometer(self):
        """读取加速度计数据
        
        Returns:
            dict: {'ax': x, 'ay': y, 'az': z} 原始值
        """
        if not self._initialized:
            return None
        try:
            return {
                'ax': self._read_word(ACCEL_XOUT_H),
                'ay': self._read_word(ACCEL_YOUT_H),
                'az': self._read_word(ACCEL_ZOUT_H)
            }
        except:
            return None
    
    def read_gyroscope(self):
        """读取陀螺仪数据
        
        Returns:
            dict: {'gx': x, 'gy': y, 'gz': z} 原始值
        """
        if not self._initialized:
            return None
        try:
            return {
                'gx': self._read_word(GYRO_XOUT_H),
                'gy': self._read_word(GYRO_YOUT_H),
                'gz': self._read_word(GYRO_ZOUT_H)
            }
        except:
            return None
    
    def read_temperature(self):
        """读取温度数据
        
        Returns:
            float: 温度值（摄氏度）
        """
        if not self._initialized:
            return None
        try:
            temp_raw = self._read_word(TEMP_OUT_H)
            # 转换公式: (raw / 340) + 36.53
            return (temp_raw / 340.0) + 36.53
        except:
            return None
    
    def read_all(self):
        """读取所有传感器数据
        
        Returns:
            dict: 包含加速度计和陀螺仪数据的字典
        """
        accel = self.read_accelerometer()
        gyro = self.read_gyroscope()
        
        if accel and gyro:
            result = accel.copy()
            result.update(gyro)
            return result
        return None
    
    def get_tilt_angle(self):
        """计算倾斜角度（基于加速度计）
        
        Returns:
            dict: {'pitch': 前后倾斜角度, 'roll': 左右倾斜角度}
        """
        accel = self.read_accelerometer()
        if not accel:
            return None
        
        ax = accel['ax']
        ay = accel['ay']
        az = accel['az']
        
        # 计算倾斜角度（使用反正切函数）
        # Pitch: 前后倾斜
        pitch = math.atan2(ax, math.sqrt(ay**2 + az**2)) * 180.0 / math.pi
        
        # Roll: 左右倾斜
        roll = math.atan2(ay, math.sqrt(ax**2 + az**2)) * 180.0 / math.pi
        
        return {'pitch': pitch, 'roll': roll}
    
    def is_moving(self, threshold=100):
        """检测是否在运动中
        
        Args:
            threshold: 运动检测阈值（默认100）
        
        Returns:
            bool: True表示正在运动，False表示静止
        """
        gyro = self.read_gyroscope()
        if not gyro:
            return False
        
        # 计算陀螺仪的总角速度
        total_gyro = math.sqrt(gyro['gx']**2 + gyro['gy']**2 + gyro['gz']**2)
        
        return total_gyro > threshold
    
    def get_tilt_direction(self, threshold=15):
        """获取倾斜方向（基于左右倾斜）

        Args:
            threshold: 倾斜检测阈值（角度，默认15度）

        Returns:
            int: -1向左, 0中间, 1向右
        """
        tilt = self.get_tilt_angle()
        if not tilt:
            return 0

        roll = tilt['roll']

        if roll > threshold:
            return 1  # 向右
        elif roll < -threshold:
            return -1  # 向左
        else:
            return 0  # 中间


def get_mpu6050(sda=I2C_SDA, scl=I2C_SCL, addr=MPU6050_ADDR):
    """获取MPU6050实例的便捷函数
    
    Args:
        sda: SDA引脚号
        scl: SCL引脚号
        addr: I2C设备地址
    
    Returns:
        MPU6050: MPU6050实例
    """
    return MPU6050(sda=sda, scl=scl, addr=addr)