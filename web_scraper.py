import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import time

# RSS feeds — fastest and most reliable
RSS_SOURCES = [
    {"url": "https://techcrunch.com/feed/",                  "name": "TechCrunch"},
    {"url": "https://venturebeat.com/feed/",                 "name": "VentureBeat"},
    {"url": "https://www.businessinsider.com/rss",           "name": "Business Insider"},
    {"url": "https://sifted.eu/feed",                        "name": "Sifted"},
    {"url": "https://thenextweb.com/feed/",                  "name": "TNW"},
    {"url": "https://www.eu-startups.com/feed/",             "name": "EU Startups"},
    {"url": "https://www.wired.com/feed/rss",                "name": "Wired"},
    {"url": "https://www.forbes.com/innovation/feed2",       "name": "Forbes Tech"},
    {"url": "https://www.entrepreneur.com/latest.rss",       "name": "Entrepreneur"},
    {"url": "https://www.saastr.com/feed/",                  "name": "SaaStr"},
    {"url": "https://wamda.com/feed",                        "name": "Wamda"},
    {"url": "https://www.middleeastainews.com/feed",         "name": "Middle East AI"},
    {"url": "https://digitalbusiness.kz/feed/",              "name": "Digital Business KZ"},
    {"url": "https://the-tech.kz/feed/",                     "name": "The Tech KZ"},
    {"url": "https://it-park.uz/uz/itpark/news/rss",         "name": "IT Park UZ"},
    {"url": "https://digital.uz/rss/",                       "name": "Digital UZ"},
    {"url": "https://europe.republic.com/feed",              "name": "Republic Europe"},
    {"url": "https://www.fwdstart.me/rss",                   "name": "FwdStart"},
]

# Topic keyword filters — articles must match at least one
TOPIC_KEYWORDS = {
    "investment": [
        "invest", "funding", "venture", "capital", "ipo", "series a", "series b",
        "raise", "round", "acquisition", "m&a", "fdi", "fund"
    ],
    "startup": [
        "startup", "founder", "entrepreneur", "launch", "seed", "incubator",
        "accelerator", "early-stage", "new company", "founded"
    ],
    "insights": [
        "strategy", "insight", "lesson", "trend", "analysis", "economy",
        "market", "growth", "future", "forecast", "report", "gdp", "reform"
    ],
    "breakdown": [
        "how", "breakdown", "explain", "deep dive", "fintech", "banking",
        "infrastructure", "platform", "technology", "model", "digital", "ai", "saas"
    ],
}

GEO_KEYWORDS = [
    "uzbekistan", "kazakhstan", "central asia", "tashkent",
    "almaty", "kyrgyzstan", "tajikistan", "turkmenistan", "astana"
]

# Sources that are already geo-focused — skip geo filter for these
GEO_FOCUSED_SOURCES = {
    "Digital Business KZ", "The Tech KZ", "IT Park UZ",
    "Digital UZ", "Middle East AI", "Wamda", "Republic Europe", "FwdStart"
}


def _is_relevant(title: str, description: str, topic: str, source_name: str) -> bool:
    combined = (title + " " + description).lower()

    # Geo check — skip for already geo-focused sources
    if source_name not in GEO_FOCUSED_SOURCES:
        if not any(kw in combined for kw in GEO_KEYWORDS):
            return False

    # Topic keyword check
    topic_kws = TOPIC_KEYWORDS.get(topic, [])
    return any(kw in combined for kw in topic_kws)


def fetch_rss(topic: str, max_per_source: int = 3) -> list[dict]:
    articles = []

    for source in RSS_SOURCES:
        try:
            feed = feedparser.parse(source["url"])
            count = 0
            for entry in feed.entries:
                if count >= max_per_source:
                    break
                title = entry.get("title", "").strip()
                description = entry.get("summary", "") or entry.get("description", "") or ""
                # Strip HTML tags from description
                description = BeautifulSoup(description, "html.parser").get_text()[:300]
                url = entry.get("link", "")

                if not title or not url:
                    continue
                if not _is_relevant(title, description, topic, source["name"]):
                    continue

                articles.append({
                    "title": title,
                    "description": description.strip(),
                    "url": url,
                    "source": source["name"],
                    "published": entry.get("published", ""),
                    "origin": "rss",
                })
                count += 1

        except Exception as e:
            print(f"RSS error ({source['name']}): {e}")
            continue

    return articles
