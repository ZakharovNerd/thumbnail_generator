from dataclasses import dataclass
from typing import Protocol, List, Optional


@dataclass
class FileInfo:
    name: str
    permissions: int
    size: int
    is_directory: bool
    modified_time: float = 0.0


class IFileSystem(Protocol):
    def list_files(self, path: str) -> List[str]:
        ...

    def open_file(self, path: str) -> FileInfo:
        ...

    def is_video_file(self, path: str) -> bool:
        ...

    def get_filename(self, path: str) -> str:
        ...


class IProcess(Protocol):
    def kill(self):
        ...

    def wait_for_completion(self) -> int:
        ...

    def get_stderr(self) -> str:
        ...


class IThumbnailProcessFactory(Protocol):
    def start(self, video_path: str, output_path: str) -> IProcess:
        ...


@dataclass
class CacheEntry:
    video_mtime: float
    video_size: int


class CacheRepository(Protocol):
    def load(self, output_path: str) -> Optional[CacheEntry]:
        ...

    def save(self, output_path: str, entry: CacheEntry) -> None:
        ...


