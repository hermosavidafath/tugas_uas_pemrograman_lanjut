#!/usr/bin/env python3
import sqlite3
import os

def check_database(db_name):
    if not os.path.exists(db_name):
        print(f"❌ {db_name} tidak ditemukan")
        return
    
    print(f"\n{'='*50}")
    print(f"📊 DATABASE: {db_name}")
    print(f"{'='*50}")
    
    try:
        conn = sqlite3.connect(db_name)
        conn.row_factory = sqlite3.Row
        
        # Cek pengguna
        print("\n👥 PENGGUNA:")
        users = conn.execute("SELECT pengguna_id, nama, email, role FROM pengguna ORDER BY pengguna_id").fetchall()
        for user in users:
            print(f"   {user['pengguna_id']}. {user['nama']} ({user['email']}) - Role: {user['role']}")
        
        # Cek gedung
        gedung_count = conn.execute("SELECT COUNT(*) FROM gedung").fetchone()[0]
        print(f"\n🏢 GEDUNG: {gedung_count} gedung")
        
        # Cek reservasi
        reservasi_count = conn.execute("SELECT COUNT(*) FROM reservasi").fetchone()[0]
        print(f"\n📋 RESERVASI: {reservasi_count} reservasi")
        
        # Cek status reservasi
        try:
            stats = conn.execute("SELECT status_reservasi, COUNT(*) as count FROM reservasi GROUP BY status_reservasi").fetchall()
            for stat in stats:
                print(f"   - {stat['status_reservasi']}: {stat['count']}")
        except:
            pass
        
        # Cek role yang ada
        roles = conn.execute("SELECT DISTINCT role FROM pengguna").fetchall()
        role_list = [r['role'] for r in roles]
        print(f"\n🔐 ROLES: {', '.join(role_list)}")
        
        # Cek apakah ada data yang tidak valid
        invalid_reservasi = conn.execute("""
            SELECT COUNT(*) FROM reservasi r 
            LEFT JOIN gedung g ON r.gedung_id = g.gedung_id 
            WHERE g.gedung_id IS NULL
        """).fetchone()[0]
        
        invalid_users = conn.execute("SELECT COUNT(*) FROM pengguna WHERE role NOT IN ('admin', 'user')").fetchone()[0]
        
        print(f"\n⚠️ DATA VALIDATION:")
        print(f"   - Invalid reservasi (gedung tidak ada): {invalid_reservasi}")
        print(f"   - Invalid users (role bukan admin/user): {invalid_users}")
        
        if invalid_reservasi == 0 and invalid_users == 0:
            print("   ✅ Semua data VALID untuk UAS!")
        else:
            print("   ❌ Ada data yang perlu dibersihkan")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error membaca database: {e}")

if __name__ == "__main__":
    print("🔍 CHECKING DATABASES...")
    
    # Cek UTS5.db (current)
    check_database("UTS5.db")
    
    # Cek UTS5_backup.db
    check_database("UTS5_backup.db")
    
    print(f"\n{'='*50}")
    print("💡 REKOMENDASI:")
    print("="*50)
    print("✅ UTS5.db = Database yang sudah dibersihkan (GUNAKAN INI)")
    print("📦 UTS5_backup.db = Database asli sebelum cleanup (backup)")
    print("\nUntuk presentasi UAS, gunakan UTS5.db yang sudah bersih!")