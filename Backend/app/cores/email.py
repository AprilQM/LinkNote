import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import time

email_template = """<!DOCTYPE html>
<html>

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{title}}</title>
</head>

<body
    style="margin: 0; padding: 0; background-color: #f5f7fa; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
    <!-- 主容器 -->
    <table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f5f7fa">
        <tr>
            <td align="center" style="padding: 40px 20px;">
                <!-- 邮件卡片 -->
                <table width="100%" max-width="600" cellpadding="0" cellspacing="0" border="0"
                    style="max-width: 600px; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.05);">
                    <!-- 顶部色条（品牌标识） -->
                    <tr>
                        <td height="8" bgcolor="#589dec" style="background-color: #589dec;"></td>
                    </tr>

                    <!-- 内容区 -->
                    <tr>
                        <td style="padding: 32px;">
                            <!-- 标题 -->
                            <h1 style="font-size: 28px; font-weight: bold; color: #1a1f2d; margin: 0 0 24px 0;">
                                {{title}}
                            </h1>

                            <!-- 正文 -->
                            <p style="font-size: 17px; line-height: 1.6; color: #4b5563; margin: 0 0 28px 0;">
                                {{content}}
                            </p>

                            <!-- 操作按钮 -->
                            <table cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td>
                                        <a href="{{verify_url}}" target="_blank" style="display: inline-block; background-color: #589dec; color: #ffffff; text-decoration: none; 
                              font-size: 18px; font-weight: 600; padding: 14px 32px; border-radius: 8px; 
                              box-shadow: 0 2px 6px rgba(88, 157, 236, 0.3);">
                                            验证邮箱
                                        </a>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- 底部分隔线 -->
                    <tr>
                        <td height="1" bgcolor="#e5e7eb" style="background-color: #e5e7eb;"></td>
                    </tr>

                    <!-- 底部说明 -->
                    <tr>
                        <td style="padding: 24px 32px; font-size: 13px; color: #6b7280; line-height: 1.5;">
                            <p style="margin: 0 0 12px 0; font-weight: 600; color: #374151;">
                                语链（LinkNote）
                            </p>
                            <p style="margin: 0 0 8px 0;">
                                © {{time_year}} 星阁.&nbsp;&nbsp;保留所有权利。
                            </p>
                            <p style="margin: 0 0 8px 0;">
                                请勿回复此电子邮件。我们不会阅读或回应对此邮件的任何回复。
                            </p>
                            <p style="margin: 0; color: #9ca3af;">
                                “语链”、“LinkNote”及相关徽标是 LinkNote 项目及其关联方的注册商标或商标。所有其他品牌、产品名称或商标均归其各自所有者所有。
                            </p>
                        </td>
                    </tr>
                </table>

                <!-- 底部留白 -->
                <p style="font-size: 12px; color: #9ca3af; margin-top: 24px;">
                    此邮件由系统自动发送，请勿直接回复。
                </p>
            </td>
        </tr>
    </table>
</body>

</html>"""


def send_email(receiver: str, title: str, content: str, verify_url: str = "") -> bool:
    smtp_server = os.getenv("SMTP_SERVER", "smtp.qq.com")
    port = int(os.getenv("SMTP_PORT", 465))
    sender = os.getenv("SMTP_SENDER", "")
    password = os.getenv("SMTP_PASSWORD", "")

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = receiver
    msg["Subject"] = "【语链】邮箱验证"

    html = email_template.replace("{{title}}", title)\
                         .replace("{{content}}", content.replace(" ", "&nbsp;").replace("\n", "<br>").replace("\r", ""))\
                         .replace("{{verify_url}}", verify_url)\
                         .replace("{{time_year}}", str(time.localtime().tm_year))

    msg.attach(MIMEText(html, "html", "utf-8"))

    server = None

    try:
        server = smtplib.SMTP_SSL(smtp_server, port)
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())
        return True
    except Exception as e:
        print("发送失败:", e)
        return False
    finally:
        if server is not None:
            server.quit()
