from pathlib import Path
import os
from thumbnail_service.adapters.filesystem_local import LocalFileSystem
from thumbnail_service.application.thumbnail_generator import ThumbnailGenerator, ThumbnailOrchestrator
from thumbnail_service.adapters.thumbnail_ffmpeg import FFmpegProcessFactory
from thumbnail_service.adapters.local_cache import LocalCache
from thumbnail_service.utils import ensure_dir, log_info, log_error
from thumbnail_service.config import DEFAULT_INPUT_DIR, DEFAULT_OUTPUT_DIR


def main():
    input_dir = str(DEFAULT_INPUT_DIR)
    output_dir = str(DEFAULT_OUTPUT_DIR)

    ensure_dir(output_dir)

    fs = LocalFileSystem()
    process_factory = FFmpegProcessFactory()
    cache = LocalCache()

    orchestrator = ThumbnailOrchestrator(
        filesystem=fs,
        process_factory=process_factory,
        logger=log_info,
        cache=cache,
    )


    orchestrator.run(input_dir, output_dir)


if __name__ == "__main__":
    main()
