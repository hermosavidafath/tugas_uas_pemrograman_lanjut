#!/usr/bin/env python3
"""
Test script untuk memastikan Flask terhubung dengan API Express.js
"""

from api_client import api_client
import json

def test_api_connection():
    print("🧪 Testing Flask-API Connection...")
    print("=" * 50)
    
    # Test 1: Koneksi dasar
    print("1. Testing basic connection...")
    result = api_client.test_connection()
    if result.get('success'):
        print("   ✅ API connection successful!")
        print(f"   📝 Message: {result.get('message')}")
    else:
        print("   ❌ API connection failed!")
        print(f"   🚨 Error: {result.get('error')}")
        return False
    
    # Test 2: Get gedung
    print("\n2. Testing get gedung...")
    result = api_client.get_all_gedung(page=1, limit=3)
    if result.get('success'):
        gedung_count = len(result.get('data', []))
        print(f"   ✅ Successfully retrieved {gedung_count} gedung")
        if gedung_count > 0:
            first_gedung = result['data'][0]
            print(f"   📋 First gedung: {first_gedung.get('nama_gedung')}")
    else:
        print("   ❌ Failed to get gedung!")
        print(f"   🚨 Error: {result.get('error')}")
    
    # Test 3: Get reservasi
    print("\n3. Testing get reservasi...")
    result = api_client.get_all_reservasi(page=1, limit=3)
    if result.get('success'):
        reservasi_count = len(result.get('data', []))
        print(f"   ✅ Successfully retrieved {reservasi_count} reservasi")
        if reservasi_count > 0:
            first_reservasi = result['data'][0]
            print(f"   📋 First reservasi ID: {first_reservasi.get('reservasi_id')}")
    else:
        print("   ❌ Failed to get reservasi!")
        print(f"   🚨 Error: {result.get('error')}")
    
    # Test 4: Get statistics
    print("\n4. Testing get statistics...")
    result = api_client.get_stats()
    if result.get('success'):
        stats = result.get('data', {})
        print("   ✅ Successfully retrieved statistics:")
        print(f"   📊 Total Gedung: {stats.get('total_gedung', 0)}")
        print(f"   📊 Total Reservasi: {stats.get('total_reservasi', 0)}")
        print(f"   📊 Pending: {stats.get('reservasi_pending', 0)}")
        print(f"   📊 Approved: {stats.get('reservasi_approved', 0)}")
    else:
        print("   ❌ Failed to get statistics!")
        print(f"   🚨 Error: {result.get('error')}")
    
    print("\n" + "=" * 50)
    print("🎉 Flask-API Connection Test Complete!")
    print("\n💡 Tips:")
    print("   - Make sure API server is running on http://localhost:3000")
    print("   - Make sure Flask server is running on http://127.0.0.1:5000")
    print("   - Both servers should be accessing the same UTS5.db database")
    
    return True

if __name__ == "__main__":
    test_api_connection()