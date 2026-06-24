from telegram.ext import ApplicationBuilder, CommandHandler
from telegram_bot.controller import TelegramController
import dotenv
import os


dotenv.load_dotenv()


def build_application():
    token = os.getenv("TELEGRAM_API_KEY")
    if not token:
        raise ValueError("TELEGRAM_API_KEY not found in environment variables.")
    app = ApplicationBuilder().token(token).build()
    
    telegram_controller = TelegramController()
    # Item related
    app.add_handler(CommandHandler("items_add", telegram_controller.items_add))
    app.add_handler(CommandHandler("ia", telegram_controller.items_add))
    app.add_handler(CommandHandler("items_delete", telegram_controller.items_delete))
    app.add_handler(CommandHandler("id", telegram_controller.items_delete))
    app.add_handler(CommandHandler("items_get", telegram_controller.items_get))
    app.add_handler(CommandHandler("ig", telegram_controller.items_get))
    # Worksheet related
    app.add_handler(CommandHandler("worksheets_add", telegram_controller.worksheets_add))
    app.add_handler(CommandHandler("wa", telegram_controller.worksheets_add))
    app.add_handler(CommandHandler("worksheets_delete", telegram_controller.worksheets_delete))
    app.add_handler(CommandHandler("wd", telegram_controller.worksheets_delete))
    app.add_handler(CommandHandler("worksheets_get", telegram_controller.worksheets_get))
    app.add_handler(CommandHandler("wg", telegram_controller.worksheets_get))
    # Active Worksheet
    app.add_handler(CommandHandler("sheet", telegram_controller.active_worksheet))
    app.add_handler(CommandHandler("s", telegram_controller.active_worksheet))
    app.add_handler(CommandHandler("summary", telegram_controller.summary))
    app.add_handler(CommandHandler("sum", telegram_controller.summary))
    # LLM related
    app.add_handler(CommandHandler("llm", telegram_controller.chat))
    app.add_handler(CommandHandler("l", telegram_controller.chat))
    
    app.add_handler(CommandHandler("help", telegram_controller.help))
    app.add_handler(CommandHandler("h", telegram_controller.help))
    return app


def main(): 
    app = build_application()
    print("Savings tracker bot is running...")
    app.run_polling()