from telethon.sync import TelegramClient
from telethon.tl.functions.messages import GetHistoryRequest
import os

TG_CHANNELS = [
    "startupslezamneverit",
    "founderdotio",
    "mlc_uz",
    "thetechkz",
    "digitalbussinesskz",
]

TOPIC_KEYWORDS = {
    "investment": [
        "invest", "funding", "venture", "capital", "ipo", "series", "raise",
        "round", "acquisition", "fdi", "fund", "инвест", "финансиров"
    ],
    "startup": [
        "startup", "стартап", "founder", "основател", "entrepreneur",
        "launch", "запуск", "seed", "incubator", "акселератор"
    ],
    "insights": [
        "strategy", "стратег", "insight", "trend", "тренд", "анализ",
        "рынок", "market", "economy", "экономик", "reform", "реформ"
    ],
    "breakdown": [
        "how", "breakdown", "fintech", "финтех", "banking", "банк",
        "digital", "цифров", "ai", "ии", "platform", "платформ", "saas", "tech"
    ],
}


def fetch_telegram_channels(topic: str, api_id: int, api_hash: str, limit: int = 20) -> list[dict]:
    if not api_id or not api_hash:
        return []

    articles = []
    session_file = "tg_session"

    try:
        client = TelegramClient(session_file, api_id, api_hash)
        client.start()

        topic_kws = TOPIC_KEYWORDS.get(topic, [])

        for channel in TG_CHANNELS:
            try:
                entity = client.get_entity(channel)
                messages = client.get_messages(entity, limit=limit)

                for msg in messages:
                    if not msg.text:
                        continue
                    text = msg.text
                    text_lower = text.lower()

                    if not any(kw in text_lower for kw in topic_kws):
                        continue

                    # Build a clean title from first line
                    lines = [l.strip() for l in text.split("\n") if l.strip()]
                    title = lines[0][:100] if lines else text[:100]
                    description = " ".join(lines[1:3])[:250] if len(lines) > 1 else ""

                    # Get message URL
                    url = f"https://t.me/{channel}/{msg.id}"

                    articles.append({
                        "title": title,
                        "description": description,
                        "url": url,
                        "source": f"@{channel}",
                        "published": msg.date.isoformat() if msg.date else "",
                        "origin": "telegram",
                    })

            except Exception as e:
                print(f"Telegram channel error (@{channel}): {e}")
                continue

        client.disconnect()

    except Exception as e:
        print(f"Telethon error: {e}")

    return articles
