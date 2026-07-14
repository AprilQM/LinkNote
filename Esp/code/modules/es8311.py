"""
ES8311音频驱动模块
控制ES8311音频编解码器和NS4150B功放
"""

from machine import I2C, Pin
import time

# I2C引脚配置
I2C_SDA = 4
I2C_SCL = 5

# ES8311 I2C地址
ES8311_ADDR = 0x18

# I2S引脚配置
I2S_BCK = 2
I2S_WS = 3
I2S_DI = 6  # 数据输入（录音）
I2S_DO = 7  # 数据输出（播放）

# ES8311 寄存器地址
ES8311_RESET_REG00 = 0x00
ES8311_CLK_MANAGER_REG01 = 0x01
ES8311_CLK_MANAGER_REG02 = 0x02
ES8311_CLK_MANAGER_REG03 = 0x03
ES8311_CLK_MANAGER_REG04 = 0x04
ES8311_CLK_MANAGER_REG05 = 0x05
ES8311_CLK_MANAGER_REG06 = 0x06
ES8311_CLK_MANAGER_REG07 = 0x07
ES8311_CLK_MANAGER_REG08 = 0x08
ES8311_CLK_MANAGER_REG09 = 0x09
ES8311_ADC_REG11 = 0x11
ES8311_ADC_REG12 = 0x12
ES8311_ADC_REG14 = 0x14
ES8311_DAC_REG16 = 0x16
ES8311_DAC_REG17 = 0x17
ES8311_DAC_REG18 = 0x18
ES8311_DAC_REG19 = 0x19
ES8311_DAC_REG20 = 0x20
ES8311_DAC_REG21 = 0x21
ES8311_DAC_REG23 = 0x23
ES8311_SYSTEM_REG43 = 0x43
ES8311_SYSTEM_REG44 = 0x44
ES8311_SYSTEM_REG45 = 0x45
ES8311_SYSTEM_REG47 = 0x47
ES8311_SYSTEM_REG48 = 0x48
ES8311_SYSTEM_REG49 = 0x49
ES8311_SYSTEM_REG51 = 0x51
ES8311_SYSTEM_REG52 = 0x52
ES8311_SYSTEM_REG53 = 0x53
ES8311_GPIO_REG54 = 0x54
ES8311_GPIO_REG55 = 0x55
ES8311_CHIP_REGFD = 0xFD
ES8311_CHIP_REGFE = 0xFE


