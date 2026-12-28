import logging

from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from config import Settings
from handlers import BotHandlers
from storage import NameStore


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

logger = logging.getLogger(__name__)


def create_application(settings: Settings):
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN topilmadi! .env faylini sozlang.")

    store = NameStore(settings.data_file)
    handlers = BotHandlers(store)

    application = ApplicationBuilder().token(settings.bot_token).build()
    application.add_handler(CommandHandler("start", handlers.start))
    application.add_handler(CommandHandler("cancel", handlers.cancel))
    application.add_handler(CallbackQueryHandler(handlers.button))
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handlers.text,
        )
    )
    return application


def main() -> None:
    settings = Settings.from_env()
    application = create_application(settings)
    logger.info("RANDOM NAME BOT ishga tushdi")
    application.run_polling(
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
