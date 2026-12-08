import os
import shutil
from typing import BinaryIO

from app.storage.interface import StorageBackend


class LocalStorage(StorageBackend):
    """Filesystem-backed storage rooted at `base_dir`. Keys are always relative,
    sanitized paths — callers never choose an arbitrary absolute path (section 71)."""

    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def _resolve(self, key: str) -> str:
        safe_key = key.replace("..", "").lstrip("/")
        return os.path.join(self.base_dir, safe_key)

    def save(self, key: str, file_obj: BinaryIO) -> str:
        full_path = self._resolve(key)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "wb") as out:
            shutil.copyfileobj(file_obj, out)
        return key

    def get_path(self, key: str) -> str:
        return self._resolve(key)

    def delete(self, key: str) -> None:
        path = self._resolve(key)
        if os.path.exists(path):
            os.remove(path)

    def exists(self, key: str) -> bool:
        return os.path.exists(self._resolve(key))
