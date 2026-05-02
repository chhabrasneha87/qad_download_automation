from pathlib import Path
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os


class Settings(BaseModel):
    qad_url: str = Field(default="https://hsio.qad.com/clouderp/#/view/webshell/home")
    download_dir: Path = Field(default=Path("downloads"))
    output_dir: Path = Field(default=Path("output"))
    user_data_dir: Path = Field(default=Path(".browser-profile"))
    headless: bool = Field(default=False)
    login_timeout_seconds: int = Field(default=300)
    download_timeout_seconds: int = Field(default=120)


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        qad_url=os.getenv("QAD_URL", Settings.model_fields["qad_url"].default),
        download_dir=Path(os.getenv("DOWNLOAD_DIR", "downloads")),
        output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
        user_data_dir=Path(os.getenv("USER_DATA_DIR", ".browser-profile")),
        headless=_bool(os.getenv("HEADLESS"), False),
        login_timeout_seconds=int(os.getenv("LOGIN_TIMEOUT_SECONDS", "300")),
        download_timeout_seconds=int(os.getenv("DOWNLOAD_TIMEOUT_SECONDS", "120")),
    )
