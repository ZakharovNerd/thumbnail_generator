import json
import os
from typing import Optional
from thumbnail_service.domain.models import CacheRepository, CacheEntry


def _meta_path(output_path: str) -> str:
    return f"{output_path}.meta.json"


class LocalCache(CacheRepository):
    def load(self, output_path: str) -> Optional[CacheEntry]:
        path = _meta_path(output_path)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return CacheEntry(video_mtime=float(data.get("video_mtime", 0.0)), video_size=int(data.get("video_size", 0)))
        except Exception:
            return None

    def save(self, output_path: str, entry: CacheEntry) -> None:
        path = _meta_path(output_path)
        tmp_path = f"{path}.tmp"
        data = {"video_mtime": entry.video_mtime, "video_size": entry.video_size}
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp_path, path)


