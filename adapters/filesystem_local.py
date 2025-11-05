import os
from pathlib import Path
from typing import List
from thumbnail_service.domain.models import FileInfo, IFileSystem
from thumbnail_service.shared.config import VIDEO_EXTENSIONS


class LocalFileSystem(IFileSystem):
    """Local filesystem implementation."""

    def list_files(self, path: str) -> List[str]:
        all_files: List[str] = []
        for root, dirs, files in os.walk(path):
            for filename in files:
                all_files.append(os.path.join(root, filename))
        return all_files

    def open_file(self, path: str) -> FileInfo:
        stat = os.stat(path)
        return FileInfo(
            name=os.path.basename(path),
            permissions=stat.st_mode,
            size=stat.st_size,
            is_directory=os.path.isdir(path),
            modified_time=stat.st_mtime,
        )

    def is_video_file(self, path: str) -> bool:
        return Path(path).suffix.lower() in VIDEO_EXTENSIONS

    def get_filename(self, path: str) -> str:
        return Path(path).stem

 
