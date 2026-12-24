import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STORAGE_ROOT = Path(os.getenv("LOCAL_STORAGE_DIR", str(PROJECT_ROOT / "local_storage"))).expanduser().resolve()
STORAGE_ROOT.mkdir(parents=True, exist_ok=True)


def storage_path(key: str) -> Path:
    candidate = (STORAGE_ROOT / key).resolve()
    if not candidate.is_relative_to(STORAGE_ROOT):
        raise ValueError("Invalid storage path")
    return candidate


def save_file(key: str, content: bytes) -> Path:
    destination = storage_path(key)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    return destination


def read_file(key: str) -> Path:
    path = storage_path(key)
    if not path.is_file():
        raise FileNotFoundError(key)
    return path


def delete_file(key: str) -> bool:
    """Delete a stored object and return whether a file was removed."""
    path = storage_path(key)
    try:
        path.unlink()
    except FileNotFoundError:
        return False
    # Remove empty parent directories, but never remove STORAGE_ROOT itself.
    parent = path.parent
    while parent != STORAGE_ROOT:
        try:
            parent.rmdir()
        except OSError:
            break
        parent = parent.parent
    return True
