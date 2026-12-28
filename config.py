import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    bot_token: str
    data_file: Path

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        token = os.getenv("BOT_TOKEN", "").strip()
        data_file = Path(
            os.getenv("DATA_FILE", "names_data.json")
        ).expanduser()
        return cls(bot_token=token, data_file=data_file)
