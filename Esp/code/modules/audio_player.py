"""
音频播放模块
使用I2S播放RAW音频文件
"""

import machine
from . import es8311, config

# I2S引脚配置
I2S_BCK = 2
I2S_WS = 3
I2S_DO = 7  # 数据输出（播放）

# I2S配置
SAMPLE_RATE = 16000  # 采样率
BITS_PER_SAMPLE = 16  # 采样位数
FORMAT = machine.I2S.MONO  # 单声道
BUFFER_LENGTH = 512  # 缓冲区长度

# 音频文件路径
AUDIO_PATH = '/resources/audio/'


class AudioPlayer:
    """音频播放器类"""
    
    def __init__(self, cfg=None):
        """初始化音频播放器
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
        """
        self.config = cfg if cfg else config.get_config()
        self.es8311 = es8311.get_es8311()
        self._i2s = None
        self._playing = False
        self._current_file = None
        self._volume = 70
    
    def init(self):
        """初始化音频播放器
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            # 初始化ES8311
            if not self.es8311.init():
                print("❌ ES8311初始化失败")
                return False
            
            # 初始化I2S
            self._i2s = machine.I2S(
                0,
                sck=machine.Pin(I2S_BCK),
                ws=machine.Pin(I2S_WS),
                sd=machine.Pin(I2S_DO),
                mode=machine.I2S.TX,
                bits=BITS_PER_SAMPLE,
                format=FORMAT,
                rate=SAMPLE_RATE,
                ibuf=BUFFER_LENGTH
            )
            
            # 设置音量
            self._volume = self.config.get('system.volume', 70)
            self.es8311.set_volume(self._volume)
            
            # 启用DAC
            self.es8311.enable_dac()
            
            print("✅ 音频播放器初始化成功")
            return True
            
        except Exception as e:
            print(f"❌ 音频播放器初始化失败: {e}")
            return False
    
    def play(self, filename):
        """播放音频文件
        
        Args:
            filename: 音频文件名（如 'message_alert.raw'）
        
        Returns:
            bool: 播放是否成功
        """
        if self._playing:
            print("⚠️  正在播放中，无法播放新音频")
            return False
        
        try:
            # 构建完整路径
            filepath = f"{AUDIO_PATH}{filename}"
            
            # 检查文件是否存在
            try:
                import os
                if filepath not in os.listdir('/'):
                    print(f"❌ 音频文件不存在: {filepath}")
                    return False
            except:
                pass
            
            print(f"🔊 正在播放: {filename}")
            
            # 打开文件
            with open(filepath, 'rb') as f:
                self._playing = True
                self._current_file = filename
                
                # 读取并播放数据
                while self._playing:
                    data = f.read(BUFFER_LENGTH)
                    if not data:
                        break
                    self._i2s.write(data)
            
            self._playing = False
            self._current_file = None
            
            print(f"✅ 播放完成: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ 播放失败: {e}")
            self._playing = False
            self._current_file = None
            return False
    
    def stop(self):
        """停止播放"""
        if self._playing:
            self._playing = False
            self._current_file = None
            print("⏹️  播放已停止")
    
    def is_playing(self):
        """检查是否正在播放
        
        Returns:
            bool: 是否正在播放
        """
        return self._playing
    
    def get_current_file(self):
        """获取当前播放的文件
        
        Returns:
            str: 文件名，未播放返回None
        """
        return self._current_file
    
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
        self.es8311.set_volume(volume)
        
        # 保存到配置
        self.config.set('system.volume', volume)
    
    def get_volume(self):
        """获取当前音量
        
        Returns:
            int: 音量 (0-100)
        """
        return self._volume
    
    def mute(self):
        """静音"""
        self.es8311.mute()
        print("🔇 已静音")
    
    def unmute(self):
        """取消静音"""
        self.es8311.unmute()
        print("🔊 已取消静音")
    
    def play_message_alert(self):
        """播放新消息提示音
        
        Returns:
            bool: 播放是否成功
        """
        return self.play('message_alert.raw')
    
    def play_wake_success(self):
        """播放唤醒成功音效
        
        Returns:
            bool: 播放是否成功
        """
        return self.play('wake_success.raw')
    
    def play_command_success(self):
        """播放命令成功音效
        
        Returns:
            bool: 播放是否成功
        """
        return self.play('command_success.raw')
    
    def play_command_error(self):
        """播放命令失败音效
        
        Returns:
            bool: 播放是否成功
        """
        return self.play('command_error.raw')
    
    def deinit(self):
        """释放资源"""
        try:
            if self._i2s:
                self._i2s.deinit()
            if self.es8311:
                self.es8311.disable_dac()
            print("✅ 音频播放器已释放资源")
        except Exception as e:
            print(f"❌ 释放资源失败: {e}")


# 全局音频播放器实例
_audio_player = None


def get_audio_player(cfg=None):
    """获取全局音频播放器实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        AudioPlayer: 音频播放器实例
    """
    global _audio_player
    if _audio_player is None:
        _audio_player = AudioPlayer(cfg)
    return _audio_player