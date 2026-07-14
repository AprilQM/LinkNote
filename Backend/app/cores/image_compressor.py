import io
import time
from typing import Optional, Tuple, Dict, Any
from pathlib import Path
from PIL import Image, ImageFile
import asyncio
from urllib.parse import quote

# 优化Pillow设置
ImageFile.LOAD_TRUNCATED_IMAGES = True
Image.MAX_IMAGE_PIXELS = None


class ImageCompressor:
    """图片压缩工具类"""

    def __init__(self, max_cache_size: int = 100, cache_ttl: int = 300):
        """初始化压缩器

        Args:
            max_cache_size: 最大缓存数量
            cache_ttl: 缓存过期时间(秒)
        """
        self._cache: Dict[str, Tuple[bytes, float]] = {}
        self._max_cache_size = max_cache_size
        self._cache_ttl = cache_ttl

    def get_cache_key(self, file_id: str, max_size_kb: int, format: str) -> str:
        """生成缓存键"""
        return f"image:{file_id}:{max_size_kb}:{format}"

    def get_cached_image(self, cache_key: str) -> Optional[bytes]:
        """从缓存获取图片"""
        now = time.time()
        if cache_key in self._cache:
            data, timestamp = self._cache[cache_key]
            if now - timestamp < self._cache_ttl:
                return data
            else:
                del self._cache[cache_key]
        return None

    def set_cached_image(self, cache_key: str, data: bytes):
        """存入缓存"""
        now = time.time()

        # 清理过期缓存
        expired_keys = [
            k for k, (_, timestamp) in self._cache.items()
            if now - timestamp >= self._cache_ttl
        ]
        for k in expired_keys:
            del self._cache[k]

        # 限制缓存大小
        if len(self._cache) >= self._max_cache_size:
            oldest_key = min(self._cache.keys(),
                             key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]

        self._cache[cache_key] = (data, now)

    def compress_image(
            self,
            image_data: bytes,
            max_size_kb: int,
            output_format: str = "webp"
    ) -> Tuple[bytes, Dict[str, Any]]:
        """
        压缩图片

        Returns:
            Tuple[压缩后的数据, 元数据]
        """
        start_time = time.time()
        original_bytes = len(image_data)
        target_bytes = max_size_kb * 1024

        # 1. 打开图片
        image = Image.open(io.BytesIO(image_data))
        original_width, original_height = image.size
        original_mode = image.mode

        # 2. 转换颜色模式
        if output_format in ['webp', 'jpg', 'jpeg']:
            if original_mode in ('RGBA', 'LA'):
                # 透明背景转白色
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                if original_mode == 'RGBA':
                    rgb_image.paste(image, mask=image.split()[3])
                else:
                    rgb_image.paste(image, mask=image.split()[1])
                image = rgb_image
            elif original_mode != 'RGB':
                image = image.convert('RGB')

        # 3. 智能计算压缩参数
        need_resize = False
        quality = None

        if original_bytes <= target_bytes:
            # 原始文件已经足够小
            need_resize = False
            quality = 85 if output_format in ['webp', 'jpg', 'jpeg'] else None
        else:
            # 计算压缩比例
            ratio = target_bytes / original_bytes

            if ratio < 0.4:
                # 需要大幅压缩，调整尺寸
                need_resize = True
                scale = (ratio / 0.4) ** 0.5

                # 限制范围
                if scale < 0.3:
                    scale = 0.3
                elif scale > 0.8:
                    scale = 0.8

                # 计算新尺寸
                new_width = int(original_width * scale)
                new_height = int(original_height * scale)

                # 确保最小尺寸
                if new_width < 50:
                    new_width = 50
                    scale = new_width / original_width
                    new_height = int(original_height * scale)

                # 设置质量
                if output_format in ['webp', 'jpg', 'jpeg']:
                    quality = max(60, int(80 * scale))
            else:
                # 只需调整质量
                if output_format in ['webp', 'jpg', 'jpeg']:
                    quality = max(40, int(90 * ratio))

        # 4. 应用调整
        if need_resize:
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 5. 保存图片
        buffer = io.BytesIO()
        save_kwargs = {}

        if output_format in ['webp', 'jpg', 'jpeg'] and quality is not None:
            save_kwargs['quality'] = quality

        if output_format == 'webp':
            image.save(buffer, format='WEBP', **save_kwargs)
        elif output_format in ['jpg', 'jpeg']:
            save_kwargs['optimize'] = True
            save_kwargs['progressive'] = True
            image.save(buffer, format='JPEG', **save_kwargs)
        else:  # png
            save_kwargs['optimize'] = True
            image.save(buffer, format='PNG', **save_kwargs)

        compressed_data = buffer.getvalue()
        compress_time = time.time() - start_time

        # 6. 收集元数据
        metadata = {
            'original_size': original_bytes,
            'compressed_size': len(compressed_data),
            'original_width': original_width,
            'original_height': original_height,
            'compressed_width': image.size[0] if 'image' in locals() else original_width,
            'compressed_height': image.size[1] if 'image' in locals() else original_height,
            'quality': quality,
            'format': output_format,
            'compress_time': compress_time,
            'compression_ratio': (1 - len(compressed_data) / original_bytes) * 100
        }

        return compressed_data, metadata

    def create_response_headers(
            self,
            filename: str,
            format: str,
            metadata: Dict[str, Any],
            cache_hit: bool = False
    ) -> Dict[str, str]:
        """创建响应头"""
        # 清理文件名：移除路径和特殊字符
        clean_filename = Path(filename).name  # 移除路径
        # 移除可能的问题字符
        clean_filename = clean_filename.replace('/', '_').replace('\\', '_')

        # URL编码
        safe_filename = quote(clean_filename, safe='')

        content_type = f"image/{format}" if format != 'jpg' else 'image/jpeg'

        headers = {
            "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}",
            "Content-Type": content_type,
            "X-Processing-Time": f"{metadata['compress_time'] * 1000:.0f}ms",
            "X-Original-Size-KB": f"{metadata['original_size'] // 1024}",
            "X-Compressed-Size-KB": f"{metadata['compressed_size'] // 1024}",
            "X-Compression-Ratio": f"{metadata['compression_ratio']:.1f}%",
            "X-Format": format.upper(),
            "X-Cache": "HIT" if cache_hit else "MISS",
            "X-Original-Dimensions": f"{metadata['original_width']}x{metadata['original_height']}",
            "X-Compressed-Dimensions": f"{metadata['compressed_width']}x{metadata['compressed_height']}",
        }

        if metadata.get('quality'):
            headers["X-Quality"] = str(metadata['quality'])

        return headers


# 创建全局压缩器实例
image_compressor = ImageCompressor()