from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Response, Request
from fastapi.responses import StreamingResponse, FileResponse, Response

from sqlalchemy.orm import Session

from app.cores.auth import get_current_user
from app.database import get_db
from app.redis_client import get_redis

from app.cores.log import LoggedRoute
from app.cores import file as file_util
from app.cores.image_compressor import image_compressor
from app.cores.file_reader import file_reader

from app.repositories import file_repo, group_repo

from app.models.users import User

import os
import time
import re
from urllib.parse import quote

router = APIRouter(prefix="/api/file", tags=["file"], route_class=LoggedRoute)


@router.get("/hash")
def get_file_by_hash(file_hash: str, db: Session = Depends(get_db)):
    """根据哈西检查是否存在文件"""
    if not re.fullmatch(r'^[a-fA-F0-9]{32}$', file_hash):
        raise HTTPException(status_code=400, detail="无效的文件哈希格式")

    _exist = file_repo.get_file_by_hash(db, file_hash)

    if _exist:
        return {
            "message": "success",
            "web_id": _exist.web_id
        }
    else:
        return {
            "message": "exist"
        }


@router.post("/upload")
async def upload_file(
        file: UploadFile = File(...),
        file_hash: str = Form(...),
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):
    """
        上传文件
    """

    if not re.fullmatch(r'^[a-fA-F0-9]{32}$', file_hash):
        raise HTTPException(status_code=400, detail="无效的文件哈希格式")

    exist = file_repo.get_file_by_hash(db, file_hash)

    if exist:
        return {
            "message": "success",
            "web_id": exist.web_id
        }

    try:
        sections = file_util.split_and_store_file(file.file)

        filename = os.path.basename(file.filename)
        if not filename:
            raise HTTPException(status_code=400, detail="文件名不能为空")

        db_file = file_repo.create_file(db, current_user.id, file_hash, filename, sections)
    except Exception as e:
        file.file.close()
        print(e)
        raise HTTPException(status_code=500, detail="上传文件失败")
    finally:
        file.file.close()

    return {
        "message": "success",
        "web_id": db_file.web_id
    }


@router.get("/default_avatar")
def get_default_avatar():
    """
        获取默认头像
    """
    path = os.getenv("STATIC_PATH", "./") + "default_avatar.jpg"
    return FileResponse(path)


@router.get("/default_group_avatar")
def get_default_avatar():
    """
        获取默认头像
    """
    path = os.getenv("STATIC_PATH", "./") + "default_group_avatar.jpg"
    return FileResponse(path)


@router.get("/default_background")
def get_default_background():
    """
        获取默认壁纸
    """
    path = os.getenv("STATIC_PATH", "./") + "default_background.jpg"
    return FileResponse(path)


@router.get("/link_note_team")
def get_link_note_team():
    """
        获取默认群聊头像
    """
    path = os.getenv("STATIC_PATH", "./") + "link_note_team.jpg"
    return FileResponse(path)


@router.head("/compressed/{file_id}")
async def head_compressed_image(file_id: str):
    return Response(status_code=200)

