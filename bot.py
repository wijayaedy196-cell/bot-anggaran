from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from datetime import date
import db

# State untuk percakapan
SET_SALDO_AWAL, INPUT_KELUAR, INPUT_MASUK = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    saldo = db.get_saldo()
    # Hapus parse_mode, kirim teks biasa saja
    msg = (
        f"💰 Bot Anggaran Pribadi\n"
        f"Saldo Saat Ini: Rp {saldo:,.0f}\n\n"
        "Perintah:\n"
        "/saldo_awal - Setel ulang saldo awal\n"
        "/keluar - Catat pengeluaran\n"
        "/masuk - Catat pemasukan\n"
        "/saldo - Cek sisa saldo\n"
        "/riwayat - Lihat riwayat"
    )
    await update.message.reply_text(msg)

async def cek_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    saldo = db.get_saldo()
    await update.message.reply_text(f"💰 Sisa Saldo Anda: Rp {saldo:,.0f}")

# --- LOGIKA SET SALDO AWAL ---
async def mulai_set_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Masukkan Saldo Awal (Angka saja):\nContoh: 1000000")
    return SET_SALDO_AWAL

async def proses_set_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        jumlah = float(update.message.text)
        db.set_saldo_awal(jumlah)
        await update.message.reply_text(f"✅ Saldo awal diatur ke Rp {jumlah:,.0f}")
    except ValueError:
        await update.message.reply_text("Format salah. Masukkan angka saja.")
        return SET_SALDO_AWAL
    return ConversationHandler.END

# --- LOGIKA PENGELUARAN (/keluar) ---
async def mulai_keluar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    saldo = db.get_saldo()
    if saldo <= 0:
        await update.message.reply_text("⚠️ Saldo Anda habis atau nol. Silakan /masuk dulu.")
        return ConversationHandler.END
        
    await update.message.reply_text(f"Saldo saat ini: Rp {saldo:,.0f}\nKetik Keterangan Pengeluaran:")
    context.user_data['tahap'] = 'keterangan_keluar'
    return INPUT_KELUAR

async def proses_keluar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tahap = context.user_data.get('tahap')
    
    if tahap == 'keterangan_keluar':
        context.user_data['keterangan'] = update.message.text
        context.user_data['tahap'] = 'jumlah_keluar'
        await update.message.reply_text("Masukkan Nominal Pengeluaran (Angka saja):")
        return INPUT_KELUAR
        
    elif tahap == 'jumlah_keluar':
        try:
            jumlah = float(update.message.text)
            saldo_sekarang = db.get_saldo()
            
            if jumlah > saldo_sekarang:
                await update.message.reply_text(f"⚠️ Saldo tidak cukup! Sisa: Rp {saldo_sekarang:,.0f}")
                return ConversationHandler.END
                
            db.update_saldo(jumlah, 'kurang')
            db.simpan_riwayat(str(date.today()), context.user_data['keterangan'], jumlah, 'pengeluaran')
            
            saldo_baru = db.get_saldo()
            await update.message.reply_text(
                f"✅ Pengeluaran tercatat!\n"
                f"Keluar: Rp {jumlah:,.0f}\n"
                f"Sisa Saldo: Rp {saldo_baru:,.0f}"
            )
        except ValueError:
            await update.message.reply_text("Format salah. Masukkan angka saja.")
            return INPUT_KELUAR
            
    return ConversationHandler.END

# --- LOGIKA PEMASUKAN (/masuk) ---
async def mulai_masuk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ketik Keterangan Pemasukan:\nContoh: Gajian, Tambahan Anggaran")
    context.user_data['tahap'] = 'keterangan_masuk'
    return INPUT_MASUK

async def proses_masuk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tahap = context.user_data.get('tahap')
    
    if tahap == 'keterangan_masuk':
        context.user_data['keterangan'] = update.message.text
        context.user_data['tahap'] = 'jumlah_masuk'
        await update.message.reply_text("Masukkan Nominal Pemasukan (Angka saja):")
        return INPUT_MASUK
        
    elif tahap == 'jumlah_masuk':
        try:
            jumlah = float(update.message.text)
            db.update_saldo(jumlah, 'tambah')
            db.simpan_riwayat(str(date.today()), context.user_data['keterangan'], jumlah, 'pemasukan')
            
            saldo_baru = db.get_saldo()
            await update.message.reply_text(
                f"✅ Pemasukan tercatat!\n"
                f"Masuk: Rp {jumlah:,.0f}\n"
                f"Total Saldo: Rp {saldo_baru:,.0f}"
            )
        except ValueError:
            await update.message.reply_text("Format salah. Masukkan angka saja.")
            return INPUT_MASUK
            
    return ConversationHandler.END

async def batal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Proses dibatalkan.")
    return ConversationHandler.END

async def lihat_riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = db.ambil_riwayat()
    if not data:
        await update.message.reply_text("Belum ada riwayat transaksi.")
        return
    
    teks = "📜 10 Transaksi Terakhir\n\n"
    for row in data:
        # row: (id, tanggal, keterangan, jumlah, tipe)
        icon = "" if row[4] == 'pengeluaran' else "🟢"
        tanda = "-" if row[4] == 'pengeluaran' else "+"
        teks += f"{icon} {row[1]} | {row[2]} | {tanda} Rp {row[3]:,.0f}\n"
    
    await update.message.reply_text(teks)
