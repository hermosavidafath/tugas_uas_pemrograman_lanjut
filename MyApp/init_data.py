import Model647
import Model635

def init_dummy_data():
    
    
    # Data pengguna dummy
    try:
        # Admin - perlu ditambah manual ke database karena tidak ada fungsi tambah admin
        import sqlite3
        conn = sqlite3.connect("UTS5.db")
        
        # Cek apakah admin sudah ada
        existing_admin = conn.execute("SELECT * FROM pengguna WHERE email = ?", ("admin@gedung.com",)).fetchone()
        if not existing_admin:
            conn.execute("INSERT INTO pengguna (nama, email, password, telepon, role) VALUES (?, ?, ?, ?, ?)", 
                        ("Admin Sistem", "admin@gedung.com", "admin123", "081234567890", "admin"))
        
        # User biasa
        existing_user = conn.execute("SELECT * FROM pengguna WHERE email = ?", ("user@gedung.com",)).fetchone()
        if not existing_user:
            Model635.register_pengguna("User Demo", "user@gedung.com", "user123", "081234567891")
        
        conn.commit()
        conn.close()
        
        print("✅ Data pengguna berhasil ditambahkan")
    except Exception as e:
        print(f"⚠️ Error menambah pengguna: {e}")
    
    # Data gedung dummy (minimal 3 inputan sesuai soal)
    try:
        Model647.tambah_gedung(
            "Aula Utama", 
            200, 
            "AC, Sound System, Proyektor, Panggung, Kursi 200 buah", 
            1500000, 
            "", 
            "Aula utama dengan fasilitas lengkap untuk acara besar seperti seminar, konferensi, dan pernikahan."
        )
        
        Model647.tambah_gedung(
            "Ruang Serbaguna", 
            100, 
            "AC, Proyektor, Whiteboard, Kursi 100 buah", 
            800000, 
            "", 
            "Ruang serbaguna cocok untuk meeting, workshop, dan pelatihan dengan kapasitas menengah."
        )
        
        Model647.tambah_gedung(
            "Gedung Pertemuan", 
            50, 
            "AC, TV LED, Meja bundar, Kursi 50 buah", 
            500000, 
            "", 
            "Gedung pertemuan intimate untuk rapat kecil, diskusi, dan gathering keluarga."
        )
        
        Model647.tambah_gedung(
            "Ballroom Mewah", 
            300, 
            "AC Central, Sound System Premium, Lighting, Panggung Besar, Kursi 300 buah", 
            2500000, 
            "", 
            "Ballroom mewah dengan fasilitas premium untuk acara wedding, gala dinner, dan event besar."
        )
        
        Model647.tambah_gedung(
            "Ruang Kelas", 
            30, 
            "AC, Proyektor, Whiteboard, Meja Belajar, Kursi 30 buah", 
            300000, 
            "", 
            "Ruang kelas untuk pelatihan, kursus, dan workshop dengan suasana akademis."
        )
        
        print("✅ Data gedung berhasil ditambahkan")
    except Exception as e:
        print(f"⚠️ Error menambah gedung: {e}")
    
    # Data reservasi dummy
    try:
        # Reservasi dari user demo
        Model635.tambah_reservasi(1, 2, "2025-01-15", "2025-01-17", 3, 4500000, "Acara seminar nasional")
        Model635.tambah_reservasi(2, 3, "2025-01-20", "2025-01-20", 1, 800000, "Workshop internal")
        Model635.tambah_reservasi(3, 4, "2025-01-25", "2025-01-25", 1, 500000, "Rapat keluarga besar")
        
        print("✅ Data reservasi berhasil ditambahkan")
    except Exception as e:
        print(f"⚠️ Error menambah reservasi: {e}")

if __name__ == "__main__":
    print("🚀 Menginisialisasi data dummy untuk UTS Kelompok 5...")
    init_dummy_data()
    print("✅ Selesai! Data dummy telah ditambahkan ke database UTS5.db")
    print("\n📋 Info Login:")
    print("Admin - Email: admin@gedung.com, Password: admin123")
    print("User - Email: user@gedung.com, Password: user123")