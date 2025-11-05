import os


def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def log_info(msg: str):
    print(f"🟢 {msg}")


def log_error(msg: str):
    print(f"🔴 {msg}")


