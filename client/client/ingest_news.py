import feedparser
from datetime import datetime, timezone
from urllib.parse import urlparse
from .db import SessionLocal, Article, init_db

FEEDS = [
    "https://climate.nasa.gov/feed/rss",
    "https://rss.nytimes.com/services/xml/rss/nyt/Climate.xml",
    "https://www.noaa.gov/rss.xml"
]

def _to_dt(entry):
    for k in ("published_parsed", "updated_parsed"):
        t = getattr(entry, k, None)
        if t:
            return datetime(t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec, tzinfo=timezone.utc).replace(tzinfo=None)

def ingest_news(feeds=None):
    init_db()
    feeds = feeds or FEEDS
    s = SessionLocal()
    added = 0
    try:
        for feed in feeds:
            fp = feedparser.parse(feed)
            src = urlparse(feed).netloc
            for e in fp.entries:
                title = (getattr(e, "title", "") or "").strip()
                url = (getattr(e, "link", "") or "").strip()
                if not title or not url:
                    continue
                published_at = _to_dt(e)
                summary_raw = (getattr(e, "summary", "") or getattr(e, "description", "") or "").strip()
                s.merge(Article(source=src, url=url, title=title, published_at=published_at,
                                summary_raw=summary_raw, tags="climate"))
                added += 1
        s.commit()
        print(f"[news] upserted ~{added} entries (dedup via unique src+url)")
    finally:
        s.close()
    