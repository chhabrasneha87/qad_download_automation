from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from qad_downloader.browser import launch_persistent_context
from qad_downloader.config import load_settings
from qad_downloader.workflow import load_workflow

password = "Financefeb#2026"
qad_urls = {
    "item_site_cost": "https://hsio.qad.com/clouderp/#/view/qraview/hybridbrowse?viewMetaUri=urn:view:meta:com.qad.erp.costing.itemSiteCosts"
}



domain_item_cost_mapping = {
    "HSIOCFC, 7177": { "cost_set": "7177-STD" , "cost_set_type":"GL","filename_prefix": "HSIOCFC_ITEM_SITE_COST"}
}

def go_to_domain(page, domain_name: str):
    #check current domain
    page.locator("#workspaceListDropdown").click()

    listbox = page.locator("#workspaceList_listbox")
    listbox.wait_for(state="visible")

    listbox.locator("li").filter(has_text=domain_name).first.click()

    confirm_btn = page.locator("#qModalDialogConfirm")

    try:
        confirm_btn.wait_for(state="visible", timeout=5000)
        confirm_btn.wait_for(state="attached", timeout=5000)
        confirm_btn.click()
    except Exception:
        pass

def do_login(page):
    login_btn = page.locator("#logInBtnHSIO_Prod_SAML")

    # Wait until button is visible and enabled
    login_btn.wait_for(state="visible")

    # Click the button
    login_btn.click()

def enter_microsoft_password(page, password: str):
    password_input = page.locator("#i0118")
    password_input.wait_for(state="visible", timeout=30000)
    password_input.fill(password)

    sign_in_btn = page.locator("#idSIButton9")
    sign_in_btn.wait_for(state="visible", timeout=10000)
    sign_in_btn.click()


def set_cost_set(page, value: str):
    """
    Sets the Cost Set value.

    :param page: Playwright page
    :param value: value to enter (e.g. "STD", "ABC123")
    """

    # 1. Click the Cost Set dropdown (label area)
    cost_dropdown = page.locator("span.k-dropdown-wrap", has_text="Cost Set").filter(
        has=page.locator("span.k-input:text-is('Cost Set')")
    ).first
    cost_dropdown.wait_for(state="visible", timeout=10000)
    cost_dropdown.click()

    # Optional: if dropdown list appears, select from it
    try:
        listbox = page.locator(".k-list-container:visible")
        listbox.wait_for(timeout=3000)

        option = listbox.locator("li").filter(has_text=value)
        if option.count() > 0:
            option.first.click()
    except:
        pass  # No dropdown list → manual input mode

    # 2. Fill the input field
    input_box = page.locator("#scString1_1")
    input_box.wait_for(state="visible", timeout=10000)

    input_box.fill("")  # clear existing
    input_box.type(value, delay=50)

    # 3. Trigger blur (important for Angular forms)
    input_box.press("Tab")

def set_cost_set_type(page, value: str):
    dropdown = page.locator("span.k-dropdown-wrap").filter(has_text="GL")
    dropdown.wait_for(state="visible", timeout=10000)
    dropdown.click()

    listbox = page.locator(".k-list-container:visible")
    listbox.wait_for(state="visible", timeout=5000)

    option = listbox.locator("li").filter(has_text=value)
    option.first.wait_for(state="visible", timeout=5000)
    option.first.click()

def click_item_cost_search(page):
    search_btn = page.locator("#btnSaveSearchCond")

    search_btn.wait_for(state="visible", timeout=10000)
    search_btn.click()
    page.wait_for_timeout(timeout=10000)

def click_item_cost_modal_export(page):
    page.locator("#qMoreToolbarButton").wait_for(state="visible", timeout=10000)
    page.locator("#qMoreToolbarButton").click()

    page.locator("#browseExportButton").wait_for(state="visible", timeout=10000)
    page.locator("#browseExportButton").click()

    # Wait for Export modal
    modal_title = page.locator("#kendoWindowChildTitle #titleText")
    modal_title.wait_for(state="visible", timeout=15000)

    print("Export modal opened:", modal_title.inner_text())



def click_export_modal_button(page, button_text: str):
    modal = page.locator("#kendoWindowChildTitle").locator("..")

    button = modal.locator("button, a").filter(has_text=button_text)
    button.first.wait_for(state="visible", timeout=10000)
    button.first.click()


    
