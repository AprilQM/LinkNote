"""
上传资源文件到ESP32C3
"""
import serial
import time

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

def create_dir(path):
    """创建目录"""
    try:
        with serial.Serial(PORT, BAUD, timeout=5) as ser:
            ser.write(b'\x03')
            time.sleep(0.5)
            cmd = f"import os\nos.makedirs('{path}', exist_ok=True)\n"
            ser.write(cmd.encode())
            time.sleep(0.5)
            print(f"创建目录: {path}")
            return True
    except Exception as e:
        print(f"创建目录失败: {path} - {e}")
        return False

# 创建资源目录
print("创建资源目录...")
create_dir('/resources')
create_dir('/resources/audio')
create_dir('/resources/fonts')
create_dir('/resources/config')
create_dir('/resources/documentation')

# 上传资源文件
resources = [
    ('resources/audio/message_alert.raw', '/resources/audio/message_alert.raw'),
    ('resources/audio/wake_success.raw', '/resources/audio/wake_success.raw'),
    ('resources/audio/command_success.raw', '/resources/audio/command_success.raw'),
    ('resources/audio/command_error.raw', '/resources/audio/command_error.raw'),
    ('resources/fonts/font_12.bin', '/resources/fonts/font_12.bin'),
    ('resources/fonts/font_index.txt', '/resources/fonts/font_index.txt'),
    ('resources/config/config.html', '/resources/config/config.html'),
    ('resources/documentation/audio_readme.md', '/resources/documentation/audio_readme.md'),
    ('resources/documentation/font_readme.md', '/resources/documentation/font_readme.md'),
]

print("\n开始上传资源文件...")
success = 0
for src, dst in resources:
    if upload_file(src, dst):
        success += 1
    time.sleep(1)

print(f"\n上传完成: {success}/{len(resources)}")