class ES8311:
    """ES8311音频编解码器类"""
    
    def __init__(self, i2c=None, sda=I2C_SDA, scl=I2C_SCL, addr=ES8311_ADDR):
        """初始化ES8311
        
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
            self.i2c = I2C(0, scl=Pin(scl), sda=Pin(sda), freq=400000)
        else:
            self.i2c = i2c
        self._initialized = False
        self._i2s = None
        self._volume = 70
    
    def init(self):
        """初始化ES8311
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            # 检查设备是否存在
            devices = self.i2c.scan()
            if self.addr not in devices:
                print(f"❌ ES8311 (0x{self.addr:02X}) 未在I2C总线上发现")
                if devices:
                    print(f"已发现设备: {[hex(d) for d in devices]}")
                return False
            
            print(f"✅ ES8311 检测成功 (0x{self.addr:02X})")
            
            # 复位ES8311
            self._write_reg(ES8311_RESET_REG00, 0x3F)
            time.sleep(0.1)
            
            # 配置时钟管理
            self._write_reg(ES8311_CLK_MANAGER_REG01, 0x30)  # 使能主时钟
            self._write_reg(ES8311_CLK_MANAGER_REG02, 0x00)
            self._write_reg(ES8311_CLK_MANAGER_REG03, 0x10)
            self._write_reg(ES8311_CLK_MANAGER_REG04, 0x10)
            self._write_reg(ES8311_CLK_MANAGER_REG05, 0x00)
            self._write_reg(ES8311_CLK_MANAGER_REG06, 0x00)
            self._write_reg(ES8311_CLK_MANAGER_REG07, 0x10)
            self._write_reg(ES8311_CLK_MANAGER_REG08, 0x10)
            self._write_reg(ES8311_CLK_MANAGER_REG09, 0x00)
            
            # 配置系统
            self._write_reg(ES8311_SYSTEM_REG43, 0x00)
            self._write_reg(ES8311_SYSTEM_REG44, 0x00)
            self._write_reg(ES8311_SYSTEM_REG45, 0x00)
            self._write_reg(ES8311_SYSTEM_REG47, 0x20)
            self._write_reg(ES8311_SYSTEM_REG48, 0x00)
            self._write_reg(ES8311_SYSTEM_REG49, 0x00)
            self._write_reg(ES8311_SYSTEM_REG51, 0x00)
            self._write_reg(ES8311_SYSTEM_REG52, 0x00)
            self._write_reg(ES8311_SYSTEM_REG53, 0x08)
            self._write_reg(ES8311_GPIO_REG54, 0x00)
            self._write_reg(ES8311_GPIO_REG55, 0x00)
            
            # 配置ADC（录音）
            self._write_reg(ES8311_ADC_REG11, 0x00)
            self._write_reg(ES8311_ADC_REG12, 0x00)
            self._write_reg(ES8311_ADC_REG14, 0x1A)
            
            # 配置DAC（播放）
            self._write_reg(ES8311_DAC_REG16, 0x18)
            self._write_reg(ES8311_DAC_REG17, 0x3C)
            self._write_reg(ES8311_DAC_REG18, 0x00)
            self._write_reg(ES8311_DAC_REG19, 0x00)
            self._write_reg(ES8311_DAC_REG20, 0x00)
            self._write_reg(ES8311_DAC_REG21, 0x00)
            self._write_reg(ES8311_DAC_REG23, 0x02)
            
            # 设置音量
            self.set_volume(self._volume)
            
            self._initialized = True
            print("✅ ES8311 初始化成功")
            return True
            
        except Exception as e:
            print(f"❌ ES8311 初始化失败: {e}")
            return False
    
    def _write_reg(self, reg, value):
        """写入寄存器"""
        self.i2c.writeto_mem(self.addr, reg, bytes([value]))
    
    def _read_reg(self, reg):
        """读取寄存器"""
        return self.i2c.readfrom_mem(self.addr, reg, 1)[0]
    
    def set_volume(self, volume):
        """设置音量
        
        Args:
            volume: 音量 (0-100)
        """
        if volume < 0:
            volume = 0
        elif volume > 100:
            volume = 100
        
        self._volume = volume
        
        # 转换为ES8311音量值 (0-96)
        es8311_volume = int(volume * 96 / 100)
        
        # 设置DAC音量
        self._write_reg(ES8311_DAC_REG16, es8311_volume)
        self._write_reg(ES8311_DAC_REG17, es8311_volume)
        
        print(f"🔊 音量设置为: {volume}%")
    
    def get_volume(self):
        """获取当前音量
        
        Returns:
            int: 音量 (0-100)
        """
        return self._volume
    
    def enable_dac(self):
        """启用DAC（播放）"""
        try:
            self._write_reg(ES8311_SYSTEM_REG44, 0x30)
            self._write_reg(ES8311_SYSTEM_REG47, 0x20)
            print("✅ DAC已启用")
        except Exception as e:
            print(f"❌ DAC启用失败: {e}")
    
    def disable_dac(self):
        """禁用DAC（播放）"""
        try:
            self._write_reg(ES8311_SYSTEM_REG44, 0x00)
            print("✅ DAC已禁用")
        except Exception as e:
            print(f"❌ DAC禁用失败: {e}")
    
    def enable_adc(self):
        """启用ADC（录音）"""
        try:
            self._write_reg(ES8311_SYSTEM_REG44, 0x00)
            self._write_reg(ES8311_ADC_REG11, 0x01)
            print("✅ ADC已启用")
        except Exception as e:
            print(f"❌ ADC启用失败: {e}")
    
    def disable_adc(self):
        """禁用ADC（录音）"""
        try:
            self._write_reg(ES8311_ADC_REG11, 0x00)
            print("✅ ADC已禁用")
        except Exception as e:
            print(f"❌ ADC禁用失败: {e}")
    
    def mute(self):
        """静音"""
        try:
            self._write_reg(ES8311_DAC_REG16, 0x00)
            self._write_reg(ES8311_DAC_REG17, 0x00)
            print("✅ 已静音")
        except Exception as e:
            print(f"❌ 静音失败: {e}")
    
    def unmute(self):
        """取消静音"""
        try:
            self.set_volume(self._volume)
            print("✅ 已取消静音")
        except Exception as e:
            print(f"❌ 取消静音失败: {e}")
    
    def get_chip_id(self):
        """获取芯片ID
        
        Returns:
            str: 芯片ID
        """
        try:
            reg_fd = self._read_reg(ES8311_CHIP_REGFD)
            reg_fe = self._read_reg(ES8311_CHIP_REGFE)
            return f"0x{reg_fd:02X}{reg_fe:02X}"
        except:
            return "Unknown"


# 全局ES8311实例
_es8311 = None


def get_es8311(sda=I2C_SDA, scl=I2C_SCL, addr=ES8311_ADDR):
    """获取ES8311实例
    
    Args:
        sda: SDA引脚号
        scl: SCL引脚号
        addr: I2C设备地址
    
    Returns:
        ES8311: ES8311实例
    """
    global _es8311
    if _es8311 is None:
        _es8311 = ES8311(sda=sda, scl=scl, addr=addr)
    return _es8311