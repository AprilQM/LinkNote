@echo off
REM 小链智能桌面助手 - ESP32C3 上传脚本
REM 使用ampy上传文件到ESP32C3

echo ========================================
echo 小链智能桌面助手 - 文件上传
echo ========================================
echo.

REM 设置串口和波特率
SET PORT=COM9
SET BAUD=115200
SET AMPY_PORT=%PORT%
SET AMPY_BAUD=%BAUD%

echo 正在连接到 ESP32C3 (%PORT%, %BAUD% baud)...
echo.

echo 步骤 1/3: 上传主程序...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put main.py
if %errorlevel% neq 0 (
    echo 错误: 上传main.py失败
    pause
    exit /b 1
)

echo.
echo 步骤 2/3: 上传模块文件...
echo   上传 __init__.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/__init__.py
echo   上传 config.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/config.py
echo   上传 wifi.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/wifi.py
echo   上传 http_client.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/http_client.py
echo   上传 ntp_client.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/ntp_client.py
echo   上传 web_server.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/web_server.py
echo   上传 es8311.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/es8311.py
echo   上传 qr_generator.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/qr_generator.py
echo   上传 audio_player.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/audio_player.py
echo   上传 message_poller.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/message_poller.py
echo   上传 gesture_controller.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/gesture_controller.py
echo   上传 display_manager.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/display_manager.py
echo   上传 display.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/display.py
echo   上传 mpu6050.py...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put modules/mpu6050.py

echo.
echo 步骤 3/3: 上传资源文件...
echo   创建资源目录...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% mkdir /resources
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% mkdir /resources/audio
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% mkdir /resources/fonts
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% mkdir /resources/config
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% mkdir /resources/documentation

echo   上传音频文件...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/audio/message_alert.raw /resources/audio/
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/audio/wake_success.raw /resources/audio/
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/audio/command_success.raw /resources/audio/
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/audio/command_error.raw /resources/audio/

echo   上传字体文件...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/fonts/font_12.bin /resources/fonts/
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/fonts/font_index.txt /resources/fonts/

echo   上传配置页面...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/config/config.html /resources/config/

echo   上传文档...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/documentation/audio_readme.md /resources/documentation/
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% put resources/documentation/font_readme.md /resources/documentation/

echo.
echo ========================================
echo 上传完成！
echo ========================================
echo.
echo 正在列出上传的文件...
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% ls
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% ls /modules
E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% ls /resources

echo.
echo 如需软重启ESP32C3，请运行:
echo   E:\Users\April\miniconda3\Scripts\ampy.exe -p %PORT% -b %BAUD% reset
echo.
pause