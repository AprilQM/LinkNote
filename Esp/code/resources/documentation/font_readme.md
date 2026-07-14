# 字体系统说明

## 已生成的文件

### 字体文件
- `font_12.bin` - GB2311一级汉字字体（3543字，12x12像素）
- `font_index.txt` - 字符索引文件

## 字体特点

### 技术参数
- **字符数量**: 3543个（GB2311一级汉字）
- **字体大小**: 12x12 像素
- **文件大小**: 505.16 KB
- **格式**: 自定义二进制格式

### 文件结构
```
4字节  - 魔数 'FONT'
2字节  - 字体大小 (12)
4字节  - 字符数量 (3543)
对于每个字符:
  2字节  - Unicode值
  144字节 - 点阵数据 (12x12像素)
```

## 使用方法

### 在ESP32C3上使用

```python
import struct

class Font:
    """字体类"""
    
    def __init__(self, filename='font_12.bin'):
        """加载字体文件"""
        with open(filename, 'rb') as f:
            # 读取文件头
            magic = f.read(4)
            if magic != b'FONT':
                raise ValueError("不是有效的字体文件")
            
            self.size = struct.unpack('<H', f.read(2))[0]
            char_count = struct.unpack('<I', f.read(4))[0]
            
            # 读取字符映射
            self.char_map = {}
            for _ in range(char_count):
                unicode_val = struct.unpack('<H', f.read(2))[0]
                bitmap = f.read(self.size * self.size)
                self.char_map[unicode_val] = bitmap
    
    def has_char(self, char):
        """检查字符是否存在"""
        return ord(char) in self.char_map
    
    def get_bitmap(self, char):
        """获取字符的点阵数据"""
        unicode_val = ord(char)
        if unicode_val in self.char_map:
            return self.char_map[unicode_val]
        return None
    
    def draw_char(self, display, x, y, char, color):
        """在显示屏上绘制字符"""
        bitmap = self.get_bitmap(char)
        if not bitmap:
            # 未知字符，绘制方框
            self.draw_unknown(display, x, y, color)
            return False
        
        # 绘制点阵
        for py in range(self.size):
            for px in range(self.size):
                byte_index = py * self.size + px
                if bitmap[byte_index]:
                    display.draw_pixel(x + px, y + py, color)
        
        return True
    
    def draw_unknown(self, display, x, y, color):
        """绘制未知字符占位符（方框）"""
        for py in range(self.size):
            for px in range(self.size):
                # 绘制边框
                if py == 0 or py == self.size - 1 or px == 0 or px == self.size - 1:
                    display.draw_pixel(x + px, y + py, color)
    
    def draw_text(self, display, x, y, text, color):
        """绘制文本，自动处理未知字符"""
        unknown_chars = []
        current_x = x
        
        for i, char in enumerate(text):
            if not self.draw_char(display, current_x, y, char, color):
                unknown_chars.append((i, char))
            current_x += self.size + 1  # 字符间距
        
        # 返回未知字符列表
        return unknown_chars

# 使用示例
font = Font('/font_12.bin')

# 绘制文本
unknown = font.draw_text(display, 10, 10, "你好世界", 0xFFFF)

# 检查是否有未知字符
if unknown:
    print(f"发现 {len(unknown)} 个未知字符:")
    for pos, char in unknown:
        print(f"  位置 {pos}: '{char}' (U+{ord(char):04X})")
```

## 未知字符处理

### 处理策略

1. **视觉替代**
   - 显示方框占位符（□）
   - 显示问号（?）
   - 跳过该字符

2. **日志记录**
   - 记录未知字符的Unicode值
   - 记录出现的位置
   - 统计出现频率

3. **用户反馈**
   - 提示用户有未知字符
   - 建议更新字体集
   - 提供字符代码供调试

4. **服务器端处理**
   - 服务器过滤不常用字
   - 服务器提供简体中文版本
   - 服务器提示可用字符集

### 实现示例

```python
def handle_unknown_chars(unknown_chars, max_report=10):
    """处理未知字符"""
    if not unknown_chars:
        return
    
    print(f"⚠️  发现 {len(unknown_chars)} 个未知字符:")
    
    # 显示前几个未知字符
    for i, (pos, char) in enumerate(unknown_chars[:max_report]):
        unicode_val = ord(char)
        print(f"  [{pos}] U+{unicode_val:04X} ({char})")
    
    if len(unknown_chars) > max_report:
        print(f"  ... 还有 {len(unknown_chars) - max_report} 个未知字符")
    
    # 保存到日志文件
    try:
        with open('unknown_chars.log', 'a', encoding='utf-8') as f:
            f.write(f"\n时间: {time.ticks_ms()}\n")
            for pos, char in unknown_chars:
                f.write(f"  U+{ord(char):04X}\n")
    except:
        pass
```

## 上传到ESP32C3

```bash
# 使用ampy上传
ampy --port COM9 --baud 115200 put font_12.bin /font_12.bin

# 使用rshell上传
rshell -p COM9 cp font_12.bin /font_12.bin
```

## 存储空间

- 字体文件大小：505.16 KB
- ESP32C3可用存储：约1.5 MB
- 剩余空间：约1 MB（足够用于音频文件和其他数据）

## 优化建议

### 内存优化
- 使用压缩算法（如RLE）
- 分块加载字体（按需加载）
- 使用更小的字体（10x10或8x8）

### 性能优化
- 缓存常用字符
- 预渲染常用词汇
- 使用硬件加速

## 推荐的完整字体方案

由于这是简化版字体生成器，建议使用以下方案之一：

### 方案1：使用Unifont
- 开源的Unicode点阵字体
- 支持所有Unicode字符
- 文件较大，但完整

### 方案2：使用文泉驿字体
- 专为嵌入式设备优化
- 文件大小适中
- 支持简体中文

### 方案3：使用在线工具
- 在线字体生成器
- 可以自定义字符集
- 支持多种格式

## 下一步

1. 测试字体文件在ESP32C3上的加载
2. 实现字体渲染引擎
3. 测试未知字符处理
4. 优化字体显示效果