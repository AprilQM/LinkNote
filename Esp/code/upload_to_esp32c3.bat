@echo off
REM 小链智能桌面助手 - ESP32C3 上传脚本
REM 使用rshell上传文件到ESP32C3

echo ========================================
echo 小链智能桌面助手 - 文件上传
echo ========================================
echo.

REM 设置串口和波特率
SET PORT=COM9
SET BAUD=115200

echo 正在连接到 ESP32C3 (%PORT%, %BAUD% baud)...
echo.

REM 创建rshell批处理文件
(
echo connect --port %PORT% --baud %BAUD%
echo.
echo REM 上传主程序
echo cp main.py /main.py
echo.
echo REM 上传模块
echo cp modules/__init__.py /modules/__init__.py
echo cp modules/config.py /modules/config.py
echo cp modules/wifi.py /modules/wifi.py
echo cp modules/http_client.py /modules/http_client.py
echo cp modules/ntp_client.py /modules/ntp_client.py
echo cp modules/web_server.py /modules/web_server.py
echo cp modules/es8311.py /modules/es8311.py
echo cp modules/qr_generator.py /modules/qr_generator.py
echo cp modules/audio_player.py /modules/audio_player.py
echo cp modules/message_poller.py /modules/message_poller.py
echo cp modules/gesture_controller.py /modules/gesture_controller.py
echo cp modules/display_manager.py /modules/display_manager.py
echo cp modules/display.py /modules/display.py
echo cp modules/mpu6050.py /modules/mpu6050.py
echo.
echo REM 创建资源目录
echo mkdir /resources
echo mkdir /resources/audio
echo mkdir /resources/fonts
echo mkdir /resources/config
echo mkdir /resources/documentation
echo.
echo REM 上传音频文件
echo cp resources/audio/message_alert.raw /resources/audio/message_alert.raw
echo cp resources/audio/wake_success.raw /resources/audio/wake_success.raw
echo cp resources/audio/command_success.raw /resources/audio/command_success.raw
echo cp resources/audio/command_error.raw /resources/audio/command_error.raw
echo.
echo REM 上传字体文件
echo cp resources/fonts/font_12.bin /resources/fonts/font_12.bin
echo cp resources/fonts/font_index.txt /resources/fonts/font_index.txt
echo.
echo REM 上传配置页面
echo cp resources/config/config.html /resources/config/config.html
echo.
echo REM 上传文档
echo cp resources/documentation/audio_readme.md /resources/documentation/audio_readme.md
echo cp resources/documentation/font_readme.md /resources/documentation/font_readme.md
echo.
echo REM 查看文件列表
echo ls -l /
echo ls -l /modules
echo ls -l /resources
echo.
echo REM 断开连接
echo exit
) > upload_commands.txt

echo 开始上传文件...
echo.

REM 执行rshell
python -m rshell --file upload_commands.txt

REM 清理临时文件
del upload_commands.txt

echo.
echo ========================================
echo 上传完成！
echo ========================================
echo.
echo 注意：如果需要软重启ESP32C3，请按Ctrl+D
echo.
pause