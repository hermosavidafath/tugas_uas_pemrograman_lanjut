import sqlite3
from datetime import datetime

DB_NAME = "UTS5.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # Tabel reservasi (nama tabel dan kolom semuanya reservasi)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS reservasi (
            reservasi_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gedung_id INTEGER NOT NULL,
            pengguna_id INTEGER NOT NULL,
            tanggal_mulai DATE NOT NULL,
            tanggal_selesai DATE NOT NULL,
            total_hari INTEGER NOT NULL,
            total_harga REAL NOT NULL,
            status_reservasi TEXT DEFAULT 'pending',
            tanggal_reservasi DATETIME DEFAULT CURRENT_TIMESTAMP,
            keterangan TEXT,
            FOREIGN KEY (gedung_id) REFERENCES gedung (gedung_id),
            FOREIGN KEY (pengguna_id) REFERENCES pengguna (pengguna_id)
        )
    ''')
    
    # Migrate data dari tabel lama ke tabel baru (jika ada)
    try:
        # Cek apakah tabel pemesanan ada
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='pemesanan'").fetchall()
        if tables:
            # Copy data dari pemesanan ke reservasi
            conn.execute('''
                INSERT OR IGNORE INTO reservasi 
                (reservasi_id, gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, 
                 total_hari, total_harga, status_reservasi, tanggal_reservasi, keterangan)
                SELECT pemesanan_id, gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai,
                       total_hari, total_harga, status_pemesanan, tanggal_pesan, keterangan
                FROM pemesanan
            ''')
            print("✅ Data berhasil dimigrasikan dari tabel pemesanan ke reservasi")
    except Exception as e:
        print(f"⚠️ Migration warning: {e}")
    
    conn.commit()
    conn.close()

# CRUD RESERVASI (Database table: reservasi, Function names: reservasi)
def get_all_reservasi():
    """Ambil semua data reservasi dengan join ke tabel gedung dan pengguna"""
    conn = get_db_connection()
    reservasi = conn.execute("""
        SELECT r.*, g.nama_gedung, u.nama as nama_pemesan 
        FROM reservasi r 
        JOIN gedung g ON r.gedung_id = g.gedung_id 
        JOIN pengguna u ON r.pengguna_id = u.pengguna_id 
        ORDER BY r.reservasi_id DESC
    """).fetchall()
    conn.close()
    return reservasi

def get_reservasi_by_id(reservasi_id):
    """Ambil data reservasi berdasarkan ID"""
    conn = get_db_connection()
    reservasi = conn.execute("""
        SELECT r.*, g.nama_gedung, u.nama as nama_pemesan 
        FROM reservasi r 
        JOIN gedung g ON r.gedung_id = g.gedung_id 
        JOIN pengguna u ON r.pengguna_id = u.pengguna_id 
        WHERE r.reservasi_id = ?
    """, (reservasi_id,)).fetchone()
    conn.close()
    return reservasi

def get_reservasi_by_user(pengguna_id):
    """Ambil data reservasi berdasarkan pengguna"""
    conn = get_db_connection()
    reservasi = conn.execute("""
        SELECT r.*, g.nama_gedung 
        FROM reservasi r 
        JOIN gedung g ON r.gedung_id = g.gedung_id 
        WHERE r.pengguna_id = ? 
        ORDER BY r.reservasi_id DESC
    """, (pengguna_id,)).fetchall()
    conn.close()
    return reservasi

def tambah_reservasi(gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan=""):
    """Tambah reservasi baru"""
    conn = get_db_connection()
    conn.execute("""
        INSERT INTO reservasi (gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan))
    conn.commit()
    conn.close()

def edit_status_reservasi(reservasi_id, status):
    """Edit status reservasi"""
    conn = get_db_connection()
    conn.execute("UPDATE reservasi SET status_reservasi = ? WHERE reservasi_id = ?", (status, reservasi_id))
    conn.commit()
    conn.close()

def edit_reservasi(reservasi_id, gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan=""):
    """Edit data reservasi (untuk user edit reservasi mereka)"""
    conn = get_db_connection()
    conn.execute("""
        UPDATE reservasi 
        SET gedung_id = ?, pengguna_id = ?, tanggal_mulai = ?, tanggal_selesai = ?, 
            total_hari = ?, total_harga = ?, keterangan = ?
        WHERE reservasi_id = ?
    """, (gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan, reservasi_id))
    conn.commit()
    conn.close()

def hapus_reservasi(reservasi_id):
    """Hapus reservasi"""
    conn = get_db_connection()
    conn.execute("DELETE FROM reservasi WHERE reservasi_id = ?", (reservasi_id,))
    conn.commit()
    conn.close()

# CRUD PENGGUNA (untuk login/register)
def get_pengguna_by_email(email):
    conn = get_db_connection()
    pengguna = conn.execute("SELECT * FROM pengguna WHERE email = ?", (email,)).fetchone()
    conn.close()
    return pengguna

def register_pengguna(nama, email, password, telepon=""):
    conn = get_db_connection()
    conn.execute("INSERT INTO pengguna (nama, email, password, telepon) VALUES (?, ?, ?, ?)", 
                (nama, email, password, telepon))
    conn.commit()
    conn.close()

init_db()