# 小链智能桌面助手 - 简单上传脚本
# 使用ampy逐个上传文件到ESP32C3

$ErrorActionPreference = "Continue"

$PORT = "COM9"
$BAUD = "115200"
$AMPY = "E:\Users\April\miniconda3\Scripts\ampy.exe"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "小链智能桌面助手 - 文件上传" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查ampy是否存在
if (-not (Test-Path $AMPY)) {
    Write-Host "错误: ampy不存在于 $AMPY" -ForegroundColor Red
    exit 1
}

# 测试连接
Write-Host "测试连接到 $PORT..." -ForegroundColor Yellow
& $AMPY -p $PORT -b $BAUD ls
if ($LASTEXITCODE -ne 0) {
    Write-Host "连接失败！请检查:" -ForegroundColor Red
    Write-Host "  1. ESP32C3是否已连接到 $PORT" -ForegroundColor Red
    Write-Host "  2. 驱动是否已安装" -ForegroundColor Red
    Write-Host "  3. 其他程序是否占用了串口" -ForegroundColor Red
    exit 1
}
Write-Host "连接成功！" -ForegroundColor Green
Write-Host ""

# 创建目录
Write-Host "创建目录..." -ForegroundColor Yellow
& $AMPY -p $PORT -b $BAUD mkdir /resources 2>$null
& $AMPY -p $PORT -b $BAUD mkdir /resources/audio 2>$null
& $AMPY -p $PORT -b $BAUD mkdir /resources/fonts 2>$null
& $AMPY -p $PORT -b $BAUD mkdir /resources/config 2>$null
& $AMPY -p $PORT -b $BAUD mkdir /resources/documentation 2>$null
Write-Host "目录创建完成" -ForegroundColor Green
Write-Host ""

# 定义要上传的文件
$files = @(
    @("main.py", "/main.py"),
    @("modules/__init__.py", "/modules/__init__.py"),
    @("modules/config.py", "/modules/config.py"),
    @("modules/wifi.py", "/modules/wifi.py"),
    @("modules/http_client.py", "/modules/http_client.py"),
    @("modules/ntp_client.py", "/modules/ntp_client.py"),
    @("modules/web_server.py", "/modules/web_server.py"),
    @("modules/es8311.py", "/modules/es8311.py"),
    @("modules/qr_generator.py", "/modules/qr_generator.py"),
    @("modules/audio_player.py", "/modules/audio_player.py"),
    @("modules/message_poller.py", "/modules/message_poller.py"),
    @("modules/gesture_controller.py", "/modules/gesture_controller.py"),
    @("modules/display_manager.py", "/modules/display_manager.py"),
    @("modules/display.py", "/modules/display.py"),
    @("modules/mpu6050.py", "/modules/mpu6050.py"),
    @("resources/audio/message_alert.raw", "/resources/audio/message_alert.raw"),
    @("resources/audio/wake_success.raw", "/resources/audio/wake_success.raw"),
    @("resources/audio/command_success.raw", "/resources/audio/command_success.raw"),
    @("resources/audio/command_error.raw", "/resources/audio/command_error.raw"),
    @("resources/fonts/font_12.bin", "/resources/fonts/font_12.bin"),
    @("resources/fonts/font_index.txt", "/resources/fonts/font_index.txt"),
    @("resources/config/config.html", "/resources/config/config.html"),
    @("resources/documentation/audio_readme.md", "/resources/documentation/audio_readme.md"),
    @("resources/documentation/font_readme.md", "/resources/documentation/font_readme.md")
)

# 上传文件
Write-Host "开始上传文件..." -ForegroundColor Yellow
$successCount = 0
$failedFiles = @()

for ($i = 0; $i -lt $files.Length; $i++) {
    $local = $files[$i][0]
    $remote = $files[$i][1]

    # 检查本地文件是否存在
    if (-not (Test-Path $local)) {
        Write-Host "$($i+1)/$($files.Length) [FAIL] $local (文件不存在)" -ForegroundColor Red
        $failedFiles += $local
        continue
    }

    # 上传文件
    Write-Host "$($i+1)/$($files.Length) 上传: $local -> $remote" -ForegroundColor White -NoNewline
    & $AMPY -p $PORT -b $BAUD put $local $remote 2>$null

    if ($LASTEXITCODE -eq 0) {
        Write-Host " [OK]" -ForegroundColor Green
        $successCount++
    } else {
        Write-Host " [FAIL]" -ForegroundColor Red
        $failedFiles += $local
    }

    # 短暂延迟
    Start-Sleep -Milliseconds 500
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "上传完成: $successCount/$($files.Length) 成功" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

if ($failedFiles.Count -gt 0) {
    Write-Host ""
    Write-Host "失败的文件:" -ForegroundColor Red
    foreach ($f in $failedFiles) {
        Write-Host "  - $f" -ForegroundColor Red
    }
}

# 列出上传的文件
Write-Host ""
Write-Host "验证上传..." -ForegroundColor Yellow
Write-Host "根目录:" -ForegroundColor White
& $AMPY -p $PORT -b $BAUD ls

Write-Host ""
Write-Host "模块目录:" -ForegroundColor White
& $AMPY -p $PORT -b $BAUD ls /modules

Write-Host ""
Write-Host "资源目录:" -ForegroundColor White
& $AMPY -p $PORT -b $BAUD ls /resources

Write-Host ""
Write-Host "如需软重启ESP32C3，请运行命令:" -ForegroundColor Yellow
$cmd = "$AMPY -p $PORT -b $BAUD reset"
Write-Host "  $cmd" -ForegroundColor White
Write-Host ""