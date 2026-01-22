from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
import math
import Model647  # Model Astiwi (647) - untuk login/register saja
import Model635  # Model Fathya (635) - untuk login/register saja
from datetime import datetime, timedelta
from decorators import login_required, admin_required, user_required, role_required, admin_or_user_required
from api_client import api_client  # Client untuk API Express.js

app = Flask(__name__)
app.secret_key = 'reservasi_gedung_kelompok5'

# === HALAMAN UTAMA ===
@app.route('/')
@app.route('/beranda')
def beranda():
    # Ambil gedung dari API
    result = api_client.get_all_gedung(page=1, limit=3)
    if result.get('success'):
        gedung_terbaru = result.get('data', [])
    else:
        gedung_terbaru = []
        flash(f'Gagal memuat data gedung: {result.get("error", "Unknown error")}', 'warning')
    
    return render_template('beranda.html', gedung=gedung_terbaru)

@app.route('/tentang')
def tentang():
    return render_template('tentang.html')

@app.route('/kontak')
def kontak():
    return render_template('kontak.html')

# === GEDUNG ===
@app.route('/gedung')
def daftar_gedung():
    page = request.args.get('page', 1, type=int)
    per_page = 6  # 6 gedung per halaman
    
    # Ambil data dari API
    result = api_client.get_all_gedung(page=page, limit=per_page)
    
    if result.get('success'):
        gedung = result.get('data', [])
        pagination = result.get('pagination', {})
    else:
        gedung = []
        pagination = {}
        flash(f'Gagal memuat data gedung: {result.get("error", "Unknown error")}', 'danger')
    
    return render_template('daftar_gedung.html', gedung=gedung, pagination=pagination)

@app.route('/gedung/<int:id>')
def detail_gedung(id):
    # Ambil data dari API
    result = api_client.get_gedung_by_id(id)
    
    if result.get('success'):
        gedung = result.get('data')
    else:
        gedung = None
        flash(f'Gedung tidak ditemukan: {result.get("error", "Unknown error")}', 'danger')
        return redirect(url_for('daftar_gedung'))
    
    return render_template('detail_gedung.html', gedung=gedung)

@app.route('/pesan/<int:gedung_id>', methods=['GET', 'POST'])
@admin_or_user_required  # Admin dan user bisa reservasi
def reservasi(gedung_id):
    # Ambil data gedung dari API
    result = api_client.get_gedung_by_id(gedung_id)
    
    if not result.get('success'):
        flash(f'Gedung tidak ditemukan: {result.get("error", "Unknown error")}', 'danger')
        return redirect(url_for('daftar_gedung'))
    
    gedung = result.get('data')
    
    if request.method == 'POST':
        tanggal_mulai = request.form.get('tanggal_mulai')
        tanggal_selesai = request.form.get('tanggal_selesai')
        keterangan = request.form.get('keterangan', '')
        
        # Hitung total hari dan harga
        start_date = datetime.strptime(tanggal_mulai, '%Y-%m-%d')
        end_date = datetime.strptime(tanggal_selesai, '%Y-%m-%d')
        total_hari = (end_date - start_date).days + 1
        total_harga = total_hari * gedung['harga_per_hari']
        
        # Data untuk API
        reservasi_data = {
            'gedung_id': gedung_id,
            'pengguna_id': session['user_id'],
            'tanggal_mulai': tanggal_mulai,
            'tanggal_selesai': tanggal_selesai,
            'total_hari': total_hari,
            'total_harga': total_harga,
            'keterangan': keterangan,
            'status_reservasi': 'pending'
        }
        
        # Kirim ke API
        api_result = api_client.create_reservasi(reservasi_data)
        
        if api_result.get('success'):
            flash('Reservasi berhasil dibuat!', 'success')
            return redirect(url_for('riwayat_reservasi'))
        else:
            flash(f'Gagal membuat reservasi: {api_result.get("error", "Unknown error")}', 'danger')
    
    return render_template('form_reservasi.html', gedung=gedung)

@app.route('/riwayat')
@admin_or_user_required  # Admin dan user bisa lihat riwayat
def riwayat_reservasi():
    # Ambil semua reservasi dari API
    result = api_client.get_all_reservasi(page=1, limit=100)  # Ambil banyak data
    
    if result.get('success'):
        all_reservasi = result.get('data', [])
        
        # Filter berdasarkan role
        user_role = session.get('user_role')
        if user_role == 'admin':
            reservasi = all_reservasi
            is_admin = True
        else:
            # Filter hanya reservasi milik user
            reservasi = [r for r in all_reservasi if r.get('pengguna_id') == session['user_id']]
            is_admin = False
    else:
        reservasi = []
        is_admin = session.get('user_role') == 'admin'
        flash(f'Gagal memuat data reservasi: {result.get("error", "Unknown error")}', 'warning')
    
    return render_template('riwayat_reservasi.html', pemesanan=reservasi, is_admin=is_admin)

