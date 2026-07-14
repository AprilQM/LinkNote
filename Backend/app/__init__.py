from app.cores.image_compressor import image_compressor
from app.cores.file_reader import file_reader

# 这样其他文件可以导入
__all__ = ['image_compressor', 'file_reader']