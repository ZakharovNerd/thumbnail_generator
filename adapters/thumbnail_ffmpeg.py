import subprocess
from thumbnail_service.shared.config import FFMPEG_FRAME_SECOND
from thumbnail_service.domain.models import IProcess, IThumbnailProcessFactory


class FFmpegProcess(IProcess):
    def __init__(self, process: subprocess.Popen):
        self.process = process
        self._stderr = None

    def kill(self):
        self.process.kill()

    def wait_for_completion(self) -> int:
        _, stderr = self.process.communicate()
        self._stderr = stderr.decode("utf-8") if stderr else ""
        return self.process.returncode

    def get_stderr(self) -> str:
        return self._stderr or ""


def start_thumbnail_process(video_path: str, output_path: str) -> FFmpegProcess:
    """Start a non-blocking ffmpeg process to extract a single frame."""
    cmd = [
        "ffmpeg",
        "-y",  # overwrite
        "-ss", f"00:00:{FFMPEG_FRAME_SECOND:02d}",
        "-i", video_path,
        "-frames:v", "1",
        "-q:v", "2",
        output_path,
    ]
    process = subprocess.Popen(
        cmd,
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
    )
    return FFmpegProcess(process)


class FFmpegProcessFactory(IThumbnailProcessFactory):
    def start(self, video_path: str, output_path: str) -> IProcess:
        return start_thumbnail_process(video_path, output_path)


