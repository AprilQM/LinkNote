"""
生成16x16字体文件
使用MicroPython的framebuf字体功能
"""

# 需要的中文字符
CHINESE_CHARS = [
    '账', '号', '登', '录', '提', '醒', '欢', '迎', '加', '入',
    '你', '的', '头', '像', '已', '更', '新', '壁', '纸',
    '密', '码', '用', '户', '名', '个', '性', '签', '名',
    '贴', '被', '点', '赞', '审', '核', '结', '果', '评',
    '论', '回', '复', '新', '的', '好', '友', '请', '求',
    '通', '过', '拒', '绝', '群', '聊', '解', '散', '有',
    '人', '和', '解', '除', '了', '好', '关', '系', '分',
    '配', '标', '签', '编', '辑', '删', '除', '移', '出',
    '设', '为', '管', '理', '员', '权', '限', '取', '消',
    '名', '称', '收', '到', '消', '息',
]

# ASCII字符
ASCII_CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz: -'
ASCII_CHARS += ''.join(sorted(set(ASCII_CHARS)))  # 去重排序

def generate_font_data():
    """生成字体数据"""
    font_data = {}

    # 这里需要实际的字体生成工具
    # 由于MicroPython的限制，我们使用简化的方案：
    # 1. 使用现有的font_12.bin文件
    # 2. 或者使用在线字体转换工具生成16x16字体

    print(f"需要生成 {len(CHINESE_CHARS)} 个中文字符")
    print(f"需要生成 {len(ASCII_CHARS)} 个ASCII字符")

    print("\n建议使用以下方法生成16x16字体：")
    print("1. 使用在线字体转换工具：https://www.oleddisplay.com/oled_font_converter/")
    print("2. 生成16x16像素的字体文件")
    print("3. 上传到ESP32C3的/resources/fonts/目录")

    return font_data

if __name__ == "__main__":
    generate_font_data()