import os
import asyncio
import logging
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.constants import ParseMode
from aggregator import NewsAggregator

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
NEWS_API_KEY    = os.getenv("NEWS_API_KEY")
TG_API_ID       = int(os.getenv("TG_API_ID", "0"))
TG_API_HASH     = os.getenv("TG_API_HASH", "")

aggregator = NewsAggregator(NEWS_API_KEY, TG_API_ID, TG_API_HASH)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 *Welcome to your Central Asia News Bot!*\n\n"
        "Commands:\n\n"
        "💰 /investment — Investment & funding news\n"
        "🚀 /startup — Startup & founder stories\n"
        "🧠 /insights — Professional insights\n"
        "🏢 /breakdown — Company & tech breakdowns\n"
        "📰 /news — All 4 topics at once\n\n"
        "_Sources: NewsAPI + Telegram channels + Web_"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def send_topic(update: Update, context: ContextTypes.DEFAULT_TYPE, topic: str):
    msg = await update.message.reply_text(f"⏳ Fetching {topic} news from all sources...")
    try:
        articles = await aggregator.fetch_all(topic)
        if not articles:
            await msg.edit_text(f"😕 No articles found for *{topic}* right now. Try again later.", parse_mode=ParseMode.MARKDOWN)
            return
        formatted = aggregator.format(articles, topic)
        # Split if too long for Telegram (4096 char limit)
        if len(formatted) > 4000:
            parts = split_message(formatted)
            await msg.edit_text(parts[0], parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)
            for part in parts[1:]:
                await update.message.reply_text(part, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)
        else:
            await msg.edit_text(formatted, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)
    except Exception as e:
        logger.error(f"Error fetching {topic}: {e}", exc_info=True)
        await msg.edit_text(f"❌ Something went wrong. Please try again.")


def split_message(text: str, limit: int = 4000) -> list[str]:
    parts = []
    while len(text) > limit:
        split_at = text.rfind("\n", 0, limit)
        if split_at == -1:
            split_at = limit
        parts.append(text[:split_at])
        text = text[split_at:].lstrip("\n")
    parts.append(text)
    return parts


async def investment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "investment")

async def startup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "startup")

async def insights(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "insights")

async def breakdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_topic(update, context, "breakdown")

async def news_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📰 Fetching all 4 topics — this takes ~30 seconds...")
    for topic in ["investment", "startup", "insights", "breakdown"]:
        await send_topic(update, context, topic)
        await asyncio.sleep(2)


async def post_init(application: Application):
    commands = [
        BotCommand("start",      "Welcome & help"),
        BotCommand("news",       "All 4 topics at once"),
        BotCommand("investment", "Investment & funding news"),
        BotCommand("startup",    "Startup & founder stories"),
        BotCommand("insights",   "Professional insights"),
        BotCommand("breakdown",  "Company & tech breakdowns"),
    ]
    await application.bot.set_my_commands(commands)


def main():
    if not TELEGRAM_TOKEN or not NEWS_API_KEY:
        raise ValueError("Set TELEGRAM_TOKEN and NEWS_API_KEY env vars")

    app = Application.builder().token(TELEGRAM_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start",      start))
    app.add_handler(CommandHandler("news",       news_all))
    app.add_handler(CommandHandler("investment", investment))
    app.add_handler(CommandHandler("startup",    startup))
    app.add_handler(CommandHandler("insights",   insights))
    app.add_handler(CommandHandler("breakdown",  breakdown))

    logger.info("Bot started. Polling...")
    app.run_polling()


if __name__ == "__main__":
    main()
