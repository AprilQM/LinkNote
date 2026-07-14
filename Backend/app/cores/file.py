import os
import io
import uuid
from pathlib import Path
import threading
_folder_lock = threading.Lock()


def split_and_store_file(
    file_obj,
    chunk_size: int = 200 * 1024 * 1024,  # 200 MB
    folder_max_size: int = 10 * 1024 * 1024 * 1024  # 10 GB
):
    with _folder_lock:
        base_dir = os.getenv("FILE_STORAGE_PATH", "./files/")
        base_path = Path(base_dir)
        base_path.mkdir(parents=True, exist_ok=True)

        def get_folder_size(folder: Path) -> int:
            total = 0
            for f in folder.rglob('*'):
                if f.is_file():
                    total += f.stat().st_size
            return total

        # 找到第一个未满的子文件夹（无需排序）
        current_folder = None
        current_folder_size = 0
        for sub in base_path.iterdir():
            if sub.is_dir():
                size = get_folder_size(sub)
                if size < folder_max_size:
                    current_folder = sub
                    current_folder_size = size
                    break

        if current_folder is None:
            new_name = str(uuid.uuid4())
            current_folder = base_path / new_name
            current_folder.mkdir()
            current_folder_size = 0

        result = []
        part_index = 0

        while True:
            chunk = file_obj.read(chunk_size)
            if not chunk:
                break

            if current_folder_size + len(chunk) > folder_max_size:
                # 新建子文件夹
                new_name = str(uuid.uuid4())
                current_folder = base_path / new_name
                current_folder.mkdir()
                current_folder_size = 0

            file_uuid = str(uuid.uuid4())
            file_path = current_folder / file_uuid
            with open(file_path, 'wb') as f:
                f.write(chunk)

            result.append((part_index, file_uuid, current_folder.name))
            current_folder_size += len(chunk)
            part_index += 1

        return result


def get_chunk_path(folder_name: str, file_key: str) -> Path:
    base_dir = os.getenv("FILE_STORAGE_PATH", "./files/")
    return Path(base_dir) / folder_name / file_key
