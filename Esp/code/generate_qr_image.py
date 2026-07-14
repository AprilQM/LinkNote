"""
生成WiFi配置二维码图片
"""

try:
    import qrcode
    from PIL import Image

    # WiFi配置信息（默认AP模式的配置页面URL）
    wifi_url = "http://192.168.4.1"

    # 生成二维码
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=4,
        border=2,
    )
    qr.add_data(wifi_url)
    qr.make(fit=True)

    # 创建二维码图像（黑白）
    img = qr.make_image(fill_color="black", back_color="white")

    # 调整大小以适应128x160屏幕
    img = img.resize((120, 120), Image.NEAREST)

    # 保存为RGB565格式（原始二进制数据）
    # ESP32C3的ST7735使用RGB565格式
    width, height = img.size

    # 转换为RGB565字节流
    with open('resources/config_qr.rgb565', 'wb') as f:
        for y in range(height):
            for x in range(width):
                pixel = img.getpixel((x, y))

                # 二值图像：0=黑色, 255=白色
                if isinstance(pixel, int):
                    gray = pixel
                else:
                    gray = pixel[0] if isinstance(pixel, tuple) else pixel

                if gray == 0:
                    # 黑色
                    r, g, b = 0, 0, 0
                else:
                    # 白色
                    r, g, b = 255, 255, 255

                # 转换为RGB565
                rgb565 = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

                # 写入两个字节（大端序）
                f.write(bytes([(rgb565 >> 8) & 0xFF, rgb565 & 0xFF]))

    # 也保存一个PNG版本用于预览
    img.save('resources/config_qr.png')

    print(f"二维码生成成功！")
    print(f"  URL: {wifi_url}")
    print(f"  大小: {width}x{height}")
    print(f"  输出: resources/config_qr.rgb565 (用于ESP32C3显示)")
    print(f"        resources/config_qr.png (用于预览)")

except ImportError as e:
    print(f"错误: 缺少必要的库")
    print(f"请安装: pip install qrcode[pil] Pillow")
    print(f"或者使用在线二维码生成器生成192.168.4.1的二维码")