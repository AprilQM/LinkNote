# 资源文件说明

本目录包含ESP32C3智能桌面助手项目所需的所有资源文件。

## 目录结构

```
resources/
├── audio/              # 音频文件
├── fonts/              # 字体文件
├── config/             # 配置文件
└── documentation/      # 文档
```

## 各文件夹说明

### 🎵 audio/ - 音频文件

用于ESP32C3的音频提示音效。

**文件列表：**
- `message_alert.wav/raw` - 新消息提示音（0.20s）
- `wake_success.wav/raw` - 唤醒成功音效（0.40s）
- `command_success.wav/raw` - 命令执行成功音（0.26s）
- `command_error.wav/raw` - 命令执行失败音（0.35s）

**格式：**
- WAV格式：用于调试和预览
- RAW格式：用于ESP32C3播放（16kHz, 单声道, 16位PCM）

**总大小：** 约32KB

### 🔤 fonts/ - 字体文件

用于显示屏文字渲染。

**文件列表：**
- `font_12.bin` - GB2311一级汉字字体（3543字，12x12像素）
- `font_index.txt` - 字符索引文件

**文件大小：** 505.16 KB

**使用说明：** 详见 `documentation/font_readme.md`

### ⚙️ config/ - 配置文件

用于Web配置页面的HTML文件。

**文件列表：**
- `config.html` - WiFi和云服务器配置页面

**用途：** 在AP模式下显示，用于配置WiFi和服务器信息

### 📚 documentation/ - 文档

资源文件的使用说明文档。

**文件列表：**
- `audio_readme.md` - 音频系统使用说明
- `font_readme.md` - 字体系统使用说明

## 使用方法

### 上传到ESP32C3

#### 音频文件
```bash
# 上传所有RAW音频文件
ampy --port COM9 --baud 115200 put resources/audio/message_alert.raw /message_alert.raw
ampy --port COM9 --baud 115200 put resources/audio/wake_success.raw /wake_success.raw
ampy --port COM9 --baud 115200 put resources/audio/command_success.raw /command_success.raw
ampy --port COM9 --baud 115200 put resources/audio/command_error.raw /command_error.raw
```

#### 字体文件
```bash
# 上传字体文件
ampy --port COM9 --baud 115200 put resources/fonts/font_12.bin /font_12.bin
```

#### 配置文件
```bash
# 上传配置页面（在代码中嵌入或存储到文件系统）
ampy --port COM9 --baud 115200 put resources/config/config.html /config.html
```

## 存储空间需求

| 资源类型 | 大小 | 说明 |
|---------|------|------|
| 音频文件 | 32 KB | 4个提示音 |
| 字体文件 | 505 KB | GB2311一级汉字 |
| 配置文件 | 3.5 KB | HTML页面 |
| **总计** | **540.5 KB** | |

ESP32C3可用存储空间约1.5 MB，剩余约1 MB用于代码和数据。

## 资源管理

### 添加新音频
1. 使用 `generate_audio.py` 生成新的音频文件
2. 将生成的文件移动到 `resources/audio/` 目录
3. 更新 `documentation/audio_readme.md` 文档

### 更新字体
1. 使用字体生成工具生成新的字体文件
2. 将文件移动到 `resources/fonts/` 目录
3. 更新 `documentation/font_readme.md` 文档

### 修改配置页面
1. 编辑 `resources/config/config.html`
2. 测试页面功能
3. 部署到ESP32C3

## 生成工具

### 音频生成
```bash
python generate_audio.py
```
生成的音频文件会自动保存到 `resources/audio/` 目录。

### 字体生成
```bash
python generate_font.py
```
生成的字体文件会自动保存到 `resources/fonts/` 目录。

## 注意事项

1. **文件格式**
   - 音频文件：使用RAW格式（16kHz, 单声道, 16位PCM）
   - 字体文件：自定义二进制格式
   - 配置文件：HTML格式

2. **存储限制**
   - ESP32C3存储空间有限（约1.5 MB）
   - 大文件应考虑压缩或按需加载

3. **路径引用**
   - 代码中引用资源时使用相对路径
   - 上传时注意ESP32C3的文件系统路径

4. **版本管理**
   - 资源文件修改后建议备份
   - 记录版本号和修改日志

## 相关文档

- 项目主任务清单：`../任务.md`
- 硬件连接说明：`../小链.md`
- 驱动模块：`../modules/`

## 更新日志

- 2026-02-27: 初始化资源目录结构
- 2026-02-27: 添加音频文件（优化版）
- 2026-02-27: 添加字体文件（GB2311一级汉字）
- 2026-02-27: 添加配置页面（config.html）