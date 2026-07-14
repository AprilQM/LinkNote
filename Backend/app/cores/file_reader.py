# app/utils/file_reader.py
import asyncio
from typing import Optional, List
from pathlib import Path
from app.repositories import file_repo
from app.cores import file as file_util
from sqlalchemy.orm import Session


class FileReader:
    """文件读取工具类"""

    @staticmethod
    async def read_file_sections(
            db: Session,
            file_id: str,
            use_async: bool = True
    ) -> Optional[bytes]:
        """读取文件的所有分片数据"""
        # 查询文件记录
        file_record = file_repo.get_file_by_web_id(db, file_id)
        if not file_record:
            return None

        # 获取分片信息
        sections = file_repo.get_file_sections(db, file_record.id)
        if not sections:
            return None

        # 按分片索引排序
        sorted_sections = sorted(sections, key=lambda x: x.part_index)

        # 异步读取
        if use_async:
            loop = asyncio.get_event_loop()
            tasks = []

            for section in sorted_sections:
                chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
                if chunk_path.exists():
                    task = loop.run_in_executor(
                        None,
                        FileReader._read_chunk_sync,
                        str(chunk_path)
                    )
                    tasks.append(task)

            # 等待所有读取完成
            if tasks:
                chunks = await asyncio.gather(*tasks)
                return b''.join(chunks)
        else:
            # 同步读取
            data = bytearray()
            for section in sorted_sections:
                chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
                if chunk_path.exists():
                    with open(chunk_path, 'rb') as f:
                        data.extend(f.read())
            return bytes(data)

        return None

    @staticmethod
    def _read_chunk_sync(filepath: str) -> bytes:
        """同步读取单个分片"""
        with open(filepath, 'rb') as f:
            return f.read()

    @staticmethod
    def get_file_metadata(db: Session, file_id: str):
        """获取文件元数据"""
        file_record = file_repo.get_file_by_web_id(db, file_id)
        if not file_record:
            return None

        sections = file_repo.get_file_sections(db, file_record.id)
        if not sections:
            return None

        # 计算总大小
        total_size = 0
        for section in sections:
            chunk_path = file_util.get_chunk_path(section.folder, section.file_key)
            if chunk_path.exists():
                total_size += chunk_path.stat().st_size

        return {
            'file_record': file_record,
            'sections': sections,
            'total_size': total_size,
            'section_count': len(sections)
        }


# 创建全局读取器实例
file_reader = FileReader()