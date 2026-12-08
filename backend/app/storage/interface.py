"""
Object-storage-compatible abstraction (section 71/6).
LocalStorage implements this for dev; swap in an S3/MinIO-backed
implementation later without touching calling code.
"""
from abc import ABC, abstractmethod
from typing import BinaryIO


class StorageBackend(ABC):
    @abstractmethod
    def save(self, key: str, file_obj: BinaryIO) -> str:
        """Persist file_obj under key. Returns the storage key/path used."""

    @abstractmethod
    def get_path(self, key: str) -> str:
        """Return a filesystem-resolvable (or signed-URL) path for the stored key."""

    @abstractmethod
    def delete(self, key: str) -> None:
        ...

    @abstractmethod
    def exists(self, key: str) -> bool:
        ...
