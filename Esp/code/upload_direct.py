"""
直接使用MicroPython REPL上传文件
"""
import serial
import time
import os

PORT = 'COM9'
BAUD = 115200

def upload_file(filename, dest_path):
    """上传单个文件"""
    try:
        with serial.Serial(PORT, BAUD, timeout=5) as ser:
            # 发送Ctrl+C中断
            ser.write(b'\x03')
            time.sleep(0.5)

            # 读取文件内容
            with open(filename, 'rb') as f:
                data = f.read()

            # 创建文件写入命令
            cmd = f"f = open('{dest_path}', 'wb')\n"
            ser.write(cmd.encode())
            time.sleep(0.1)

            # 分块写入数据
            chunk_size = 512
            for i in range(0, len(data), chunk_size):
                chunk = data[i:i+chunk_size]
                ser.write(b"f.write(" + repr(chunk).encode() + b")\n")
                time.sleep(0.05)

            # 关闭文件
            ser.write(b"f.close()\n")
            time.sleep(0.5)

            print(f"上传成功: {filename} -> {dest_path}")
            return True

    except Exception as e:
        print(f"上传失败: {filename} - {e}")
        return False

# 上传模块列表
modules = [
    ('modules/__init__.py', '/modules/__init__.py'),
    ('modules/config.py', '/modules/config.py'),
    ('modules/wifi.py', '/modules/wifi.py'),
    ('modules/http_client.py', '/modules/http_client.py'),
    ('modules/ntp_client.py', '/modules/ntp_client.py'),
    ('modules/web_server.py', '/modules/web_server.py'),
    ('modules/es8311.py', '/modules/es8311.py'),
    ('modules/qr_generator.py', '/modules/qr_generator.py'),
    ('modules/audio_player.py', '/modules/audio_player.py'),
    ('modules/message_poller.py', '/modules/message_poller.py'),
    ('modules/gesture_controller.py', '/modules/gesture_controller.py'),
    ('modules/display_manager.py', '/modules/display_manager.py'),
]

print("开始上传模块...")
success = 0
for src, dst in modules:
    if upload_file(src, dst):
        success += 1
    time.sleep(1)

print(f"\n上传完成: {success}/{len(modules)}")
