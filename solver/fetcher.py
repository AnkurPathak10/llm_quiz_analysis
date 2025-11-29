from contextlib import contextmanager
from playwright.sync_api import sync_playwright


@contextmanager
def chromium_page():
    """
    Context manager to get a Playwright Chromium page.
    Closes browser automatically.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            yield page
        finally:
            browser.close()


def load_quiz_page(url: str, timeout_ms: int = 60000) -> dict:
    """
    Loads the given URL with a headless browser and returns:
    - html: full page HTML
    - text: body innerText
    """
    with chromium_page() as page:
        page.goto(url, wait_until="networkidle", timeout=timeout_ms)
        html = page.content()
        text = page.inner_text("body")
    return {"html": html, "text": text}
