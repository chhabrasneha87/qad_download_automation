from __future__ import annotations

from pathlib import Path
from playwright.sync_api import BrowserContext, Page, sync_playwright


def launch_persistent_context(
    user_data_dir: Path,
    download_dir: Path,
    headless: bool = False,
    channel: str | None = None,
) -> tuple[object, BrowserContext, Page]:
    """Launch a persistent browser profile so SSO cookies survive between runs."""
    user_data_dir.mkdir(parents=True, exist_ok=True)
    download_dir.mkdir(parents=True, exist_ok=True)

    playwright = sync_playwright().start()
    kwargs = {
        "user_data_dir": str(user_data_dir),
        "headless": headless,
        "accept_downloads": True,
        "downloads_path": str(download_dir),
        "viewport": {"width": 1440, "height": 950},
        "args": [
            "--start-maximized",
            "--disable-blink-features=AutomationControlled",
        ],
    }
    if channel:
        kwargs["channel"] = channel

    context = playwright.chromium.launch_persistent_context(**kwargs)
    page = context.pages[0] if context.pages else context.new_page()
    return playwright, context, page
