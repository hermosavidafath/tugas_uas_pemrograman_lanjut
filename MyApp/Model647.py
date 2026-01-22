import sqlite3

DB_NAME = "UTS5.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # Tabel gedung
    conn.execute('''
        CREATE TABLE IF NOT EXISTS gedung (
            gedung_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_gedung TEXT NOT NULL,
            kapasitas INTEGER NOT NULL,
            fasilitas TEXT,
            harga_per_hari REAL NOT NULL,
            status TEXT DEFAULT 'tersedia',
            foto_gedung TEXT,
            deskripsi TEXT
        )
    ''')
    
    # Tabel pengguna
    conn.execute('''
        CREATE TABLE IF NOT EXISTS pengguna (
            pengguna_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            telepon TEXT,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    conn.commit()
    conn.close()

# CRUD GEDUNG
def get_all_gedung():
    conn = get_db_connection()
    gedung = conn.execute("SELECT * FROM gedung ORDER BY gedung_id DESC").fetchall()
    conn.close()
    return gedung

def get_gedung_with_pagination(page=1, per_page=5):
    """Get gedung with pagination"""
    conn = get_db_connection()
    
    # Hitung offset
    offset = (page - 1) * per_page
    
    # Query untuk total data
    total_query = "SELECT COUNT(*) as total FROM gedung"
    total_result = conn.execute(total_query).fetchone()
    total = total_result['total']
    
    # Query untuk data dengan limit dan offset
    data_query = """
        SELECT * FROM gedung 
        ORDER BY gedung_id DESC 
        LIMIT ? OFFSET ?
    """
    gedung = conn.execute(data_query, (per_page, offset)).fetchall()
    
    conn.close()
    
    # Hitung pagination info
    total_pages = (total + per_page - 1) // per_page  # Ceiling division
    has_prev = page > 1
    has_next = page < total_pages
    
    return {
        'data': gedung,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'has_prev': has_prev,
            'has_next': has_next,
            'prev_num': page - 1 if has_prev else None,
            'next_num': page + 1 if has_next else None
        }
    }

def get_gedung_by_id(gedung_id):
    conn = get_db_connection()
    gedung = conn.execute("SELECT * FROM gedung WHERE gedung_id = ?", (gedung_id,)).fetchone()
    conn.close()
    return gedung

def tambah_gedung(nama_gedung, kapasitas, fasilitas, harga_per_hari, foto_gedung="", deskripsi=""):
    conn = get_db_connection()
    conn.execute("INSERT INTO gedung (nama_gedung, kapasitas, fasilitas, harga_per_hari, foto_gedung, deskripsi) VALUES (?, ?, ?, ?, ?, ?)", 
                (nama_gedung, kapasitas, fasilitas, harga_per_hari, foto_gedung, deskripsi))
    conn.commit()
    conn.close()

def edit_gedung(gedung_id, nama_gedung, kapasitas, fasilitas, harga_per_hari, foto_gedung="", deskripsi=""):
    conn = get_db_connection()
    conn.execute("UPDATE gedung SET nama_gedung = ?, kapasitas = ?, fasilitas = ?, harga_per_hari = ?, foto_gedung = ?, deskripsi = ? WHERE gedung_id = ?", 
                (nama_gedung, kapasitas, fasilitas, harga_per_hari, foto_gedung, deskripsi, gedung_id))
    conn.commit()
    conn.close()

def hapus_gedung(gedung_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM gedung WHERE gedung_id = ?", (gedung_id,))
    conn.commit()
    conn.close()

init_db()