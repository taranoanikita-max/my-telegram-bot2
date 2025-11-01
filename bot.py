# requirements:
# pip install python-telegram-bot==20.3

import logging
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# ---------- НАСТРОЙКИ ----------
BOT_TOKEN = "8503678155:AAF_9nvCgv6-ZAm3enDgisxf9jKc8CxUUbo"       # замените на токен от BotFather
OWNER_CHAT_ID = 123456789         # ваше chat_id (int) — куда будут приходить фото
# --------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Отправь мне фото с описанием — я пришлю его владельцу анонимно."
    )

async def me_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # чтобы узнать свой chat.id — отправьте /me боту
    await update.message.reply_text(f"Ваш chat.id = {update.message.chat.id}")

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.photo:
        return

    # Не пересылаем фото, если его прислал сам владелец (во избежание петли)
    if msg.chat.id == OWNER_CHAT_ID:
        await msg.reply_text("Вы владелец — я не буду пересылать ваши сообщения обратно.")
        return

    # Время получения (для контекста)
    ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    try:
        # copy_message скопирует фото + подпись, но без пометки "forwarded from"
        await context.bot.copy_message(
            chat_id=1899582543,
            from_chat_id=msg.chat.id,
            message_id=msg.message_id,
        )
        # Дополнительно отправим короткую подпись с временем
        await context.bot.send_message(chat_id=OWNER_CHAT_ID, text=f"⏱ Получено: {ts}")
    except Exception as e:
        logger.exception("Ошибка при копировании сообщения: %s", e)
        await context.bot.send_message(chat_id=OWNER_CHAT_ID,
                                       text=f"⚠️ Ошибка при получении фото (message_id={msg.message_id}) — проверьте лог.")

async def other_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Отвечаем пользователю, что бот принимает только фото
    await update.message.reply_text("Пожалуйста, отправь фото с описанием — только это обрабатывается.")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("me", me_cmd))

    # Обработчик только для фото
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))

    # Всё остальное — вежливый ответ
    app.add_handler(MessageHandler(~filters.PHOTO, other_handler))

    print("Bot started (polling)...")
    app.run_polling()

if __name__ == "__main__":
    main()
