"""
批量上传文件到ESP32C3
使用ampy进行稳定上传
"""

import os
import sys
import time
import subprocess

# 配置
PORT = 'COM9'
BAUD = 115200
AMPY_PATH = r'E:\Users\April\miniconda3\Scripts\ampy.exe'

# 文件列表
FILES_TO_UPLOAD = [
    # 主程序
    ('main.py', '/main.py'),

    # 模块文件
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
    ('modules/display.py', '/modules/display.py'),
    ('modules/mpu6050.py', '/modules/mpu6050.py'),

    # 音频文件
    ('resources/audio/message_alert.raw', '/resources/audio/message_alert.raw'),
    ('resources/audio/wake_success.raw', '/resources/audio/wake_success.raw'),
    ('resources/audio/command_success.raw', '/resources/audio/command_success.raw'),
    ('resources/audio/command_error.raw', '/resources/audio/command_error.raw'),

    # 字体文件
    ('resources/fonts/font_12.bin', '/resources/fonts/font_12.bin'),
    ('resources/fonts/font_index.txt', '/resources/fonts/font_index.txt'),

    # 配置页面
    ('resources/config/config.html', '/resources/config/config.html'),

    # 文档
    ('resources/documentation/audio_readme.md', '/resources/documentation/audio_readme.md'),
    ('resources/documentation/font_readme.md', '/resources/documentation/font_readme.md'),
]


def run_ampy_command(command, max_retries=3):
    """运行ampy命令，带重试机制"""
    for attempt in range(max_retries):
        try:
            result = subprocess.run(
                [AMPY_PATH, '-p', PORT, '-b', str(BAUD)] + command.split(),
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                return True, result.stdout
            else:
                print(f"  错误: {result.stderr}")
                if attempt < max_retries - 1:
                    print(f"  重试 {attempt + 2}/{max_retries}...")
                    time.sleep(2)
                else:
                    return False, result.stderr

        except subprocess.TimeoutExpired:
            print(f"  超时，重试 {attempt + 2}/{max_retries}...")
            time.sleep(2)
        except Exception as e:
            print(f"  异常: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return False, str(e)

    return False, "Max retries exceeded"


def create_directories():
    """创建必要的目录"""
    print("创建目录...")
    dirs = [
        '/resources',
        '/resources/audio',
        '/resources/fonts',
        '/resources/config',
        '/resources/documentation',
    ]

    for dir_path in dirs:
        success, _ = run_ampy_command(f'mkdir {dir_path}')
        if success:
            print(f"  ✓ {dir_path}")
        else:
            print(f"  ✗ {dir_path} (可能已存在)")

    print()


def upload_files():
    """上传所有文件"""
    print("上传文件...")
    success_count = 0
    failed_files = []

    for i, (local_path, remote_path) in enumerate(FILES_TO_UPLOAD, 1):
        # 检查本地文件是否存在
        if not os.path.exists(local_path):
            print(f"{i}/{len(FILES_TO_UPLOAD)} ✗ {local_path} (文件不存在)")
            failed_files.append(local_path)
            continue

        # 上传文件
        print(f"{i}/{len(FILES_TO_UPLOAD)} 上传: {local_path} -> {remote_path}")
        success, _ = run_ampy_command(f'put {local_path} {remote_path}')

        if success:
            print(f"  ✓ 成功")
            success_count += 1
        else:
            print(f"  ✗ 失败")
            failed_files.append(local_path)

        # 短暂延迟，避免串口过载
        time.sleep(0.5)

    print()
    print(f"上传完成: {success_count}/{len(FILES_TO_UPLOAD)} 成功")

    if failed_files:
        print("失败的文件:")
        for f in failed_files:
            print(f"  - {f}")


def verify_upload():
    """验证上传的文件"""
    print("验证上传...")
    success, output = run_ampy_command('ls /')
    if success:
        print("根目录:")
        print(output)

    success, output = run_ampy_command('ls /modules')
    if success:
        print("\n模块目录:")
        print(output)

    success, output = run_ampy_command('ls /resources')
    if success:
        print("\n资源目录:")
        print(output)


def main():
    """主函数"""
    print("=" * 50)
    print("小链智能桌面助手 - 批量上传工具")
    print(f"端口: {PORT}, 波特率: {BAUD}")
    print("=" * 50)
    print()

    # 检查ampy是否存在
    if not os.path.exists(AMPY_PATH):
        print(f"错误: ampy不存在于 {AMPY_PATH}")
        return

    # 创建目录
    create_directories()

    # 上传文件
    upload_files()

    # 验证上传
    verify_upload()

    print()
    print("=" * 50)
    print("上传流程完成")
    print("=" * 50)


if __name__ == '__main__':
    main()