@router.get("/compressed/{file_id}")
async def download_compressed_image(
        file_id: str,
        max_size_kb: int = Query(100, description="压缩后的最大大小(KB)", ge=10, le=10240),
        format: str = Query("webp", description="输出格式: webp, jpg, jpeg, png"),
        db: Session = Depends(get_db)
):
    """
    获取压缩后的图片

    特点：
    1. 智能单次压缩
    2. 内存缓存优化
    3. 异步IO处理
    4. 详细的性能监控
    """
    start_time = time.time()

    # 1. 构建Redis缓存键（包含所有参数）
    redis_cache_key = f"compressed_image:{file_id}:{max_size_kb}:{format}"

    # 2. 检查Redis缓存（如果启用）
    if os.getenv("COMPRESSED_REDIS_MEMORY", "false") == "true":
        try:
            # 获取Redis连接
            r = get_redis()

            # 尝试从Redis获取缓存数据
            cached_data = r.get(redis_cache_key)
            if cached_data:
                # Redis缓存命中，解析缓存数据
                import json
                try:
                    cache_info = json.loads(cached_data)
                    compressed_data = cache_info.get('data', '')
                    metadata = cache_info.get('metadata', {})

                    if compressed_data and metadata:
                        # 如果是base64编码，需要解码
                        if isinstance(compressed_data, str):
                            import base64
                            compressed_data = base64.b64decode(compressed_data)

                        # 生成文件名
                        base_name = file_id.split('.')[0] if '.' in file_id else file_id
                        if format == 'jpg' or format == 'jpeg':
                            output_ext = 'jpg'
                            format = 'jpg'
                        else:
                            output_ext = format
                        output_filename = f"{base_name}.{output_ext}"

                        # 创建响应头
                        headers = image_compressor.create_response_headers(
                            output_filename, format, metadata, cache_hit=True
                        )

                        # 添加Redis缓存命中标记
                        headers["X-Cache-Source"] = "Redis"
                        headers["X-Total-Time"] = f"{(time.time() - start_time) * 1000:.0f}ms"

                        return Response(
                            content=compressed_data,
                            headers=headers
                        )
                except Exception as e:
                    print(f"Redis缓存解析失败: {e}")
                    # 如果解析失败，继续正常流程
        except Exception as e:
            print(f"Redis缓存访问失败: {e}")
            # Redis访问失败时继续正常流程

    # 3. 检查内存缓存
    cache_key = image_compressor.get_cache_key(file_id, max_size_kb, format)
    cached_data = image_compressor.get_cached_image(cache_key)

    if cached_data:
        # 从内存缓存获取元数据（简化版）
        metadata = {
            'original_size': 0,
            'compressed_size': len(cached_data),
            'original_width': 0,
            'original_height': 0,
            'compressed_width': 0,
            'compressed_height': 0,
            'quality': None,
            'format': format,
            'compress_time': 0,
            'compression_ratio': 0
        }

        # 生成文件名
        base_name = file_id.split('.')[0] if '.' in file_id else file_id
        if format == 'jpg' or format == 'jpeg':
            output_ext = 'jpg'
            format = 'jpg'
        else:
            output_ext = format
        output_filename = f"{base_name}.{output_ext}"

        headers = image_compressor.create_response_headers(
            output_filename, format, metadata, cache_hit=True
        )
        headers["X-Cache-Source"] = "Memory"
        headers["X-Total-Time"] = f"{(time.time() - start_time) * 1000:.0f}ms"

        # 将内存缓存同步到Redis（如果启用）
        if os.getenv("COMPRESSED_REDIS_MEMORY", "false") == "true":
            try:
                import json
                import base64
                cache_data = {
                    'data': base64.b64encode(cached_data).decode('utf-8'),
                    'metadata': metadata,
                    'timestamp': time.time()
                }
                r.set(redis_cache_key, json.dumps(cache_data), ex=3600)  # 缓存1小时
            except Exception as e:
                print(f"同步到Redis失败: {e}")

        return Response(
            content=cached_data,
            headers=headers
        )

    # 4. 读取文件数据（无缓存情况）
    file_metadata = file_reader.get_file_metadata(db, file_id)
    if not file_metadata:
        path = os.getenv("STATIC_PATH", "./") + "failure_picture.jpg"
        return FileResponse(path)

    file_record = file_metadata['file_record']

    # 5. 验证文件类型
    filename_lower = file_record.file_name.lower()
    valid_exts = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff'}
    if not any(filename_lower.endswith(ext) for ext in valid_exts):
        path = os.getenv("STATIC_PATH", "./") + "failure_picture.jpg"
        return FileResponse(path)

    # 6. 异步读取文件数据
    read_start = time.time()
    image_data = await file_reader.read_file_sections(db, file_id, use_async=True)
    if not image_data:
        path = os.getenv("STATIC_PATH", "./") + "failure_picture.jpg"
        return FileResponse(path)

    read_time = time.time() - read_start

    # 7. 压缩图片
    compress_start = time.time()
    try:
        compressed_data, metadata = image_compressor.compress_image(
            image_data, max_size_kb, format
        )
    except Exception as e:
        # 压缩失败时返回失败图片
        path = os.getenv("STATIC_PATH", "./") + "failure_picture.jpg"
        return FileResponse(path)

    compress_time = time.time() - compress_start

    # 8. 缓存结果
    # 8.1 内存缓存（如果图片不太大）
    if len(compressed_data) < 1024 * 1024:  # 只缓存小于1MB的图片
        image_compressor.set_cached_image(cache_key, compressed_data)

    # 8.2 Redis缓存（如果启用且图片适合缓存）
    if os.getenv("COMPRESSED_REDIS_MEMORY", "false") == "true" and len(compressed_data) < 512 * 1024:  # 只缓存小于512KB的图片
        try:
            r = get_redis()
            import json
            import base64

            # 准备缓存数据
            cache_data = {
                'data': base64.b64encode(compressed_data).decode('utf-8'),
                'metadata': metadata,
                'timestamp': time.time(),
                'file_id': file_id,
                'max_size_kb': max_size_kb,
                'format': format
            }

            # 设置缓存，根据图片大小调整过期时间
            if len(compressed_data) < 100 * 1024:  # 小于100KB，缓存2小时
                r.set(redis_cache_key, json.dumps(cache_data), ex=7200)
            elif len(compressed_data) < 300 * 1024:  # 小于300KB，缓存1小时
                r.set(redis_cache_key, json.dumps(cache_data), ex=3600)
            else:  # 300KB-512KB，缓存30分钟
                r.set(redis_cache_key, json.dumps(cache_data), ex=1800)

        except Exception as e:
            print(f"保存到Redis缓存失败: {e}")

    # 9. 生成输出文件名
    base_name = filename_lower.rsplit('.', 1)[0] if '.' in filename_lower else filename_lower
    if format == 'jpg' or format == 'jpeg':
        output_ext = 'jpg'
        format = 'jpg'  # 统一为jpg
    else:
        output_ext = format

    output_filename = f"{base_name}.{output_ext}"

    # 10. 创建响应头
    headers = image_compressor.create_response_headers(
        output_filename, format, metadata, cache_hit=False
    )

    # 添加更多性能信息
    total_time = time.time() - start_time
    headers.update({
        "X-Total-Time": f"{total_time * 1000:.0f}ms",
        "X-Read-Time": f"{read_time * 1000:.0f}ms",
        "X-Compress-Time": f"{compress_time * 1000:.0f}ms",
        "X-Section-Count": str(file_metadata['section_count']),
        "X-Original-Filename": quote(file_record.file_name, safe=''),
        "X-Cache-Source": "None"
    })

    return Response(
        content=compressed_data,
        headers=headers
    )


