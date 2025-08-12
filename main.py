import logging
import asyncio
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger('apscheduler').setLevel(logging.WARNING)

TOKEN = "YOUR_TELEGRAM_BOT_TOKEN_HERE"

scheduler = AsyncIOScheduler(timezone="Europe/Moscow")

GETTING_TEXT, GETTING_TIME, GETTING_CUSTOM_DATE = range(3)


async def start_remind(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("What should I remind you about?")
    return GETTING_TEXT


async def get_reminder_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['reminder_text'] = update.message.text
    
    reply_keyboard = [
        ["In 10 minutes", "In 1 hour"],
        ["Tomorrow at 9:00", "Day after tomorrow at 12:00"],
        ["Custom date..."]
    ]
    
    await update.message.reply_text(
        "Great. When should I send the reminder?",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, input_field_placeholder="Choose a time"),
    )
    return GETTING_TIME


async def get_reminder_time(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_choice = update.message.text
    
    if user_choice == "Custom date...":
        await update.message.reply_text(
            "Enter the date and time in the format: HH:MM DD.MM.YYYY\nFor example: 15:30 25.12.2025",
             reply_markup=ReplyKeyboardRemove()
        )
        return GETTING_CUSTOM_DATE
    
    reminder_text = context.user_data.get('reminder_text', 'Something went wrong')
    chat_id = update.effective_chat.id
    run_date = None
    now = datetime.now()

    if user_choice == "In 10 minutes": run_date = now + timedelta(minutes=10)
    elif user_choice == "In 1 hour": run_date = now + timedelta(hours=1)
    elif user_choice == "Tomorrow at 9:00": run_date = now.replace(hour=9, minute=0, second=0) + timedelta(days=1)
    elif user_choice == "Day after tomorrow at 12:00": run_date = now.replace(hour=12, minute=0, second=0) + timedelta(days=2)
    
    if run_date:
        scheduler.add_job(send_reminder, 'date', run_date=run_date, args=[chat_id, reminder_text])
        await update.message.reply_text(
            f"Got it! I will remind you: '{reminder_text}'.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return ConversationHandler.END
    else:
        await update.message.reply_text("Please choose an option from the keyboard or enter your own date.")
        return GETTING_TIME


async def process_custom_date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    custom_date_str = update.message.text
    reminder_text = context.user_data.get('reminder_text', 'Something went wrong')
    chat_id = update.effective_chat.id

    try:
        run_date = datetime.strptime(custom_date_str, "%H:%M %d.%m.%Y")
        if run_date < datetime.now():
            await update.message.reply_text("This date is in the past! Please try again.")
            return GETTING_CUSTOM_DATE
        scheduler.add_job(send_reminder, 'date', run_date=run_date, args=[chat_id, reminder_text])
        await update.message.reply_text(
            f"Got it! I will remind you: '{reminder_text}' at the specified time.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("Invalid format. Please enter the date as shown in the example: HH:MM DD.MM.YYYY")
        return GETTING_CUSTOM_DATE


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Action cancelled.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


async def send_reminder(chat_id: int, text: str):
    temp_app = Application.builder().token(TOKEN).build()
    await temp_app.bot.send_message(chat_id=chat_id, text=f"🔔 REMINDER: {text}")
    
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Hi! Press /remind to create a reminder.')


async def main() -> None:
    application = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("remind", start_remind)],
        states={
            GETTING_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_reminder_text)],
            GETTING_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_reminder_time)],
            GETTING_CUSTOM_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_custom_date)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        conversation_timeout=120
    )
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("start", start))

    scheduler.start()

    try:
        print("Bot started...")
        await application.initialize()
        await application.start()
        await application.updater.start_polling()

        while True:
            await asyncio.sleep(3600)

    except (KeyboardInterrupt, SystemExit):
        print("Bot is stopping...")
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        if scheduler.running:
            scheduler.shutdown()
        print("Bot stopped.")


if __name__ == "__main__":
    asyncio.run(main())