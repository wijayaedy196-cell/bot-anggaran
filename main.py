import os
import logging
from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, ConversationHandler, MessageHandler, filters
import db
import bot

# Setup Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load Config
load_dotenv()
TOKEN = os.getenv('BOT_TOKEN')

if not TOKEN:
    logger.error("❌ ERROR: Token bot tidak ditemukan! Cek file .env")
    exit()
else:
    logger.info("✅ Token berhasil dimuat")

def main():
    # 1. Siapkan Database
    try:
        db.init_db()
        logger.info("✅ Database siap")
    except Exception as e:
        logger.error(f" Error Database: {e}")
        return

    # 2. Buat Aplikasi Bot
    app = Application.builder().token(TOKEN).build()
    logger.info("✅ Application builder siap")
    
    # 3. DEFINISI CONVERSATION HANDLERS (Ini yang sebelumnya hilang/error)
    
    # Handler Set Saldo Awal
    conv_saldo_awal = ConversationHandler(
        entry_points=[CommandHandler('saldo_awal', bot.mulai_set_saldo)],
        states={
            bot.SET_SALDO_AWAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot.proses_set_saldo)],
        },
        fallbacks=[CommandHandler('batal', bot.batal)]
    )
    
    # Handler Pengeluaran
    conv_keluar = ConversationHandler(
        entry_points=[CommandHandler('keluar', bot.mulai_keluar)],
        states={
            bot.INPUT_KELUAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot.proses_keluar)],
        },
        fallbacks=[CommandHandler('batal', bot.batal)]
    )
    
    # Handler Pemasukan
    conv_masuk = ConversationHandler(
        entry_points=[CommandHandler('masuk', bot.mulai_masuk)],
        states={
            bot.INPUT_MASUK: [MessageHandler(filters.TEXT & ~filters.COMMAND, bot.proses_masuk)],
        },
        fallbacks=[CommandHandler('batal', bot.batal)]
    )
    
    # 4. Daftarkan Semua Handler
    app.add_handler(CommandHandler('start', bot.start))
    app.add_handler(CommandHandler('saldo', bot.cek_saldo))
    app.add_handler(CommandHandler('riwayat', bot.lihat_riwayat))
    app.add_handler(CommandHandler('batal', bot.batal))
    
    # Tambahkan Conversation Handlers yang sudah didefinisikan di atas
    app.add_handler(conv_saldo_awal)
    app.add_handler(conv_keluar)
    app.add_handler(conv_masuk)
    
    logger.info("🤖 Bot Anggaran Siap Jalan! Menunggu pesan...")
    
    try:
        app.run_polling()
    except Exception as e:
        logger.error(f"❌ Error saat polling: {e}")

if __name__ == '__main__':
    main()
