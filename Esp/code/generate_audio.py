"""
生成ESP32C3所需的各种提示音频文件（优化版 - 更柔和自然）
"""

import wave
import struct
import math
import os
import subprocess

# 音频参数（ESP32C3推荐）
SAMPLE_RATE = 16000  # 16kHz采样率
CHANNELS = 1         # 单声道
BIT_DEPTH = 16       # 16位

def generate_chord(frequencies, duration, volume=0.5, envelope='bell'):
    """
    生成和弦（多个频率叠加）

    Args:
        frequencies: 频率列表（Hz）
        duration: 持续时间（秒）
        volume: 音量（0.0-1.0）
        envelope: 包络类型 ('bell', 'piano', 'pluck')
    """
    num_samples = int(SAMPLE_RATE * duration)
    samples = []

    for i in range(num_samples):
        t = i / SAMPLE_RATE

        # 计算包络
        if envelope == 'bell':
            # 铃声包络：快速上升，缓慢衰减
            attack = 0.01
            decay = duration * 0.7
            if t < attack:
                envelope_val = t / attack
            else:
                envelope_val = math.exp(-(t - attack) / decay)
        elif envelope == 'piano':
            # 钢琴包络：非常快速的上升，中等衰减
            attack = 0.005
            decay = duration * 0.4
            if t < attack:
                envelope_val = t / attack
            else:
                envelope_val = math.exp(-(t - attack) / decay)
        elif envelope == 'pluck':
            # 拨弦包络：快速上升，快速衰减
            attack = 0.002
            decay = duration * 0.3
            if t < attack:
                envelope_val = t / attack
            else:
                envelope_val = math.exp(-(t - attack) / decay)
        else:
            envelope_val = 1.0

        # 叠加多个频率（和弦）
        sample = 0
        for freq in frequencies:
            # 使用正弦波但添加轻微的泛音让声音更丰富
            fundamental = math.sin(2 * math.pi * freq * t)
            harmonic2 = 0.3 * math.sin(2 * math.pi * freq * 2 * t)  # 二次泛音
            harmonic3 = 0.15 * math.sin(2 * math.pi * freq * 3 * t)  # 三次泛音
            sample += fundamental + harmonic2 + harmonic3

        # 归一化并应用包络和音量
        sample = sample / len(frequencies) * envelope_val * volume

        samples.append(int(sample * 32767))

    return samples

def generate_message_alert():
    """
    生成新消息提示音（柔和的"叮咚"声）
    使用C大调和弦，温和的上升音调
    """
    # 先响C5，再响G5
    duration = 0.15
    samples = []

    # 第一声：C5 (523.25Hz) 和 E5 (659.25Hz) 的大三和弦
    chord1 = generate_chord([523.25, 659.25], duration * 0.5, volume=0.4, envelope='bell')
    samples.extend(chord1)

    # 短暂静音
    silence = [0] * int(SAMPLE_RATE * 0.05)
    samples.extend(silence)

    # 第二声：G5 (783.99Hz) 和 B5 (987.77Hz) 的大三和弦
    chord2 = generate_chord([783.99, 987.77], duration * 0.5, volume=0.35, envelope='bell')
    samples.extend(chord2)

    save_wav('message_alert.wav', samples)

def generate_wake_success():
    """
    生成唤醒成功音效（优雅的上升旋律）
    使用五声音阶，听起来更像"唤醒"的感觉
    """
    duration = 0.4
    samples = []

    # 五声音阶上升：C5 -> D5 -> E5 -> G5 -> A5
    notes = [
        (523.25, 0.08),  # C5
        (587.33, 0.08),  # D5
        (659.25, 0.08),  # E5
        (783.99, 0.08),  # G5
        (880.00, 0.08),  # A5
    ]

    for freq, note_duration in notes:
        # 每个音符使用柔和的包络
        note_samples = generate_chord([freq], note_duration, volume=0.3, envelope='bell')
        samples.extend(note_samples)

    save_wav('wake_success.wav', samples)

def generate_command_success():
    """
    生成命令执行成功音（清脆的"双响"）
    使用明亮的和弦，给人成功的感觉
    """
    duration = 0.25
    samples = []

    # 第一声：明亮的C大调和弦
    chord1 = generate_chord([523.25, 659.25, 783.99], duration * 0.4, volume=0.35, envelope='piano')
    samples.extend(chord1)

    # 短暂静音
    silence = [0] * int(SAMPLE_RATE * 0.06)
    samples.extend(silence)

    # 第二声：更高的和弦（八度）
    chord2 = generate_chord([1046.50, 1318.51, 1567.98], duration * 0.4, volume=0.3, envelope='piano')
    samples.extend(chord2)

    save_wav('command_success.wav', samples)

def generate_command_error():
    """
    生成命令执行失败音（温和的"嗡"声）
    使用低频和弦，听起来不像错误提示，更像"请重试"
    """
    duration = 0.35
    samples = []

    # 低频小三和弦，给人温和提醒的感觉
    chord = generate_chord([220.00, 261.63, 329.63], duration, volume=0.3, envelope='bell')
    samples.extend(chord)

    save_wav('command_error.wav', samples)

def save_wav(filename, samples):
    """保存为WAV文件"""
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(CHANNELS)
        wav_file.setsampwidth(BIT_DEPTH // 8)
        wav_file.setframerate(SAMPLE_RATE)

        # 转换为字节
        data = struct.pack(f'<{len(samples)}h', *samples)
        wav_file.writeframes(data)

    print(f"✅ 生成: {filename} ({len(samples)} samples, {len(samples)/SAMPLE_RATE:.2f}s")

def convert_to_raw(wav_filename, raw_filename):
    """将WAV转换为原始PCM格式（用于ESP32C3）"""
    try:
        # 使用ffmpeg转换
        cmd = [
            'ffmpeg',
            '-y',  # 覆盖输出文件
            '-i', wav_filename,
            '-f', 's16le',  # 16位小端
            '-acodec', 'pcm_s16le',
            '-ar', str(SAMPLE_RATE),
            '-ac', '1',  # 单声道
            raw_filename
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✅ 转换: {raw_filename}")

        # 显示文件大小对比
        wav_size = os.path.getsize(wav_filename)
        raw_size = os.path.getsize(raw_filename)
        print(f"   WAV: {wav_size} bytes -> RAW: {raw_size} bytes")

    except subprocess.CalledProcessError as e:
        print(f"❌ 转换失败: {e}")
        print(f"   stderr: {e.stderr.decode()}")

def main():
    """生成所有音频文件"""
    print("=" * 60)
    print("生成ESP32C3音频文件（优化版）")
    print("=" * 60)

    # 生成WAV文件
    print("\n生成WAV文件...")
    generate_message_alert()
    generate_wake_success()
    generate_command_success()
    generate_command_error()

    # 转换为RAW格式
    print("\n转换为RAW格式...")
    convert_to_raw('message_alert.wav', 'message_alert.raw')
    convert_to_raw('wake_success.wav', 'wake_success.raw')
    convert_to_raw('command_success.wav', 'command_success.raw')
    convert_to_raw('command_error.wav', 'command_error.raw')

    print("\n" + "=" * 60)
    print("✅ 所有音频文件生成完成！")
    print("=" * 60)
    print("\n使用说明:")
    print("1. WAV文件: 用于调试和预览")
    print("2. RAW文件: 用于ESP32C3播放")
    print("3. 音频特点: 柔和、自然、使用和弦和包络")

if __name__ == '__main__':
    main()