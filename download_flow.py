import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://hsio.qad.com/clouderp/resources/login.jsp#/view/webshell/home")
    page.get_by_role("button", name="Sign In with HSIO_Prod_SAML").click()
    page.get_by_role("textbox", name="Enter your email, phone, or").click()
    page.get_by_role("textbox", name="Enter your email, phone, or").fill("snehac@amphenol-hsio.com")
    page.get_by_role("button", name="Next").click()
    page.get_by_role("textbox", name="Enter the password for snehac").click()
    page.get_by_role("textbox", name="Enter the password for snehac").fill("Financefeb#2026")
    page.get_by_role("button", name="Sign in").click()
    page.goto("https://hsio.qad.com/clouderp/#/view/webshell/home")
    page.locator("#workspaceListDropdown").get_by_label("select").click()
    page.get_by_role("option", name="HSIOCAN,").click()
    page.get_by_role("button", name="Confirm").click()
    page.locator("#webshellMenu_menuSearchButton").click()
    page.get_by_role("textbox", name="Menu Search").fill("item site")
    page.get_by_role("link", name="Item Site Costs ").click()
    page.locator("#scString1_1").click()
    page.locator("#scString1_1_lookup").click()
    page.locator("#lookUpModalIframe").content_frame.get_by_role("gridcell", name="GL").nth(3).click()
    page.get_by_role("button", name="OK").click()
    page.locator("#btnSaveSearchCond").click()
    page.get_by_role("button", name="More").click()
    page.get_by_role("button", name="Export").click()
    page.locator("#toRuleThemAll").content_frame.locator("#browseExportDialog_fileNameInput").click()
    page.locator("#toRuleThemAll").content_frame.locator("#browseExportDialog_fileNameInput").fill("test")
    page.locator("#toRuleThemAll").content_frame.get_by_role("button", name="Export").click()
    page.locator("#inboxButton").click()
    page.get_by_text("Notifications (20)").click()
    page.get_by_role("link", name="test").click()
    page.get_by_role("link", name="test").click()
    page.get_by_role("link", name="test").click()
    page.get_by_role("link", name="test").click()
    page.locator("#btnCloseInboxDialog").first.click()
    page.locator(".k-dropdown-wrap.k-state-default.k-state-hover > .k-select > .k-icon").click()
    page.get_by_role("option", name="HSIOCFC,").click()
    page.get_by_role("button", name="Confirm").click()
    page.close()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
