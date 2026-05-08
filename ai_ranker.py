TEMPLATES = {
    "investment": """\
💰 *{title}*
📊 Source: {source}
📝 {description}
🔗 [Read more]({url})""",

    "startup": """\
🚀 *{title}*
📝 {description}
🔗 [Read more]({url}) · _{source}_""",

    "insights": """\
🧠 *{title}*
👤 From: {source}
📝 {description}
🔗 [Read more]({url})""",

    "breakdown": """\
🏢 *{title}*
🔍 {description}
🔗 [Read more]({url}) · _{source}_"""
}

TOPIC_HEADERS = {
    "investment": "💰 *INVESTMENT NEWS*",
    "startup": "🚀 *STARTUP & FOUNDER INFO*",
    "insights": "🧠 *PROFESSIONAL INSIGHTS*",
    "breakdown": "🏢 *COMPANY & TECH BREAKDOWNS*",
}


class AIRanker:
    def __init__(self, api_key: str = None):
        pass  # No API needed

    async def rank_and_format(self, articles: list[dict], topic: str) -> str:
        top5 = articles[:5]
        header = TOPIC_HEADERS.get(topic, f"📰 *{topic.upper()}*")
        template = TEMPLATES[topic]
        divider = "─" * 30

        lines = [header, ""]
        for i, a in enumerate(top5, 1):
            description = a.get("description") or "No description available."
            # Trim long descriptions
            if len(description) > 150:
                description = description[:147] + "..."

            card = template.format(
                title=a["title"],
                description=description,
                url=a["url"],
                source=a["source"],
            )
            lines.append(f"*{i}.* {card}")
            if i < len(top5):
                lines.append(divider)

        return "\n".join(lines)
