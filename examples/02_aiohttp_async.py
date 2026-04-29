"""
02 — aiohttp + HexaProxy: 100 concurrent requests through a single 4G SIM.

Demonstrates:
- Async fan-out with a shared proxy
- Realistic concurrency limits for a single SIM (don't go above ~50 in-flight)
- Per-request error handling without crashing the whole batch

Tip: a single mobile SIM has the bandwidth of one phone (~10–50 Mbps).
For very high concurrency, use multiple SIMs and round-robin them.
"""

import asyncio
import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

PROXY_URL = (
    f"http://{os.getenv('HEXAPROXY_USER', 'demo_user')}:"
    f"{os.getenv('HEXAPROXY_PASS', 'demo_pass')}@"
    f"{os.getenv('HEXAPROXY_HOST', 'gateway.hexaproxy.tech')}:"
    f"{os.getenv('HEXAPROXY_PORT', '8000')}"
)

CONCURRENCY = 25  # safe ceiling for one SIM
URLS = [f"https://httpbin.org/anything/{i}" for i in range(100)]


async def fetch(session: aiohttp.ClientSession, url: str, sem: asyncio.Semaphore):
    async with sem:
        try:
            async with session.get(url, proxy=PROXY_URL, timeout=aiohttp.ClientTimeout(total=30)) as r:
                return r.status, len(await r.read())
        except Exception as e:
            return None, str(e)


async def main():
    sem = asyncio.Semaphore(CONCURRENCY)
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*[fetch(session, u, sem) for u in URLS])
    ok = sum(1 for s, _ in results if s == 200)
    err = len(results) - ok
    print(f"Done: {ok} OK, {err} errors over {len(URLS)} requests")


if __name__ == "__main__":
    asyncio.run(main())
