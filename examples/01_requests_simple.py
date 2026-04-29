"""
01 — requests + HexaProxy: basic GET and POST through a 4G mobile proxy.

Demonstrates:
- HTTP basic-auth proxy URL formatting
- Verifying you're going through the proxy (ipinfo.io)
- Confirming the carrier ASN matches what HexaProxy assigned (Orange / SFR / etc.)
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

PROXY_URL = (
    f"http://{os.getenv('HEXAPROXY_USER', 'demo_user')}:"
    f"{os.getenv('HEXAPROXY_PASS', 'demo_pass')}@"
    f"{os.getenv('HEXAPROXY_HOST', 'gateway.hexaproxy.tech')}:"
    f"{os.getenv('HEXAPROXY_PORT', '8000')}"
)

PROXIES = {"http": PROXY_URL, "https": PROXY_URL}


def check_ip():
    """Print the IP and ASN you're going out from."""
    r = requests.get("https://ipinfo.io/json", proxies=PROXIES, timeout=15)
    r.raise_for_status()
    info = r.json()
    print(f"IP:       {info.get('ip')}")
    print(f"ASN/Org:  {info.get('org')}")
    print(f"City:     {info.get('city')}")
    print(f"Country:  {info.get('country')}")


def fetch(url: str) -> str:
    """Fetch any URL through the proxy."""
    r = requests.get(url, proxies=PROXIES, timeout=30, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36"
    })
    r.raise_for_status()
    return r.text


if __name__ == "__main__":
    print("=== Verifying outbound IP ===")
    check_ip()
    print("\n=== Fetching example.com ===")
    html = fetch("https://example.com")
    print(html[:200] + "...")
