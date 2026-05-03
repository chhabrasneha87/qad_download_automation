
from playwright.sync_api import Page, Locator, expect

# def wait_clickable(locator: Locator) -> Locator:
#     locator.wait_for(state="visible", timeout=10000)
#     expect(locator).to_be_enabled(timeout=10000)
#     locator.click(trial=True)
#     return locator


# def select_kendo_option(dropdown: Locator, option_text: str) -> None:
#     page = dropdown.page

#     wait_clickable(dropdown).click()

#     option = page.get_by_role("option", name=option_text, exact=True)
#     option.wait_for(state="visible", timeout=10000)
#     option.click(timeout=10000)



def wait_for_qad_grid_ready(page: Page,timeout_ms: int):
    # 1. spinner gone
    #page.locator(".k-loading-mask").wait_for(state="hidden", timeout=timeout_ms)

    # 2. UI ready
    quick_search = page.locator("#tbQuickSearch_BrowseDataGrid")
    quick_search.wait_for(state="visible", timeout=timeout_ms)
    expect(quick_search).to_be_enabled()
    quick_search.click(trial=True)

    # 3. optional: rows present
    rows = page.locator(".qViewListPane table tbody tr")
    rows.first.wait_for(state="visible", timeout=timeout_ms)