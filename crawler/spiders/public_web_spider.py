from urllib.parse import urljoin

import scrapy

from crawler.client import CentralCollectorClient


class PublicWebSpider(scrapy.Spider):
    name = "public_web"

    def __init__(
        *args,
        start_urls: str = "",
        crawler_id: str = "crawler-member",
        central_api_url: str = "http://127.0.0.1:8000",
        api_key: str = "",
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.start_urls = [url.strip() for url in start_urls.split(",") if url.strip()]
        self.collector = CentralCollectorClient(central_api_url, crawler_id, api_key)

    def parse(self, response: scrapy.http.Response):
        discovered = [{
            "url": response.url,
            "source_url": response.url,
            "category_hint": "unknown",
        }]
        requests_to_follow = []
        for anchor in response.css("a::attr(href)").getall():
            absolute = urljoin(response.url, anchor)
            discovered.append({
                "url": absolute,
                "source_url": response.url,
                "category_hint": "unknown",
            })
            if absolute.startswith(("http://", "https://")):
                requests_to_follow.append(scrapy.Request(absolute, callback=self.parse))
        try:
            self.collector.submit(discovered)
        except Exception as exc:
            self.logger.error("Central collector submission failed: %s", exc)
        yield from requests_to_follow
