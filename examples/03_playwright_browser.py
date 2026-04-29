"""
03 — Playwright + HexaProxy: headless browser scraping behind a 4G mobile IP.

Demonstrates:
- Routing all browser traffic through a proxy
- Verifying the IP from inside the browser (so anti-bot sees what you expect)
- Picking a realistic mobile-friendly user agent that matches the IP type

Run once before first use:
    playwright install chromium
"""

import os
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

PROXY_SERVER = f"http://{os.getenv('HEXAPROXY_HOST', 'gateway.hexaproxy.tech')}:{os.getenv('HEXAPROXY_PORT', '8000')}"
PROXY_USER = os.getenv("HEXAPROXY_USER", "demo_user")
PROXY_PASS = os.getenv("HEXAPROXY_PASS", "demo_pass")

MOBILE_UA = (
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            proxy={"server": PROXY_SERVER, "username": PROXY_USER, "password": PROXY_PASS},
        )
        context = browser.new_context(
            user_agent=MOBILE_UA,
            viewport={"width": 412, "height": 915},
            device_scale_factor=2.625,
            is_mobile=True,
            has_touch=True,
        )
        page = context.new_page()

        page.goto("https://ipinfo.io/json", timeout=30_000)
        print("Browser sees:", page.text_content("body"))

        page.goto("https://example.com", timeout=30_000)
        print("Title:", page.title())

        browser.close()


if __name__ == "__main__":
    main()
