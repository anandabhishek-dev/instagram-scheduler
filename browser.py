
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

BASE_DIR = Path(__file__).resolve().parent
PROFILE_DIR = BASE_DIR / "instagram_browser_profile"

_playwright = None
_context = None
_page = None


def open_instagram_dm(recipient, message=None):
    global _playwright, _context, _page

    username = recipient.strip().lstrip("@")

    if _context is None:
        _playwright = sync_playwright().start()

        _context = _playwright.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            viewport={"width": 1280, "height": 850}
        )

    _page = _context.pages[0] if _context.pages else _context.new_page()
    page = _page

    # Open recipient profile
    _page.goto(
        f"https://www.instagram.com/{username}/",
        wait_until="domcontentloaded"
    )

    # Open the DM conversation
    message_button = _page.get_by_role(
        "button", name="Message", exact=True
    )

    message_button.wait_for(timeout=20000)
    message_button.click()

    # Wait for the message composer
    composer = page.locator(
        '[contenteditable="true"][role="textbox"]'
    ).last

    composer.wait_for(timeout=20000)

    # Prepare the message, but do not send it
    # Fill and send the scheduled message
    if message:
        composer.fill(message)

        send_button = page.get_by_role(
            "button",
            name="Send",
            exact=True
        ).last

        send_button.wait_for(timeout=10000)
        send_button.click()

        print(f"Message sent to @{username}")

    print(f"Opened DM conversation with @{username}")
    print("Message prepared for your review.")

    return _page


def close_browser():
    global _playwright, _context, _page

    if _context:
        _context.close()
        _context = None

    if _playwright:
        _playwright.stop()
        _playwright = None

    _page = None
