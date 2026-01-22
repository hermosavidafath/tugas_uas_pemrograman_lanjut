#!/usr/bin/env python3
"""
Script untuk membersihkan database UTS5.db
Menghapus data yang tidak sesuai dengan sistem 2 role (admin, user)
"""

import sqlite3
import os

def cleanup_database():
    print("🧹 Membersihkan database UTS5.db...")
    
    # Backup database dulu
    if os.path.exists("UTS5.db"):
        import shutil
        shutil.copy("UTS5.db", "UTS5_backup.db")
        print("✅ Backup database dibuat: UTS5_backup.db")
    
    conn = sqlite3.connect("UTS5.db")
    conn.row_factory = sqlite3.Row
    
    try:
        # 1. Hapus user dengan role yang tidak valid
        print("\n1. Membersihkan user dengan role tidak valid...")
        invalid_users = conn.execute("SELECT * FROM pengguna WHERE role NOT IN ('admin', 'user')").fetchall()
        
        for user in invalid_users:
            print(f"   🗑️ Menghapus user: {user['nama']} (role: {user['role']})")
        
        conn.execute("DELETE FROM pengguna WHERE role NOT IN ('admin', 'user')")
        
        # 2. Hapus reservasi dengan gedung_id yang tidak ada
        print("\n2. Membersihkan reservasi dengan gedung_id tidak valid...")
        invalid_reservasi = conn.execute("""
            SELECT r.* FROM reservasi r 
            LEFT JOIN gedung g ON r.gedung_id = g.gedung_id 
            WHERE g.gedung_id IS NULL
        """).fetchall()
        
        for reservasi in invalid_reservasi:
            print(f"   🗑️ Menghapus reservasi ID {reservasi['reservasi_id']} (gedung_id: {reservasi['gedung_id']} tidak ada)")
        
        conn.execute("""
            DELETE FROM reservasi 
            WHERE gedung_id NOT IN (SELECT gedung_id FROM gedung)
        """)
        
        # 3. Hapus reservasi dengan pengguna_id yang tidak ada
        print("\n3. Membersihkan reservasi dengan pengguna_id tidak valid...")
        invalid_user_reservasi = conn.execute("""
            SELECT r.* FROM reservasi r 
            LEFT JOIN pengguna p ON r.pengguna_id = p.pengguna_id 
            WHERE p.pengguna_id IS NULL
        """).fetchall()
        
        for reservasi in invalid_user_reservasi:
            print(f"   🗑️ Menghapus reservasi ID {reservasi['reservasi_id']} (pengguna_id: {reservasi['pengguna_id']} tidak ada)")
        
        conn.execute("""
            DELETE FROM reservasi 
            WHERE pengguna_id NOT IN (SELECT pengguna_id FROM pengguna)
        """)
        
        # 4. Pastikan hanya ada admin dan user yang valid
        print("\n4. Memastikan user credentials yang benar...")
        
        # Cek admin
        admin = conn.execute("SELECT * FROM pengguna WHERE email = 'admin@gedung.com'").fetchone()
        if not admin:
            conn.execute("""
                INSERT INTO pengguna (nama, email, password, telepon, role) 
                VALUES ('Admin Sistem', 'admin@gedung.com', 'admin123', '081234567890', 'admin')
            """)
            print("   ✅ Admin user dibuat")
        elif admin['role'] != 'admin':
            conn.execute("UPDATE pengguna SET role = 'admin' WHERE email = 'admin@gedung.com'")
            print("   ✅ Admin role diperbaiki")
        
        # Cek user demo
        user = conn.execute("SELECT * FROM pengguna WHERE email = 'user@gedung.com'").fetchone()
        if not user:
            conn.execute("""
                INSERT INTO pengguna (nama, email, password, telepon, role) 
                VALUES ('User Demo', 'user@gedung.com', 'user123', '081234567891', 'user')
            """)
            print("   ✅ User demo dibuat")
        elif user['role'] != 'user':
            conn.execute("UPDATE pengguna SET role = 'user' WHERE email = 'user@gedung.com'")
            print("   ✅ User demo role diperbaiki")
        
        # 5. Update role user lain jadi 'user'
        conn.execute("UPDATE pengguna SET role = 'user' WHERE role != 'admin' AND email != 'admin@gedung.com'")
        
        conn.commit()
        
        # 6. Tampilkan hasil akhir
        print("\n" + "="*50)
        print("📊 HASIL AKHIR SETELAH CLEANUP:")
        print("="*50)
        
        print("\n👥 PENGGUNA:")
        users = conn.execute("SELECT pengguna_id, nama, email, role FROM pengguna ORDER BY pengguna_id").fetchall()
        for user in users:
            print(f"   {user['pengguna_id']}. {user['nama']} ({user['email']}) - Role: {user['role']}")
        
        print(f"\n🏢 GEDUNG: {conn.execute('SELECT COUNT(*) FROM gedung').fetchone()[0]} gedung")
        
        print(f"\n📋 RESERVASI: {conn.execute('SELECT COUNT(*) FROM reservasi').fetchone()[0]} reservasi")
        reservasi_stats = conn.execute("""
            SELECT status_reservasi, COUNT(*) as count 
            FROM reservasi 
            GROUP BY status_reservasi
        """).fetchall()
        for stat in reservasi_stats:
            print(f"   - {stat['status_reservasi']}: {stat['count']}")
        
        print("\n✅ Database berhasil dibersihkan!")
        print("✅ Sistem sekarang hanya memiliki 2 role: admin dan user")
        print("✅ Semua foreign key constraints valid")
        print("✅ Data siap untuk presentasi UAS")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    cleanup_database()