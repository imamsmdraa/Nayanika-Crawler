import os

BOT_NAME = "indoweb_hunter"
SPIDER_MODULES = ["crawler.spiders"]
NEWSPIDER_MODULE = "crawler.spiders"
ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = float(os.getenv("CRAWLER_DOWNLOAD_DELAY", "1"))
CONCURRENT_REQUESTS = int(os.getenv("CRAWLER_CONCURRENT_REQUESTS", "4"))
DEPTH_LIMIT = int(os.getenv("CRAWLER_DEPTH_LIMIT", "3"))
CLOSESPIDER_PAGECOUNT = int(os.getenv("CRAWLER_PAGE_LIMIT", "100"))
USER_AGENT = os.getenv(
    "CRAWLER_USER_AGENT",
    "IndoWebHunter/0.1 (+public research crawler; human review required)",
)