def export_item_site_cost_data(page, domain: str):
    print("click more")

    page.locator("#qMoreToolbarButton").wait_for(state="visible", timeout=10000)
    page.locator("#qMoreToolbarButton").click(force=True)

    print("click export")

    page.locator("#browseExportButton").wait_for(state="visible", timeout=10000)
    page.locator("#browseExportButton").click(force=True)

    print("waiting for export modal")

    ctx = get_export_context(page)
    for i, frame in enumerate(page.frames):
        print(i, frame.url)

    file_input = ctx.locator("#browseExportDialog_fileNameInput")
    file_input.wait_for(state="visible", timeout=15000)

    filename = domain_item_cost_mapping[domain]["filename_prefix"]

    file_input.fill("")
    file_input.type(filename, delay=50)
    file_input.press("Tab")

    export_btn = ctx.locator("#browseExportBtnExport")
    export_btn.wait_for(state="visible", timeout=10000)
    export_btn.click(force=True)

    print("export submitted")

def get_export_context(page):
    # First check main page
    if page.locator("#browseExportDialog_fileNameInput").count() > 0:
        return page

    # Then check iframes
    for frame in page.frames:
        try:
            if frame.locator("#browseExportDialog_fileNameInput").count() > 0:
                return frame
        except Exception:
            pass

    raise Exception("Export modal not found in page or frames")

def go_to_item_site_cost(page,domain: str):
    print("Item Site Cost URL")
    item_site_cost_url = qad_urls["item_site_cost"]
    page.goto(item_site_cost_url,wait_until="domcontentloaded")
    page.wait_for_timeout(500)
    cost_set_value = domain_item_cost_mapping[domain]["cost_set"]
    print(f"Item Cost: Cost Set Value {domain} : {cost_set_value}")
    #cost_set_type_value = domain_item_cost_mapping[domain]["cost_set_type"]
    set_cost_set(page,cost_set_value)
    page.wait_for_timeout(500)
    click_item_cost_search(page)
    #set_cost_set_type(page,cost_set_type_value)
    page.wait_for_timeout(500)
    export_item_site_cost_data(page,domain)



def main() -> None:

    parser = argparse.ArgumentParser(description="Download files from QAD WebShell using Playwright.")
    parser.add_argument("--channel", choices=["chrome", "msedge"], help="Use installed browser channel instead of bundled Chromium.")

    settings = load_settings()
    args = parser.parse_args()



    playwright, context, page = launch_persistent_context(
        user_data_dir=settings.user_data_dir,
        download_dir=settings.download_dir,
        headless=settings.headless,
        channel=args.channel,
    )
    page.goto(settings.qad_url, wait_until="domcontentloaded")
    print("do login")
    #check if login is required
    page_tile = page.title()
    print(page_tile)
    if "Sneha Chhabra" not in page_tile: 
        try:
            do_login(page)
            enter_microsoft_password(page,password=password)
            context.storage_state(path="auth.json")
        except:
            print("Unable to login")
            #exit(0)
    else:
        print("Already logged in ")
        


    domain_list = ["HSIOCFC, 7177","HSIOIN, BU7136"]
    print("go to domain")
    try:
        domain = domain_list[0]
        go_to_domain(page,domain)
        print("completed going to domain")
        go_to_item_site_cost(page,domain)
        print("completed going to item site cost")
    except Exception as e:
        print(e)
        pass
    print("loaded...")
    #page.close()
    context.close()
    
    #playwright.stop()


    # try:
    #     if args.manual_login:
    #         wait_for_manual_login(page, settings.qad_url, settings.login_timeout_seconds)
    #     else:
    #         page.goto(settings.qad_url, wait_until="domcontentloaded")

    #     click_steps(page, clicks)

    #     if download_selector:
    #         download_from_selector(
    #             page=page,
    #             selector=download_selector,
    #             download_dir=settings.download_dir,
    #             timeout_seconds=settings.download_timeout_seconds,
    #             filename_prefix=filename_prefix,
    #         )
    #     else:
    #         print("No --download-selector provided. Browser session/profile is ready.")
    #         print("Use --manual-login first, then rerun with selectors or a workflow JSON.")
    # finally:
    #     context.close()
    #     playwright.stop()


if __name__ == "__main__":
    main()
