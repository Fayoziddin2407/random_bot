import json
import logging
import os
import threading
from pathlib import Path
from typing import Iterable


logger = logging.getLogger(__name__)


class NameStore:
    def __init__(self, data_file: Path) -> None:
        self.data_file = data_file
        self._lock = threading.RLock()
        self._data = self._load()

    def _load(self) -> dict[str, list[str]]:
        if not self.data_file.exists():
            return {}

        try:
            with self.data_file.open("r", encoding="utf-8") as file:
                result = json.load(file)
        except (json.JSONDecodeError, OSError):
            logger.exception("Ma'lumotlarni yuklashda xato: %s", self.data_file)
            return {}

        if not isinstance(result, dict):
            return {}

        return {
            str(user_id): names
            for user_id, names in result.items()
            if isinstance(names, list)
            and all(isinstance(name, str) for name in names)
        }

    def get_names(self, user_id: int) -> list[str]:
        with self._lock:
            return list(self._data.setdefault(str(user_id), []))

    def add_names(self, user_id: int, names: Iterable[str]) -> tuple[int, int]:
        with self._lock:
            key = str(user_id)
            current = self._data.setdefault(key, [])
            added = 0
            duplicates = 0

            for name in names:
                if any(existing.casefold() == name.casefold() for existing in current):
                    duplicates += 1
                else:
                    current.append(name)
                    added += 1

            self._save()
            return added, duplicates

    def remove_name(self, user_id: int, name: str) -> str | None:
        with self._lock:
            names = self._data.setdefault(str(user_id), [])
            found = next(
                (
                    existing
                    for existing in names
                    if existing.casefold() == name.casefold()
                ),
                None,
            )
            if found is None:
                return None

            names.remove(found)
            self._save()
            return found

    def clear(self, user_id: int) -> None:
        with self._lock:
            self._data[str(user_id)] = []
            self._save()

    def _save(self) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        temp_file = self.data_file.with_name(
            f".{self.data_file.name}.{os.getpid()}.tmp"
        )

        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(self._data, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())

        temp_file.replace(self.data_file)
