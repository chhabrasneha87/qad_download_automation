from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from qad_downloader.browser import launch_persistent_context
from qad_downloader.config import load_settings
from qad_downloader.workflow import load_workflow


def wait_for_manual_login(page, qad_url: str, timeout_seconds: int) -> None:
    page.goto(qad_url, wait_until="domcontentloaded")
    print("\nBrowser opened for manual SSO login.")
    print("Complete login/MFA in the browser. When QAD WebShell home is loaded, return here.")
    input("Press Enter to continue after login is complete...")

    try:
        page.wait_for_load_state("networkidle", timeout=timeout_seconds * 1000)
    except PlaywrightTimeoutError:
        print("Continuing even though networkidle was not reached.")


def click_steps(page, selectors: list[str]) -> None:
    for selector in selectors:
        print(f"Clicking: {selector}")
        page.locator(selector).first.click(timeout=60_000)
        page.wait_for_load_state("domcontentloaded", timeout=60_000)


def download_from_selector(page, selector: str, download_dir: Path, timeout_seconds: int, filename_prefix: str | None) -> Path:
    print(f"Waiting for download from selector: {selector}")
    with page.expect_download(timeout=timeout_seconds * 1000) as download_info:
        page.locator(selector).first.click(timeout=60_000)

    download = download_info.value
    suggested = download.suggested_filename or "qad_download"

    if filename_prefix:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suggested = f"{filename_prefix}_{timestamp}_{suggested}"

    target = download_dir / suggested
    download.save_as(str(target))
    print(f"Downloaded: {target.resolve()}")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Download files from QAD WebShell using Playwright.")
    parser.add_argument("--manual-login", action="store_true", help="Pause for manual SSO login before running steps.")
    parser.add_argument("--click", action="append", default=[], help="Selector to click before downloading. Repeatable.")
    parser.add_argument("--download-selector", help="Selector that triggers the file download.")
    parser.add_argument("--filename-prefix", help="Optional prefix for downloaded file names.")
    parser.add_argument("--workflow", help="Path to JSON workflow file.")
    parser.add_argument("--channel", choices=["chrome", "msedge"], help="Use installed browser channel instead of bundled Chromium.")
    parser.add_argument("--reset-profile", action="store_true", help="Delete saved browser profile before launch.")
    args = parser.parse_args()

    settings = load_settings()

    if args.reset_profile and settings.user_data_dir.exists():
        shutil.rmtree(settings.user_data_dir)
        print(f"Removed browser profile: {settings.user_data_dir}")

    clicks = list(args.click)
    download_selector = args.download_selector
    filename_prefix = args.filename_prefix

    if args.workflow:
        workflow = load_workflow(args.workflow)
        clicks.extend(workflow.clicks)
        download_selector = download_selector or workflow.download_selector
        filename_prefix = filename_prefix or workflow.filename_prefix

    playwright, context, page = launch_persistent_context(
        user_data_dir=settings.user_data_dir,
        download_dir=settings.download_dir,
        headless=settings.headless,
        channel=args.channel,
    )

    try:
        if args.manual_login:
            wait_for_manual_login(page, settings.qad_url, settings.login_timeout_seconds)
        else:
            page.goto(settings.qad_url, wait_until="domcontentloaded")

        click_steps(page, clicks)

        if download_selector:
            download_from_selector(
                page=page,
                selector=download_selector,
                download_dir=settings.download_dir,
                timeout_seconds=settings.download_timeout_seconds,
                filename_prefix=filename_prefix,
            )
        else:
            print("No --download-selector provided. Browser session/profile is ready.")
            print("Use --manual-login first, then rerun with selectors or a workflow JSON.")
    finally:
        context.close()
        playwright.stop()


if __name__ == "__main__":
    main()
