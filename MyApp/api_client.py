import requests
import json
from typing import Dict, List, Optional

class APIClient:
    """Client untuk berkomunikasi dengan API Express.js"""
    
    def __init__(self, base_url: str = "http://localhost:3000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict:
        """Helper method untuk membuat HTTP request"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data)
            elif method.upper() == 'PUT':
                response = self.session.put(url, json=data)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'error': 'API server tidak dapat dijangkau. Pastikan API berjalan di http://localhost:3000'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Error koneksi API: {str(e)}'
            }
        except json.JSONDecodeError:
            return {
                'success': False,
                'error': 'Response API tidak valid'
            }
    
    # ===== GEDUNG API METHODS =====
    
    def get_all_gedung(self, page: int = 1, limit: int = 10) -> Dict:
        """Ambil semua gedung dengan pagination"""
        params = {'page': page, 'limit': limit}
        return self._make_request('GET', '/gedung', params=params)
    
    def get_gedung_by_id(self, gedung_id: int) -> Dict:
        """Ambil gedung berdasarkan ID"""
        return self._make_request('GET', f'/gedung/{gedung_id}')
    
    def create_gedung(self, data: Dict) -> Dict:
        """Tambah gedung baru"""
        return self._make_request('POST', '/gedung', data=data)
    
    def update_gedung(self, gedung_id: int, data: Dict) -> Dict:
        """Update gedung"""
        return self._make_request('PUT', f'/gedung/{gedung_id}', data=data)
    
    def delete_gedung(self, gedung_id: int) -> Dict:
        """Hapus gedung"""
        return self._make_request('DELETE', f'/gedung/{gedung_id}')
    
    # ===== RESERVASI API METHODS =====
    
    def get_all_reservasi(self, page: int = 1, limit: int = 10) -> Dict:
        """Ambil semua reservasi dengan pagination"""
        params = {'page': page, 'limit': limit}
        return self._make_request('GET', '/reservasi', params=params)
    
    def get_reservasi_by_id(self, reservasi_id: int) -> Dict:
        """Ambil reservasi berdasarkan ID"""
        return self._make_request('GET', f'/reservasi/{reservasi_id}')
    
    def create_reservasi(self, data: Dict) -> Dict:
        """Tambah reservasi baru"""
        return self._make_request('POST', '/reservasi', data=data)
    
    def update_reservasi(self, reservasi_id: int, data: Dict) -> Dict:
        """Update reservasi"""
        return self._make_request('PUT', f'/reservasi/{reservasi_id}', data=data)
    
    def delete_reservasi(self, reservasi_id: int) -> Dict:
        """Hapus reservasi"""
        return self._make_request('DELETE', f'/reservasi/{reservasi_id}')
    
    # ===== PENGGUNA API METHODS =====
    
    def get_all_pengguna(self, page: int = 1, limit: int = 10) -> Dict:
        """Ambil semua pengguna dengan pagination"""
        params = {'page': page, 'limit': limit}
        return self._make_request('GET', '/pengguna', params=params)
    
    # ===== STATISTIK API METHODS =====
    
    def get_stats(self) -> Dict:
        """Ambil statistik sistem"""
        return self._make_request('GET', '/stats')
    
    # ===== UTILITY METHODS =====
    
    def test_connection(self) -> Dict:
        """Test koneksi ke API"""
        return self._make_request('GET', '/')

# Instance global untuk digunakan di seluruh aplikasi
api_client = APIClient()