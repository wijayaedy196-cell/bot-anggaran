import os
import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, ConversationHandler, MessageHandler, filters, ContextTypes
import db
import bot as bot_logic # Kita import logika bot dari file bot.py yang sudah ada

# Setup Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load Config
TOKEN = os.getenv('BOT_TOKEN')
PORT = int(os.environ.get('PORT', '8080'))

# Inisialisasi Database
db.init_db()

# Buat Aplikasi Flask
flask_app = Flask(__name__)

# Buat Aplikasi Telegram
telegram_app = Application.builder().token(TOKEN).build()

# --- DAFTARKAN HANDLER SAMA SEPERTI DI MAIN.PY ---
conv_saldo_awal = ConversationHandler(
    entry_points=[CommandHandler('saldo_awal', bot_logic.mulai_set_saldo)],
    states={
        bot_logic.SET_SALDO_AWAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot_logic.proses_set_saldo)],
    },
    fallbacks=[CommandHandler('batal', bot_logic.batal)]
)

conv_keluar = ConversationHandler(
    entry_points=[CommandHandler('keluar', bot_logic.mulai_keluar)],
    states={
        bot_logic.INPUT_KELUAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot_logic.proses_keluar)],
    },
    fallbacks=[CommandHandler('batal', bot_logic.batal)]
)

conv_masuk = ConversationHandler(
    entry_points=[CommandHandler('masuk', bot_logic.mulai_masuk)],
    states={
        bot_logic.INPUT_MASUK: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot_logic.proses_masuk)],
    },
    fallbacks=[CommandHandler('batal', bot_logic.batal)]
)

telegram_app.add_handler(CommandHandler('start', bot_logic.start))
telegram_app.add_handler(CommandHandler('saldo', bot_logic.cek_saldo))
telegram_app.add_handler(CommandHandler('riwayat', bot_logic.lihat_riwayat))
telegram_app.add_handler(CommandHandler('batal', bot_logic.batal))
telegram_app.add_handler(conv_saldo_awal)
telegram_app.add_handler(conv_keluar)
telegram_app.add_handler(conv_masuk)

# --- ROUTE FLASK UNTUK WEBHOOK ---
@flask_app.route(f'/{TOKEN}', methods=['POST'])
def webhook():
    update = Update.de_json(request.get_json(force=True), telegram_app.bot)
    asyncio.create_task(telegram_app.process_update(update))
    return 'OK'

# --- STARTUP: SET WEBHOOK OTOMATIS ---
@flask_app.route('/')
def home():
    return "Bot Anggaran Online!"

if __name__ == '__main__':
    import asyncio
    # Set Webhook saat aplikasi mulai
    webhook_url = f"https://{os.environ.get('RENDER_EXTERNAL_HOSTNAME')}/{TOKEN}"
    if webhook_url:
        telegram_app.bot.set_webhook(webhook_url)
        logger.info(f"Webhook set to: {webhook_url}")
    
    # Jalankan Flask Server
    flask_app.run(host='0.0.0.0', port=PORT)

