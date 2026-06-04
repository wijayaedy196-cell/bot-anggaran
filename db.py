import sqlite3

DB_NAME = "datauang1.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Tabel Transaksi
    c.execute('''CREATE TABLE IF NOT EXISTS transaksi (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tanggal TEXT,
                    keterangan TEXT,
                    jumlah REAL,
                    tipe TEXT -- 'pengeluaran' atau 'pemasukan'
                )''')
    
    # Tabel Settings (untuk menyimpan 1 baris saldo saat ini)
    c.execute('''CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    saldo REAL DEFAULT 0
                )''')
    
    # Inisialisasi saldo 0 jika belum ada
    c.execute("INSERT OR IGNORE INTO settings (id, saldo) VALUES (1, 0)")
    
    conn.commit()
    conn.close()

def get_saldo():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT saldo FROM settings WHERE id = 1")
    saldo = c.fetchone()[0]
    conn.close()
    return saldo

def update_saldo(jumlah, tipe):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if tipe == 'kurang':
        c.execute("UPDATE settings SET saldo = saldo - ? WHERE id = 1", (jumlah,))
    elif tipe == 'tambah':
        c.execute("UPDATE settings SET saldo = saldo + ? WHERE id = 1", (jumlah,))
    conn.commit()
    conn.close()

def set_saldo_awal(jumlah):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE settings SET saldo = ? WHERE id = 1", (jumlah,))
    conn.commit()
    conn.close()

def simpan_riwayat(tanggal, keterangan, jumlah, tipe):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO transaksi (tanggal, keterangan, jumlah, tipe) VALUES (?, ?, ?, ?)", 
              (tanggal, keterangan, jumlah, tipe))
    conn.commit()
    conn.close()

def ambil_riwayat():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM transaksi ORDER BY id DESC LIMIT 10")
    rows = c.fetchall()
    conn.close()
    return rows
