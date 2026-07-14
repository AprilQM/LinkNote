import serial
import time

PORT = 'COM9'
BAUD = 115200

def upload_file(filename, dest_path):
    try:
        with serial.Serial(PORT, BAUD, timeout=5) as ser:
            ser.write(b'\x03')
            time.sleep(0.5)
            with open(filename, 'rb') as f:
                data = f.read()
            cmd = f"f = open('{dest_path}', 'wb')\n"
            ser.write(cmd.encode())
            time.sleep(0.1)
            chunk_size = 512
            for i in range(0, len(data), chunk_size):
                chunk = data[i:i+chunk_size]
                ser.write(b"f.write(" + repr(chunk).encode() + b")\n")
                time.sleep(0.05)
            ser.write(b"f.close()\n")
            time.sleep(0.5)
            print(f"上传成功: {filename} -> {dest_path}")
            return True
    except Exception as e:
        print(f"上传失败: {filename} - {e}")
        return False

# 音频文件
print("上传音频文件...")
upload_file('resources/audio/message_alert.raw', '/resources/audio/message_alert.raw')
time.sleep(1)
upload_file('resources/audio/wake_success.raw', '/resources/audio/wake_success.raw')
time.sleep(1)
upload_file('resources/audio/command_success.raw', '/resources/audio/command_success.raw')
time.sleep(1)
upload_file('resources/audio/command_error.raw', '/resources/audio/command_error.raw')
time.sleep(1)

# 字体文件
print("上传字体文件...")
upload_file('resources/fonts/font_12.bin', '/resources/fonts/font_12.bin')
time.sleep(1)
upload_file('resources/fonts/font_index.txt', '/resources/fonts/font_index.txt')
time.sleep(1)

# 配置页面
print("上传配置页面...")
upload_file('resources/config/config.html', '/resources/config/config.html')
time.sleep(1)

# 文档
print("上传文档...")
upload_file('resources/documentation/audio_readme.md', '/resources/documentation/audio_readme.md')
time.sleep(1)
upload_file('resources/documentation/font_readme.md', '/resources/documentation/font_readme.md')

print("\n所有资源文件上传完成！")