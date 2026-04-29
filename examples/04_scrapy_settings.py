"""
04 — Scrapy + HexaProxy: drop-in proxy middleware configuration.

Two ways to use Scrapy with a 4G mobile proxy:
1. Set the http_proxy environment variable globally before running scrapy.
2. Configure it cleanly inside settings.py (recommended for project repos).

This file is a self-contained reference. Copy the SETTINGS dict into your
real project's settings.py.

Recommended download settings for mobile proxies:
- DOWNLOAD_DELAY = 1.0          # don't hammer one SIM
- CONCURRENT_REQUESTS = 16       # per-IP concurrency
- RETRY_TIMES = 5                # CGNAT can occasionally drop a request
- DOWNLOAD_TIMEOUT = 30          # mobile RTT is higher than datacenter
"""

import os
from dotenv import load_dotenv

load_dotenv()

PROXY_URL = (
    f"http://{os.getenv('HEXAPROXY_USER', 'demo_user')}:"
    f"{os.getenv('HEXAPROXY_PASS', 'demo_pass')}@"
    f"{os.getenv('HEXAPROXY_HOST', 'gateway.hexaproxy.tech')}:"
    f"{os.getenv('HEXAPROXY_PORT', '8000')}"
)

# Drop these into settings.py of your Scrapy project.
SETTINGS = {
    "DOWNLOADER_MIDDLEWARES": {
        "scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware": 100,
    },
    "DOWNLOAD_DELAY": 1.0,
    "CONCURRENT_REQUESTS": 16,
    "CONCURRENT_REQUESTS_PER_DOMAIN": 8,
    "RETRY_TIMES": 5,
    "DOWNLOAD_TIMEOUT": 30,
    "USER_AGENT": (
        "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
    ),
}


# Inside your Spider, set the proxy on each request:
class ProxiedSpiderExample:
    """Reference snippet — paste the start_requests method into your real Spider."""

    name = "proxied_example"
    start_urls = ["https://httpbin.org/ip"]

    def start_requests(self):
        from scrapy import Request
        for url in self.start_urls:
            yield Request(url, meta={"proxy": PROXY_URL}, callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Saw IP: {response.text}")


if __name__ == "__main__":
    print("This file is a reference. Drop SETTINGS into your project's settings.py.")
    print(f"Configured proxy: {PROXY_URL}")
