import os
from typing import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from thumbnail_service.domain.models import IThumbnailProcessFactory, IFileSystem, CacheRepository, CacheEntry


class ThumbnailGenerator:
    """Single-file thumbnail generator.

    Responsibility:
    - Encapsulates the logic of starting a thumbnail extraction process for one video
      and interpreting the result.
    """

    def __init__(self, process_factory: IThumbnailProcessFactory, logger: Callable[[str], None]):
        self._process_factory = process_factory
        self._log = logger

    def generate_thumbnail(self, video_path: str, output_path: str) -> bool:
        # Start the platform-specific process (infrastructure) via an abstract factory
        process = self._process_factory.start(video_path, output_path)
        # Wait for completion and interpret exit code as success/failure
        code = process.wait_for_completion()
        if code == 0:
            return True

        # Log a helpful message on failure. We log via injected logger (not print).
        self._log(f"FFmpeg failed for {video_path}: {process.get_stderr()}")
        return False


from time import perf_counter
from typing import List


class ThumbnailOrchestrator:
    """Application-level use-case that orchestrates thumbnail generation for many files.

    Why this class:
    - Business orchestration ("generate thumbnails for all videos in X") belongs in the
      application/use-case layer, not in the entrypoint (main.py). Moving this logic here
      follows Clean Architecture dependency rules: the outer layers (adapters/entrypoints)
      only provide implementations for interfaces and wire dependencies.
    - Keeping orchestration here makes it testable without touching process creation or
      filesystem implementation (these are injected as interfaces).
    """

    def __init__(
        self,
        filesystem: IFileSystem,
        process_factory: IThumbnailProcessFactory,
        logger: Callable[[str], None],
        cache: CacheRepository,
        max_workers: int = 4,
    ):
        self._fs = filesystem
        # Reuse the single-file ThumbnailGenerator for each file
        self._generator = ThumbnailGenerator(process_factory, logger)
        self._log = logger
        self._cache = cache
        self._max_workers = max_workers
        self._log_lock = threading.Lock()

    def _thread_safe_log(self, message: str) -> None:
        """Thread-safe logging wrapper."""
        with self._log_lock:
            self._log(message)

    def _process_video_file(self, file_path: str, output_dir: str) -> tuple[bool, str, float]:
        """Process a single video file and return (success, file_path, elapsed_time)."""
        filename = self._fs.get_filename(file_path)
        output_path = os.path.join(output_dir, filename + ".jpg")

        info = self._fs.open_file(file_path)
        cached = self._cache.load(output_path)
        if cached and cached.video_mtime == info.modified_time and cached.video_size == info.size:
            self._thread_safe_log(f"⏭️  Skipping up-to-date thumbnail for {file_path}")
            return True, file_path, 0.0

        self._thread_safe_log(f"Generating thumbnail for {file_path}...")
        t0 = perf_counter()
        ok = self._generator.generate_thumbnail(file_path, output_path)
        elapsed = perf_counter() - t0

        if ok:
            self._thread_safe_log(f"✅ Thumbnail created for {file_path} → {output_path} in {elapsed:.2f}s")
            self._cache.save(output_path, CacheEntry(video_mtime=info.modified_time, video_size=info.size))
        else:
            self._thread_safe_log(f"❌ Failed: {file_path} after {elapsed:.2f}s")

        return ok, file_path, elapsed

    def run(self, input_dir: str, output_dir: str) -> None:
        start_total = perf_counter()
        all_files = self._fs.list_files(input_dir)
        self._log(f"Found {len(all_files)} files under {input_dir}")

        # Filter video files
        video_files = [f for f in all_files if self._fs.is_video_file(f)]
        self._log(f"Processing {len(video_files)} video files with {self._max_workers} workers")

        processed = 0
        
        # Process files in parallel
        with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
            # Submit all video files for processing
            future_to_file = {
                executor.submit(self._process_video_file, file_path, output_dir): file_path
                for file_path in video_files
            }
            
            # Process completed tasks as they finish
            for future in as_completed(future_to_file):
                try:
                    success, file_path, elapsed = future.result()
                    processed += 1
                except Exception as exc:
                    file_path = future_to_file[future]
                    self._thread_safe_log(f"❌ Exception processing {file_path}: {exc}")
                    processed += 1

        total_elapsed = perf_counter() - start_total
        self._log(f"Completed {processed} tasks in {total_elapsed:.2f}s")
