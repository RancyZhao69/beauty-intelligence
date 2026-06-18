import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any, List

import httpx

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """
    Base class for all data collectors.
    Provides retry logic, rate limiting, error logging, and async HTTP client.
    """

    def __init__(
        self,
        max_retries: int = 3,
        rate_limit_delay: float = 1.0,
        timeout: float = 30.0,
    ):
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    @property
    def name(self) -> str:
        return self.__class__.__name__

    async def get_client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.timeout),
                follow_redirects=True,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    ),
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                },
            )
        return self._client

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def fetch_with_retry(self, url: str, **kwargs) -> httpx.Response | None:
        """
        Fetch URL with exponential backoff retry logic.
        Returns Response on success, None on failure after all retries.
        """
        client = await self.get_client()

        for attempt in range(1, self.max_retries + 1):
            try:
                # Rate limiting
                if attempt > 1:
                    delay = self.rate_limit_delay * (2 ** (attempt - 1))
                    logger.info(f"[{self.name}] Retry {attempt}/{self.max_retries}, waiting {delay}s...")
                    await asyncio.sleep(delay)

                response = await client.get(url, **kwargs)
                response.raise_for_status()

                # Rate limit between successful requests
                await asyncio.sleep(self.rate_limit_delay)

                return response

            except httpx.TimeoutException:
                logger.warning(f"[{self.name}] Timeout fetching {url} (attempt {attempt}/{self.max_retries})")
            except httpx.HTTPStatusError as e:
                logger.warning(
                    f"[{self.name}] HTTP {e.response.status_code} for {url} (attempt {attempt}/{self.max_retries})"
                )
                if e.response.status_code in (401, 403, 404):
                    # Don't retry client errors that won't change
                    logger.error(f"[{self.name}] Non-retryable error for {url}")
                    return None
            except httpx.RequestError as e:
                logger.warning(f"[{self.name}] Request error for {url}: {e} (attempt {attempt}/{self.max_retries})")
            except Exception as e:
                logger.error(f"[{self.name}] Unexpected error fetching {url}: {e}")
                return None

        logger.error(f"[{self.name}] Failed to fetch {url} after {self.max_retries} retries")
        return None

    @abstractmethod
    async def collect(self) -> List[Any]:
        """
        Execute data collection.
        Must be implemented by subclasses.
        Returns a list of collected data items.
        """
        pass

    async def run(self) -> List[Any]:
        """
        Run the collector with proper setup and teardown.
        """
        logger.info(f"[{self.name}] Starting collection...")
        try:
            results = await self.collect()
            logger.info(f"[{self.name}] Collection complete. Got {len(results)} items.")
            return results
        except Exception as e:
            logger.error(f"[{self.name}] Collection failed: {e}", exc_info=True)
            return []
        finally:
            await self.close()
