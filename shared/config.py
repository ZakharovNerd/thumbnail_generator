from pathlib import Path


VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv"}
DEFAULT_INPUT_DIR = Path("/Users/nikitazakharov/Desktop")
DEFAULT_OUTPUT_DIR = Path("/Users/nikitazakharov/Desktop/test tasks/Insightful_test_task_new/outputs")

# Configuration for ffmpeg-based extraction
FFMPEG_FRAME_SECOND = 5  # take a frame at 5th second
MAX_CONCURRENT_JOBS = 4  # reserved for future parallel execution


