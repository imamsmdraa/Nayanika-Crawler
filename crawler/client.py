import os
from collections import deque

import requests


class CentralCollectorClient:
    def __init__(
        self,
        api_url: str,
        crawler_id: str,
        api_key: str,
        max_payload_urls: int = 500,
    ) -> None:
        self.api_url = api_url.rstrip("/") + "/api/v1/urls"
        self.crawler_id = crawler_id
        self.api_key = api_key
        self.max_payload_urls = max_payload_urls
        self._seen: deque[str] = deque(maxlen=10000)
        self._seen_set: set[str] = set()

    def submit(self, urls: list[dict]) -> dict:
        unique: list[dict] = []
        for item in urls:
            url = item["url"]
            if url in self._seen_set:
                continue
            self._seen_set.add(url)
            self._seen.append(url)
            unique.append(item)

        if not unique:
            return {"created": 0, "duplicates": 0, "invalid": 0}

        if len(unique) > self.max_payload_urls:
            unique = unique[: self.max_payload_urls]

        response = requests.post(
            self.api_url,
            json={"crawler_id": self.crawler_id, "urls": unique},
            headers={"X-API-Key": self.api_key},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
