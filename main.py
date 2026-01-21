import logging
import asyncio
import sys
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from groq import Groq
from flask import Flask
from threading import Thread

# ================== SOZLAMALAR ==================

# Serverda kalitlarni yashirin saqlash uchun "os.getenv" ishlatamiz
# Agar serverda bo'lmasa, qo'lda yozilganini oladi
BOT_TOKEN = os.getenv("BOT_TOKEN", "8267877236:AAGW0sDHpkO2wiORmE4a4L0-DX478Bw_axg")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")

# =================================================

# --- SERVER UCHUN QO'SHIMCHA QISM (UYG'OTGICH) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot ishlab turibdi!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
client = Groq(api_key=GROQ_API_KEY)

async def ask_groq(text: str):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "Sen foydali Telegram botsan. O'zbek tilida javob ber."},
                {"role": "user", "content": text}
            ],
            model="llama-3.3-70b-versatile",
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Xatolik: {str(e)}"

async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    chat_id = update.message.chat.id
    
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    reply = await ask_groq(user_text)
    
    try:
        await update.message.reply_text(reply, parse_mode="Markdown")
    except:
        await update.message.reply_text(reply)

async def main():
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_message))

    # Serverni ishga tushiramiz
    keep_alive()
    
    print("Bot serverda ishga tushdi!")
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    
    stop_signal = asyncio.Event()
    await stop_signal.wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot to'xtatildi.")