# 音频资源说明

## 已生成的音频文件

### WAV格式（用于调试和预览）

| 文件名 | 时长 | 用途 | 说明 |
|--------|------|------|------|
| message_alert.wav | 0.15s | 新消息提示 | 880Hz正弦波"叮"声 |
| wake_success.wav | 0.30s | 唤醒成功 | 从440Hz上升到880Hz |
| command_success.wav | 0.25s | 命令成功 | 双声"叮-叮" |
| command_error.wav | 0.30s | 命令失败 | 200Hz低沉方波 |

### RAW格式（用于ESP32C3播放）

| 文件名 | 大小 | 时长 | 用途 |
|--------|------|------|------|
| message_alert.raw | 4800 bytes | 0.15s | 新消息提示 |
| wake_success.raw | 9600 bytes | 0.30s | 唤醒成功 |
| command_success.raw | 8000 bytes | 0.25s | 命令成功 |
| command_error.raw | 9600 bytes | 0.30s | 命令失败 |

## 音频参数

- **采样率**: 16000 Hz
- **声道**: 单声道
- **位深**: 16位
- **格式**: 原始PCM（小端序）

## 使用方法

### 在ESP32C3上播放

```python
from machine import I2S
import struct

def play_raw_audio(filename):
    """播放RAW音频文件"""
    # 初始化I2S
    i2s = I2S(
        0,
        sck=Pin(2),      # BCK
        ws=Pin(3),       # WS
        sd=Pin(7),       # DO
        mode=I2S.TX,
        bits=16,
        format=I2S.STEREO,
        rate=16000,
        ibuf=4000
    )

    # 读取音频文件
    with open(filename, 'rb') as f:
        audio_data = f.read()

    # 播放音频
    i2s.write(audio_data)

    # 停止I2S
    i2s.deinit()
```

### 上传到ESP32C3

```bash
# 使用ampy上传
ampy --port COM9 --baud 115200 put message_alert.raw
ampy --port COM9 --baud 115200 put wake_success.raw
ampy --port COM9 --baud 115200 put command_success.raw
ampy --port COM9 --baud 115200 put command_error.raw
```

## 存储空间占用

- 总RAW文件大小：约32KB
- ESP32C3可用存储空间：约1.5MB
- 存储占用率：约2%

## 语音唤醒方案

由于ESP32C3的计算能力有限，建议采用以下方案之一：

### 方案1：云端语音识别（推荐）
- 使用ESP32C3录音，通过网络发送到云端API
- 云端识别唤醒词和命令
- 优点：识别准确率高，无需本地模型
- 缺点：需要网络连接

### 方案2：简化唤醒词检测
- 使用简单的音频能量阈值检测
- 检测到声音后发送到云端识别
- 优点：节省带宽
- 缺点：容易误触发

### 方案3：轻量级唤醒词模型
- 使用TinyML框架（如TensorFlow Lite Micro）
- 需要训练"小链小链"的唤醒词模型
- 优点：本地运行，无需网络
- 缺点：需要模型训练和优化

## 其他资源

### 图片资源（可选）
- Logo图标：需要PNG格式，建议64x64或128x128像素
- 可使用在线工具生成或使用现有logo

### 测试配置
- 测试服务器：需要提供IP和端口
- 测试账号：需要提供用户名和密码

## 下一步

1. 将RAW音频文件上传到ESP32C3
2. 实现I2S音频播放功能
3. 选择语音唤醒方案
4. 准备测试用的服务器配置