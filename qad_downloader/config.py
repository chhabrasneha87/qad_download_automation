from pathlib import Path
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os


class Settings(BaseModel):
    qad_url: str = Field(default="https://hsio.qad.com/clouderp/") #"https://hsio.qad.com/clouderp/#/view/webshell/home")
    revenue_url: str = Field(default="https://hsio.qad.com/clouderp/#/view/qracore/browses/list?browseId=urn:browse:mfg:AH006")
    backlog_url: str = Field(default="https://hsio.qad.com/clouderp/#/view/qracore/browses/list?browseId=urn:browse:mfg:hf012")
    gl_transaction_url: str = Field(default="https://hsio.qad.com/clouderp/#/view/qracore/browses/list?viewMetaUri=urn:view:meta:com.qad.erp.financials.bPosting.SelectPostingLineBrowse")

    download_dir: Path = Field(default=Path("downloads"))
    output_dir: Path = Field(default=Path("output"))
    user_data_dir: Path = Field(default=Path(".browser-profile"))

    headless: bool = Field(default=False)

    login_timeout_seconds: int = Field(default=300)
    download_timeout_seconds: int = Field(default=120)

    revenue_page_loading_timeout_seconds: int = Field(default=30)

    backlog_page_loading_timeout_seconds: int = Field(default=180)
    backlog_export_wait_timeout_seconds: int = Field(default=300)

    gl_transaction_page_loading_timeout_seconds: int = Field(default=180)
    gl_transaction_export_wait_timeout_seconds: int = Field(default=300)


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_settings() -> Settings:
    load_dotenv()

    return Settings(
        qad_url=os.getenv("QAD_URL", Settings.model_fields["qad_url"].default),
        revenue_url=os.getenv("QAD_REVENUE_URL", Settings.model_fields["revenue_url"].default),
        backlog_url=os.getenv("QAD_BACKLOG_URL", Settings.model_fields["backlog_url"].default),
        gl_transaction_url=os.getenv(
            "QAD_GL_TRANSACTION_URL",
            Settings.model_fields["gl_transaction_url"].default,
        ),

        download_dir=Path(os.getenv("DOWNLOAD_DIR", "downloads")),
        output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
        user_data_dir=Path(os.getenv("USER_DATA_DIR", ".browser-profile")),

        headless=_bool(os.getenv("HEADLESS"), False),

        login_timeout_seconds=int(os.getenv("LOGIN_TIMEOUT_SECONDS", "300")),
        download_timeout_seconds=int(os.getenv("DOWNLOAD_TIMEOUT_SECONDS", "120")),

        revenue_page_loading_timeout_seconds=int(
            os.getenv(
                "REVENUE_PAGE_LOADING_TIMEOUT_SECONDS",
                str(Settings.model_fields["revenue_page_loading_timeout_seconds"].default),
            )
        ),

        backlog_page_loading_timeout_seconds=int(
            os.getenv(
                "BACKLOG_PAGE_LOADING_TIMEOUT_SECONDS",
                str(Settings.model_fields["backlog_page_loading_timeout_seconds"].default),
            )
        ),
        backlog_export_wait_timeout_seconds=int(
            os.getenv(
                "BACKLOG_EXPORT_WAIT_TIMEOUT_SECONDS",
                str(Settings.model_fields["backlog_export_wait_timeout_seconds"].default),
            )
        ),

        gl_transaction_page_loading_timeout_seconds=int(
            os.getenv(
                "GL_TRANSACTION_PAGE_LOADING_TIMEOUT_SECONDS",
                str(Settings.model_fields["gl_transaction_page_loading_timeout_seconds"].default),
            )
        ),
        gl_transaction_export_wait_timeout_seconds=int(
            os.getenv(
                "GL_TRANSACTION_EXPORT_WAIT_TIMEOUT_SECONDS",
                str(Settings.model_fields["gl_transaction_export_wait_timeout_seconds"].default),
            )
        ),
    )