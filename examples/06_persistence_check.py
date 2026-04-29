"""
06 — Carrier-side IP persistence check.

4G mobile IPs are not "sticky" by configuration — they're stable by *carrier
choice*. The carrier (Orange, SFR, Free, etc.) decides when your SIM gets a
new IP, and no proxy provider can fully prevent involuntary reassignment.
That's how cellular networks work.

What you can do is *measure* the natural persistence of your carrier:
- Orange tends to hold the same IP for several days (best for ad warm-up).
- Bouygues / SFR usually multi-hour to multi-day.
- Free Mobile rotates more aggressively.

This script samples the IP at regular intervals and reports how stable it is.
Run for at least an hour; ideally 24h, in a tmux/screen session.
"""

import os
import time
from collections import Counter
from datetime import datetime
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

INTERVAL_SECONDS = 60   # sample every 1 min
DURATION_MINUTES = 60   # default: 1h. Change to 1440 for 24h.


def sample():
    try:
        r = requests.get("https://ipinfo.io/json", proxies=PROXIES, timeout=10)
        r.raise_for_status()
        d = r.json()
        return d.get("ip"), d.get("org"), d.get("country")
    except requests.RequestException as e:
        return None, str(e), None


def main():
    samples = []
    asns = Counter()
    countries = Counter()
    end_at = time.time() + DURATION_MINUTES * 60

    print(f"Sampling every {INTERVAL_SECONDS}s for {DURATION_MINUTES} min...")
    print(f"{'time':19s} {'ip':15s} {'asn'}")

    while time.time() < end_at:
        ip, org, country = sample()
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"{ts}  {ip or '-':15s} {org or '-'}")
        if ip:
            samples.append(ip)
            asns[org or "?"] += 1
            countries[country or "?"] += 1
        time.sleep(INTERVAL_SECONDS)

    if not samples:
        print("\nNo successful samples — check your credentials.")
        return

    unique = set(samples)
    print(f"\n=== Persistence report ({len(samples)} samples) ===")
    print(f"Unique IPs seen:     {len(unique)}")
    print(f"Most common ASN:     {asns.most_common(1)[0][0]} ({asns.most_common(1)[0][1]} times)")
    print(f"Country consistency: {dict(countries)}")
    if len(unique) == 1:
        print("VERDICT: extremely stable — warm-up grade.")
    elif len(unique) <= 3 and len(asns) == 1:
        print("VERDICT: stable enough — same carrier, occasional involuntary reassignment.")
    else:
        print("VERDICT: too volatile or carrier-inconsistent — not warm-up grade.")


if __name__ == "__main__":
    main()
