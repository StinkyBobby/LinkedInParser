import random
import time

import httpx
from fake_useragent import UserAgent

class LinkedInClient:
    BASE_URL = "https://www.linkedin.com"

    def __init__(self, cookies: dict[str, str] | None = None) -> None:
        self.ua = UserAgent()
        self.cookies = cookies or {}
        self._last_request_time: float = 0

    def _get_headers(self) -> dict[str, str]:
        return {
            "User-Agent": self.ua.random,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
    
    def _wait(self) -> None:
        elapsed = time.time() - self._last_request_time
        delay = random.uniform(3.0, 8.0)
        if elapsed < delay:
            time.sleep(delay - elapsed)
        self._last_request_time = time.time()

    def get(self, path: str, params: dict | None = None) -> httpx.Response:
        self._wait()
        url = f"{self.BASE_URL}{path}"
        response = httpx.get(
            url,
            headers=self._get_headers(),
            cookies=self.cookies,
            params=params,
            follow_redirects=True,
            timeout=30,
        )
        response.raise_for_status()
        return response