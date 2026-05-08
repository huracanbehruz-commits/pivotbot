import requests
from datetime import datetime, timedelta

TOPIC_QUERIES = {
    "investment": {
        "q": (
            "(Uzbekistan OR Kazakhstan OR \"Central Asia\") AND "
            "(investment OR \"venture capital\" OR funding OR IPO OR \"foreign investment\" OR FDI OR acquisition)"
        ),
    },
    "startup": {
        "q": (
            "(Uzbekistan OR Kazakhstan OR \"Central Asia\") AND "
            "(startup OR founder OR entrepreneur OR \"tech company\" OR launch OR innovation)"
        ),
    },
    "insights": {
        "q": (
            "(Uzbekistan OR Kazakhstan OR \"Central Asia\") AND "
            "(business OR economy OR market OR reform OR strategy OR finance OR trade)"
        ),
    },
    "breakdown": {
        "q": (
            "(Uzbekistan OR Kazakhstan OR \"Central Asia\") AND "
            "(technology OR fintech OR banking OR infrastructure OR energy OR telecom OR \"digital transformation\")"
        ),
    }
}

GEO_KEYWORDS = [
    "uzbekistan", "kazakhstan", "central asia", "tashkent",
    "almaty", "kyrgyzstan", "tajikistan", "turkmenistan", "astana"
]


class NewsFetcher:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"

    def fetch(self, topic: str, max_articles: int = 15) -> list[dict]:
        config = TOPIC_QUERIES.get(topic)
        if not config:
            return []

        from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        params = {
            "q": config["q"],
            "from": from_date,
            "sortBy": "relevancy",
            "language": "en",
            "pageSize": max_articles,
            "apiKey": self.api_key,
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print(f"NewsAPI error: {e}")
            return []

        articles = []
        for a in data.get("articles", []):
            title = a.get("title", "")
            description = a.get("description", "") or ""
            if not title or "[Removed]" in title:
                continue
            combined = (title + " " + description).lower()
            if not any(kw in combined for kw in GEO_KEYWORDS):
                continue
            articles.append({
                "title": title,
                "description": description,
                "url": a["url"],
                "source": a.get("source", {}).get("name", "NewsAPI"),
                "published": a.get("publishedAt", ""),
                "origin": "newsapi",
            })

        return articles
