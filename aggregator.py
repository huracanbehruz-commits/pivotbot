from news_fetcher import NewsFetcher
from web_scraper import fetch_rss
from tg_reader import fetch_telegram_channels

TOPIC_HEADERS = {
    "investment": "💰 *INVESTMENT NEWS*",
    "startup":    "🚀 *STARTUP & FOUNDER INFO*",
    "insights":   "🧠 *PROFESSIONAL INSIGHTS*",
    "breakdown":  "🏢 *COMPANY & TECH BREAKDOWNS*",
}

SOURCE_EMOJI = {
    "newsapi":   "📰",
    "rss":       "🌐",
    "telegram":  "✈️",
}

TEMPLATES = {
    "investment": "💰 *{title}*\n📝 {description}\n🔗 [Read more]({url}) · _{source}_",
    "startup":    "🚀 *{title}*\n📝 {description}\n🔗 [Read more]({url}) · _{source}_",
    "insights":   "🧠 *{title}*\n📝 {description}\n🔗 [Read more]({url}) · _{source}_",
    "breakdown":  "🏢 *{title}*\n📝 {description}\n🔗 [Read more]({url}) · _{source}_",
}


class NewsAggregator:
    def __init__(self, news_api_key: str, tg_api_id: int, tg_api_hash: str):
        self.news_fetcher = NewsFetcher(news_api_key)
        self.tg_api_id = tg_api_id
        self.tg_api_hash = tg_api_hash

    async def fetch_all(self, topic: str) -> list[dict]:
        # Fetch from all sources
        newsapi_articles = self.news_fetcher.fetch(topic)
        rss_articles = fetch_rss(topic)
        tg_articles = fetch_telegram_channels(topic, self.tg_api_id, self.tg_api_hash)

        all_articles = newsapi_articles + rss_articles + tg_articles

        # Deduplicate by title similarity
        seen_titles = set()
        unique = []
        for a in all_articles:
            key = a["title"].lower()[:60]
            if key not in seen_titles:
                seen_titles.add(key)
                unique.append(a)

        # Sort: Telegram first (most local), then by source type
        origin_order = {"telegram": 0, "newsapi": 1, "rss": 2}
        unique.sort(key=lambda x: origin_order.get(x.get("origin", "rss"), 2))

        return unique[:10]  # Top 10 across all sources

    def format(self, articles: list[dict], topic: str) -> str:
        header = TOPIC_HEADERS.get(topic, f"📰 *{topic.upper()}*")
        template = TEMPLATES[topic]
        divider = "─" * 28

        lines = [header, ""]
        for i, a in enumerate(articles, 1):
            description = a.get("description", "") or "No description available."
            if len(description) > 200:
                description = description[:197] + "..."

            origin = a.get("origin", "rss")
            emoji = SOURCE_EMOJI.get(origin, "🌐")
            source_label = f"{emoji} {a['source']}"

            card = template.format(
                title=a["title"],
                description=description,
                url=a["url"],
                source=source_label,
            )
            lines.append(f"*{i}.* {card}")
            if i < len(articles):
                lines.append(divider)

        return "\n".join(lines)
