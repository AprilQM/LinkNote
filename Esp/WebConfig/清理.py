import re

# 读取原始 HTML
with open('config.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. 删除 HTML 注释（包括跨行）
html = re.sub(r'<!--[\s\S]*?-->', '', html)

# 2. 删除所有 \r 和 \n（换行与回车）
html = re.sub(r'[\r\n]+', '', html)

html = re.sub(r'\s+', ' ', html)

# 将双引号变成单引号
html = html.replace('"', "'")

# 写入压缩后文件
with open('output.html', 'w', encoding='utf-8') as f:
    f.write(html)