@app.route('/reservasi/edit/<int:id>', methods=['GET', 'POST'])
@admin_or_user_required  # Admin dan user bisa edit reservasi
def edit_reservasi(id):
    # Ambil data reservasi dari API
    result = api_client.get_reservasi_by_id(id)
    
    if not result.get('success'):
        flash(f'Reservasi tidak ditemukan: {result.get("error", "Unknown error")}', 'danger')
        return redirect(url_for('riwayat_reservasi'))
    
    reservasi = result.get('data')
    
    # Cek apakah user bisa edit (hanya milik sendiri atau admin)
    if session.get('user_role') != 'admin' and reservasi['pengguna_id'] != session['user_id']:
        flash('Anda tidak memiliki akses untuk mengedit reservasi ini', 'danger')
        return redirect(url_for('riwayat_reservasi'))
    
    # Cek apakah reservasi masih bisa diedit (status pending)
    if reservasi['status_reservasi'] != 'pending':
        flash('Reservasi yang sudah diproses tidak dapat diedit', 'warning')
        return redirect(url_for('riwayat_reservasi'))
    
    # Ambil data gedung dari API
    gedung_result = api_client.get_gedung_by_id(reservasi['gedung_id'])
    if not gedung_result.get('success'):
        flash('Gagal memuat data gedung', 'danger')
        return redirect(url_for('riwayat_reservasi'))
    
    gedung = gedung_result.get('data')
    
    if request.method == 'POST':
        tanggal_mulai = request.form.get('tanggal_mulai')
        tanggal_selesai = request.form.get('tanggal_selesai')
        keterangan = request.form.get('keterangan', '')
        
        # Hitung total hari dan harga
        start_date = datetime.strptime(tanggal_mulai, '%Y-%m-%d')
        end_date = datetime.strptime(tanggal_selesai, '%Y-%m-%d')
        total_hari = (end_date - start_date).days + 1
        total_harga = total_hari * gedung['harga_per_hari']
        
        # Data untuk API
        update_data = {
            'gedung_id': reservasi['gedung_id'],
            'pengguna_id': reservasi['pengguna_id'],
            'tanggal_mulai': tanggal_mulai,
            'tanggal_selesai': tanggal_selesai,
            'total_hari': total_hari,
            'total_harga': total_harga,
            'keterangan': keterangan,
            'status_reservasi': 'pending'  # Reset ke pending
        }
        
        # Update via API
        api_result = api_client.update_reservasi(id, update_data)
        
        if api_result.get('success'):
            flash('Reservasi berhasil diperbarui!', 'success')
            return redirect(url_for('riwayat_reservasi'))
        else:
            flash(f'Gagal memperbarui reservasi: {api_result.get("error", "Unknown error")}', 'danger')
    
    return render_template('form_edit_reservasi.html', reservasi=reservasi, gedung=gedung)

@app.route('/reservasi/hapus/<int:id>', methods=['POST'])
@admin_or_user_required  # Admin dan user bisa hapus reservasi
def hapus_reservasi(id):
    # Ambil data reservasi dari API
    result = api_client.get_reservasi_by_id(id)
    
    if not result.get('success'):
        return jsonify({
            'success': False,
            'error': f'Reservasi tidak ditemukan: {result.get("error", "Unknown error")}'
        }), 404
    
    reservasi = result.get('data')
    
    # Cek apakah user bisa hapus (hanya milik sendiri atau admin)
    if session.get('user_role') != 'admin' and reservasi['pengguna_id'] != session['user_id']:
        return jsonify({
            'success': False,
            'error': 'Anda tidak memiliki akses untuk menghapus reservasi ini'
        }), 403
    
    # Cek apakah reservasi masih bisa dihapus (status pending)
    if reservasi['status_reservasi'] != 'pending':
        return jsonify({
            'success': False,
            'error': 'Reservasi yang sudah diproses tidak dapat dihapus'
        }), 400
    
    # Hapus via API
    api_result = api_client.delete_reservasi(id)
    
    if api_result.get('success'):
        return jsonify({
            'success': True,
            'message': 'Reservasi berhasil dihapus!'
        })
    else:
        return jsonify({
            'success': False,
            'error': f'Gagal menghapus reservasi: {api_result.get("error", "Unknown error")}'
        }), 500

