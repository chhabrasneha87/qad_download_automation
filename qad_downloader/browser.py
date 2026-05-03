from __future__ import annotations

from pathlib import Path
from playwright.sync_api import BrowserContext, Page, Playwright, sync_playwright


def connect_cdp(
    cdp_url: str,
    download_dir: Path,
) -> tuple[Playwright, BrowserContext, Page]:
    """Connect to an already-running Chrome/Edge launched with --remote-debugging-port.

    The browser must be started once by the user (see start_browser.bat).
    All existing session cookies and logins are preserved — no re-authentication needed.
    """
    download_dir.mkdir(parents=True, exist_ok=True)

    playwright = sync_playwright().start()
    browser = playwright.chromium.connect_over_cdp(cdp_url)

    # Reuse the first context (carries the user's existing session/cookies)
    context = browser.contexts[0] if browser.contexts else browser.new_context()

    # Reuse an existing non-blank page if available, otherwise open a new tab.
    # Avoids leaving an about:blank tab in the user's browser.
    existing = [p for p in context.pages if p.url not in ("about:blank", "")]
    page = context.new_page()
    #page = existing[0] if existing else context.new_page()

    # Align Playwright's viewport model with the actual window size.
    # Without this, CDP-connected browsers report element positions that Playwright
    # incorrectly considers "outside the viewport", causing click timeouts.
    try:
        window_size = page.evaluate("({ w: window.innerWidth, h: window.innerHeight })")
        page.set_viewport_size({"width": window_size["w"], "height": window_size["h"]})
    except Exception:
        page.set_viewport_size({"width": 1920, "height": 945})

    # Set download directory via CDP so files land where we expect
    cdp = context.new_cdp_session(page)
    cdp.send("Browser.setDownloadBehavior", {
        "behavior": "allow",
        "downloadPath": str(download_dir.resolve()),
        "eventsEnabled": True,
    })
    cdp.detach()

    return playwright, context, page


def launch_persistent_context(
    user_data_dir: Path,
    download_dir: Path,
    headless: bool = False,
    channel: str | None = None,
) -> tuple[Playwright, BrowserContext, Page]:
    """Launch a persistent browser profile so SSO cookies survive between runs."""
    user_data_dir.mkdir(parents=True, exist_ok=True)
    download_dir.mkdir(parents=True, exist_ok=True)

    playwright = sync_playwright().start()
    kwargs = {
        "user_data_dir": str(user_data_dir),
        "headless": headless,
        "accept_downloads": True,
        "downloads_path": str(download_dir),
        "viewport": None,
        "args": [
            "--start-maximized",
            "--window-size=1920,1080"
            "--disable-blink-features=AutomationControlled",
        ],
    }
    if channel:
        kwargs["channel"] = channel

    context = playwright.chromium.launch_persistent_context(**kwargs)
    page = context.pages[0] if context.pages else context.new_page()
    return playwright, context, page
