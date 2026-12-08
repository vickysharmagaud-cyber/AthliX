import re
import uuid


def sanitize_filename(filename: str) -> str:
    name = re.sub(r"[^a-zA-Z0-9_.-]", "_", filename)
    return name[-150:]  # avoid absurdly long names


def generate_storage_key(player_id: int, original_filename: str, subdir: str = "original") -> str:
    ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else "mp4"
    unique = uuid.uuid4().hex
    return f"{subdir}/player_{player_id}/{unique}.{ext}"