# === LOGIN & REGISTER ===
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        pengguna = Model635.get_pengguna_by_email(email)
        if pengguna and pengguna['password'] == password:
            session['user_id'] = pengguna['pengguna_id']
            session['user_name'] = pengguna['nama']
            session['user_role'] = pengguna['role']
            session['user_email'] = pengguna['email']
            flash(f'Selamat datang, {pengguna["nama"]}!', 'success')
            
            # Redirect berdasarkan role (hanya admin dan user)
            if pengguna['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif pengguna['role'] == 'user':
                return redirect(url_for('user_dashboard'))
            else:
                # Role tidak valid, logout dan redirect
                session.clear()
                flash('Role tidak valid. Sistem hanya mendukung admin dan user.', 'danger')
                return redirect(url_for('login'))
        else:
            flash('Email atau password salah', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nama = request.form.get('nama')
        email = request.form.get('email')
        password = request.form.get('password')
        telepon = request.form.get('telepon', '')
        
        try:
            Model635.register_pengguna(nama, email, password, telepon)
            flash('Registrasi berhasil! Silakan login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Gagal registrasi: {e}', 'danger')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout', 'info')
    return redirect(url_for('beranda'))

@app.route('/fathya')
@user_required
def user_dashboard():
    """Dashboard khusus untuk user biasa"""
    # Ambil statistik reservasi user
    result = api_client.get_all_reservasi(page=1, limit=100)
    
    if result.get('success'):
        all_reservasi = result.get('data', [])
        # Filter hanya reservasi milik user
        user_reservasi = [r for r in all_reservasi if r.get('pengguna_id') == session['user_id']]
        
        # Hitung statistik user
        total_reservasi = len(user_reservasi)
        pending_reservasi = len([r for r in user_reservasi if r.get('status_reservasi') == 'pending'])
        approved_reservasi = len([r for r in user_reservasi if r.get('status_reservasi') == 'approved'])
        rejected_reservasi = len([r for r in user_reservasi if r.get('status_reservasi') == 'rejected'])
        
        # Hitung total pengeluaran (hanya yang approved)
        total_pengeluaran = sum([r.get('total_harga', 0) for r in user_reservasi if r.get('status_reservasi') == 'approved'])
    else:
        user_reservasi = []
        total_reservasi = pending_reservasi = approved_reservasi = rejected_reservasi = 0
        total_pengeluaran = 0
        flash(f'Gagal memuat data reservasi: {result.get("error", "Unknown error")}', 'warning')
    
    return render_template('user_dashboard.html', 
                         total_reservasi=total_reservasi,
                         pending_reservasi=pending_reservasi,
                         approved_reservasi=approved_reservasi,
                         rejected_reservasi=rejected_reservasi,
                         total_pengeluaran=total_pengeluaran,
                         recent_reservasi=user_reservasi[:5])  # 5 reservasi terbaru

@app.route('/admin')
@admin_required
def admin_dashboard():
    # Ambil statistik dari API
    stats_result = api_client.get_stats()
    
    if stats_result.get('success'):
        stats = stats_result.get('data', {})
        total_gedung = stats.get('total_gedung', 0)
        total_reservasi = stats.get('total_reservasi', 0)
    else:
        total_gedung = 0
        total_reservasi = 0
        flash(f'Gagal memuat statistik: {stats_result.get("error", "Unknown error")}', 'warning')
    
    return render_template('admin_dashboard.html', total_gedung=total_gedung, total_reservasi=total_reservasi)

@app.route('/admin/gedung')
@admin_required
def admin_gedung():
    # Ambil semua gedung dari API
    result = api_client.get_all_gedung(page=1, limit=100)  # Ambil banyak data
    
    if result.get('success'):
        gedung = result.get('data', [])
    else:
        gedung = []
        flash(f'Gagal memuat data gedung: {result.get("error", "Unknown error")}', 'danger')
    
    return render_template('admin_gedung.html', gedung=gedung)

@app.route('/admin/gedung/tambah', methods=['GET', 'POST'])
@admin_required
def admin_tambah_gedung():
    if request.method == 'POST':
        nama_gedung = request.form.get('nama_gedung')
        kapasitas = int(request.form.get('kapasitas'))
        fasilitas = request.form.get('fasilitas')
        harga_per_hari = float(request.form.get('harga_per_hari'))
        deskripsi = request.form.get('deskripsi', '')
        
        # Data untuk API
        gedung_data = {
            'nama_gedung': nama_gedung,
            'kapasitas': kapasitas,
            'fasilitas': fasilitas,
            'harga_per_hari': harga_per_hari,
            'deskripsi': deskripsi,
            'foto_gedung': '',
            'status': 'tersedia'
        }
        
        # Kirim ke API
        result = api_client.create_gedung(gedung_data)
        
        if result.get('success'):
            flash('Gedung berhasil ditambahkan!', 'success')
            return redirect(url_for('admin_gedung'))
        else:
            flash(f'Gagal menambah gedung: {result.get("error", "Unknown error")}', 'danger')
    
    return render_template('admin_form_gedung.html', action='Tambah', gedung=None)

@app.route('/admin/gedung/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_gedung(id):
    # Ambil data gedung dari API
    result = api_client.get_gedung_by_id(id)
    
    if not result.get('success'):
        flash(f'Gedung tidak ditemukan: {result.get("error", "Unknown error")}', 'danger')
        return redirect(url_for('admin_gedung'))
    
    gedung = result.get('data')
    
    if request.method == 'POST':
        nama_gedung = request.form.get('nama_gedung')
        kapasitas = int(request.form.get('kapasitas'))
        fasilitas = request.form.get('fasilitas')
        harga_per_hari = float(request.form.get('harga_per_hari'))
        deskripsi = request.form.get('deskripsi', '')
        
        # Data untuk API
        update_data = {
            'nama_gedung': nama_gedung,
            'kapasitas': kapasitas,
            'fasilitas': fasilitas,
            'harga_per_hari': harga_per_hari,
            'deskripsi': deskripsi,
            'foto_gedung': gedung.get('foto_gedung', ''),
            'status': gedung.get('status', 'tersedia')
        }
        
        # Update via API
        api_result = api_client.update_gedung(id, update_data)
        
        if api_result.get('success'):
            flash('Gedung berhasil diperbarui!', 'success')
            return redirect(url_for('admin_gedung'))
        else:
            flash(f'Gagal memperbarui gedung: {api_result.get("error", "Unknown error")}', 'danger')
    
    return render_template('admin_form_gedung.html', action='Edit', gedung=gedung)

@app.route('/admin/gedung/hapus/<int:id>', methods=['POST'])
@admin_required
def admin_hapus_gedung(id):
    # Hapus via API
    result = api_client.delete_gedung(id)
    
    if result.get('success'):
        return jsonify({
            'success': True,
            'message': 'Data berhasil dihapus!'
        })
    else:
        return jsonify({
            'success': False,
            'error': result.get('error', 'Unknown error')
        }), 500

@app.route('/admin/reservasi')
@admin_required
def admin_reservasi():
    # Ambil semua reservasi dari API
    result = api_client.get_all_reservasi(page=1, limit=100)  # Ambil banyak data
    
    if result.get('success'):
        reservasi = result.get('data', [])
    else:
        reservasi = []
        flash(f'Gagal memuat data reservasi: {result.get("error", "Unknown error")}', 'danger')
    
    return render_template('admin_reservasi.html', pemesanan=reservasi)

@app.route('/admin/reservasi/status/<int:id>', methods=['POST'])
@admin_required
def admin_update_status(id):
    status = request.form.get('status')
    
    # Ambil data reservasi dari API
    result = api_client.get_reservasi_by_id(id)
    
    if not result.get('success'):
        return jsonify({
            'success': False,
            'error': f'Reservasi tidak ditemukan: {result.get("error", "Unknown error")}'
        }), 404
    
    reservasi = result.get('data')
    
    # Update data dengan status baru
    update_data = {
        'gedung_id': reservasi['gedung_id'],
        'pengguna_id': reservasi['pengguna_id'],
        'tanggal_mulai': reservasi['tanggal_mulai'],
        'tanggal_selesai': reservasi['tanggal_selesai'],
        'total_hari': reservasi['total_hari'],
        'total_harga': reservasi['total_harga'],
        'keterangan': reservasi.get('keterangan', ''),
        'status_reservasi': status
    }
    
    # Update via API
    api_result = api_client.update_reservasi(id, update_data)
    
    if api_result.get('success'):
        message = 'Reservasi berhasil diapprove!' if status == 'approved' else 'Reservasi berhasil direject!' if status == 'rejected' else 'Status reservasi berhasil diperbarui!'
        return jsonify({
            'success': True,
            'message': message
        })
    else:
        return jsonify({
            'success': False,
            'error': api_result.get('error', 'Unknown error')
        }), 500

if __name__ == '__main__':
    app.run(debug=True)