@router.get("/compressed-info/{file_id}")
async def get_compression_info(
        file_id: str,
        max_size_kb: int = Query(100, ge=10, le=10240),
        format: str = Query("webp"),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
    获取图片压缩预估信息（不实际压缩）
    用于客户端预先判断
    """
    # 获取文件元数据
    file_metadata = file_reader.get_file_metadata(db, file_id)
    if not file_metadata:
        raise HTTPException(status_code=404, detail="文件不存在")

    file_record = file_metadata['file_record']
    total_size = file_metadata['total_size']

    # 验证文件类型
    filename_lower = file_record.file_name.lower()
    if not any(filename_lower.endswith(ext) for ext in {'.jpg', '.jpeg', '.png', '.webp'}):
        return {
            "compressable": False,
            "reason": "不支持的文件格式",
            "original_size_kb": total_size // 1024,
            "filename": file_record.file_name
        }

    # 预估压缩效果
    original_size_kb = total_size // 1024
    target_size_kb = max_size_kb

    if original_size_kb <= target_size_kb:
        compressable = True
        estimated_ratio = 0
        estimated_size_kb = original_size_kb
    else:
        compressable = True
        # 简单估算压缩比例
        if format == 'webp':
            estimated_ratio = 0.5  # WebP通常可以压缩50%
        elif format in ['jpg', 'jpeg']:
            estimated_ratio = 0.3  # JPEG通常可以压缩30%
        else:
            estimated_ratio = 0.1  # PNG压缩率较低

        estimated_size_kb = int(original_size_kb * (1 - estimated_ratio))

        # 如果预估仍然大于目标，可能需要调整尺寸
        if estimated_size_kb > target_size_kb:
            estimated_ratio = 1 - (target_size_kb / original_size_kb)
            estimated_size_kb = target_size_kb
            need_resize = True
        else:
            need_resize = False

    return {
        "compressable": compressable,
        "original_size_kb": original_size_kb,
        "target_size_kb": target_size_kb,
        "estimated_size_kb": estimated_size_kb,
        "estimated_ratio": f"{estimated_ratio * 100:.1f}%",
        "recommended_format": "webp",
        "need_resize": need_resize if 'need_resize' in locals() else False,
        "filename": file_record.file_name,
        "section_count": file_metadata['section_count']
    }


@router.get("/{file_id}")
async def download_file(
        file_id: str,
        request: Request,
        db: Session = Depends(get_db)
):
    """
    获取文件（支持中文等非 ASCII 文件名，支持 Range 请求）
    """
    # 1. 查询文件元数据
    file_record = file_repo.get_file_by_web_id(db, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 2. 获取分片信息
    sections = file_repo.get_file_sections(db, file_record.id)
    if not sections:
        raise HTTPException(status_code=404, detail="文件分片缺失")

    # 3. 计算文件总大小
    total_size = 0
    section_sizes = []
    for section in sorted(sections, key=lambda x: x.part_index):
        chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
        if chunk_path.exists():
            size = os.path.getsize(chunk_path)
            total_size += size
            section_sizes.append((section, size))
        else:
            raise HTTPException(status_code=404, detail="文件分片丢失")

    # 4. 处理 Range 请求
    range_header = request.headers.get("range")
    if range_header:
        # 解析 Range 请求头，格式: "bytes=start-end"
        try:
            start, end = parse_range_header(range_header, total_size)
            size = end - start + 1

            # 根据文件扩展名确定 MIME 类型
            media_type = get_media_type(file_record.file_name)

            # 定义流式生成器（只返回请求的字节范围）
            def range_stream():
                current_pos = 0
                try:
                    for section, section_size in section_sizes:
                        section_start = current_pos
                        section_end = current_pos + section_size - 1

                        # 如果请求的范围在当前分片中
                        if start <= section_end and end >= section_start:
                            chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
                            if not chunk_path.exists():
                                raise FileNotFoundError("文件分片丢失")

                            with open(chunk_path, 'rb') as f:
                                # 跳过不需要的部分
                                skip = max(0, start - section_start)
                                read_size = min(end - section_start + 1, section_size - skip)
                                if skip > 0:
                                    f.seek(skip)
                                yield f.read(read_size)

                        current_pos += section_size
                except Exception as e:
                    raise RuntimeError(f"文件读取失败: {e}")

            # 安全编码文件名
            from urllib.parse import quote
            safe_filename = quote(file_record.file_name, safe='')

            # 返回 206 Partial Content
            return StreamingResponse(
                range_stream(),
                status_code=206,
                media_type=media_type,
                headers={
                    "Content-Range": f"bytes {start}-{end}/{total_size}",
                    "Content-Length": str(size),
                    "Accept-Ranges": "bytes",
                    "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}"
                }
            )
        except Exception as e:
            # Range 解析失败，返回整个文件
            pass

    # 5. 不支持 Range 或没有 Range 请求，返回整个文件
    def full_stream():
        try:
            for section, section_size in section_sizes:
                chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
                if not chunk_path.exists():
                    raise FileNotFoundError("文件分片丢失")
                with open(chunk_path, 'rb') as f:
                    yield f.read()
        except Exception as e:
            raise RuntimeError(f"文件读取失败: {e}")

    # 根据文件扩展名确定 MIME 类型
    media_type = get_media_type(file_record.file_name)

    # 安全编码文件名
    from urllib.parse import quote
    safe_filename = quote(file_record.file_name, safe='')
    headers = {
        "Content-Length": str(total_size),
        "Accept-Ranges": "bytes",
        "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}"
    }

    return StreamingResponse(
        full_stream(),
        media_type=media_type,
        headers=headers
    )


def parse_range_header(range_header: str, total_size: int) -> tuple[int, int]:
    """解析 Range 请求头"""
    if not range_header.startswith("bytes="):
        raise ValueError("Invalid range header")

    range_spec = range_header[6:]  # 去掉 "bytes="
    parts = range_spec.split("-")

    if len(parts) != 2:
        raise ValueError("Invalid range format")

    start_str = parts[0]
    end_str = parts[1]

    # 处理 "bytes=0-" 格式（从开始到结束）
    if start_str == "" and end_str == "":
        return 0, total_size - 1

    # 处理 "bytes=100-" 格式（从100到结束）
    if end_str == "":
        start = int(start_str)
        return start, total_size - 1

    # 处理 "bytes=-100" 格式（最后100字节）
    if start_str == "":
        end = total_size - 1
        start = max(0, total_size - int(end_str))
        return start, end

    # 处理 "bytes=100-200" 格式
    start = int(start_str)
    end = int(end_str)

    # 边界检查
    if start >= total_size:
        raise ValueError("Start position exceeds file size")

    if end >= total_size:
        end = total_size - 1

    if start > end:
        raise ValueError("Start position exceeds end position")

    return start, end


def get_media_type(filename: str) -> str:
    """根据文件扩展名返回 MIME 类型"""
    filename_lower = filename.lower()
    if filename_lower.endswith('.mp4'):
        return "video/mp4"
    elif filename_lower.endswith('.webm'):
        return "video/webm"
    elif filename_lower.endswith('.mov'):
        return "video/quicktime"
    elif filename_lower.endswith('.avi'):
        return "video/x-msvideo"
    elif filename_lower.endswith('.flv'):
        return "video/x-flv"
    elif filename_lower.endswith('.mkv'):
        return "video/x-matroska"
    elif filename_lower.endswith('.m4v'):
        return "video/mp4"
    elif filename_lower.endswith('.wmv'):
        return "video/x-ms-wmv"
    elif filename_lower.endswith('.jpg') or filename_lower.endswith('.jpeg'):
        return "image/jpeg"
    elif filename_lower.endswith('.png'):
        return "image/png"
    elif filename_lower.endswith('.gif'):
        return "image/gif"
    elif filename_lower.endswith('.webp'):
        return "image/webp"
    elif filename_lower.endswith('.svg'):
        return "image/svg+xml"
    elif filename_lower.endswith('.pdf'):
        return "application/pdf"
    else:
        return "application/octet-stream"


@router.delete("/{file_id}")
def delete_file(file_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        删除文件
    """
    file_info = file_repo.get_file_by_web_id(db, file_id)
    if not file_info:
        raise HTTPException(status_code=404, detail="文件不存在")

    is_owner = (file_info.sender_id == current_user.id)
    is_admin = group_repo.is_user_admin(db, current_user.id)
    if not (is_owner or is_admin):
        raise HTTPException(status_code=403, detail="无权限删除文件")

    sections = file_repo.get_file_sections(db, file_info.id)
    for section in sections:
        file_path = file_util.get_chunk_path(section.folder, section.file_key)
        if os.path.exists(file_path):
            os.remove(file_path)
    file_repo.delete_file(db, file_info.id)
    return {"message": "success"}
