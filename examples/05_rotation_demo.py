"""
05 — IP rotation demo: trigger a manual rotation and observe the new IP.

How rotation works on a 4G mobile proxy:
- The IP is assigned by the carrier, not the proxy provider.
- "Rotation" = the SIM disconnects from the cell tower and reconnects, getting
  a fresh IP from the carrier's CGNAT pool.
- HexaProxy exposes this via an HTTP API. Replace the URL/headers below with
  the actual endpoint from your dashboard.

This script:
1. Prints the current IP
2. Triggers a rotation
3. Waits for the SIM to reconnect (~5–15 seconds)
4. Prints the new IP and confirms the ASN/country are the same
"""

import os
import time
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

API_KEY = os.getenv("HEXAPROXY_API_KEY", "demo_key")
ROTATE_ENDPOINT = "https://hexaproxy.tech/api/rotate"  # placeholder — see your dashboard


def get_ip_info():
    r = requests.get("https://ipinfo.io/json", proxies=PROXIES, timeout=15)
    r.raise_for_status()
    return r.json()


def trigger_rotation():
    r = requests.post(
        ROTATE_ENDPOINT,
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def wait_for_new_ip(old_ip: str, timeout: int = 30) -> dict:
    """Poll until the IP changes or we time out."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            info = get_ip_info()
            if info.get("ip") != old_ip:
                return info
        except requests.RequestException:
            pass  # SIM may be mid-reconnect, just retry
        time.sleep(2)
    raise TimeoutError(f"IP did not change within {timeout}s")


if __name__ == "__main__":
    before = get_ip_info()
    print(f"Before:  {before['ip']} — {before.get('org')}")

    print("Rotating...")
    trigger_rotation()

    after = wait_for_new_ip(before["ip"])
    print(f"After:   {after['ip']} — {after.get('org')}")

    same_carrier = before.get("org", "").split()[0] == after.get("org", "").split()[0]
    same_country = before.get("country") == after.get("country")
    print(f"Same carrier ASN: {same_carrier}")
    print(f"Same country:     {same_country}")
