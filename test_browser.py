
from browser import open_instagram_dm, close_browser

recipient = input("Recipient username: ")

try:
    page = open_instagram_dm(
        recipient,
        "Testing my Instagram scheduler!"
    )

    input("Review the prepared message. Press Enter to close browser...")

finally:
    close_browser()
