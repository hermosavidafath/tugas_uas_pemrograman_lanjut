from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    """
    UAS Point 30(1): Decorator untuk memastikan user sudah login
    Digunakan untuk route yang memerlukan autentikasi
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("⚠️ Silakan login terlebih dahulu untuk mengakses halaman ini.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """
    UAS Point 30(1): Decorator untuk hak akses ADMIN ONLY
    Hanya admin yang dapat mengakses route ini
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Cek apakah user sudah login
        if 'user_id' not in session:
            flash("⚠️ Anda harus login terlebih dahulu.", "warning")
            return redirect(url_for('login'))

        # Cek role admin
        if session.get('user_role') != 'admin':
            flash("🚫 Akses ditolak! Halaman ini hanya untuk ADMIN.", "danger")
            return redirect(url_for('user_dashboard') if session.get('user_role') == 'user' else url_for('beranda'))

        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    """
    UAS Point 30(1): Decorator untuk hak akses USER ONLY
    Hanya user biasa yang dapat mengakses route ini (bukan admin)
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Cek apakah user sudah login
        if 'user_id' not in session:
            flash("⚠️ Anda harus login terlebih dahulu.", "warning")
            return redirect(url_for('login'))

        # Cek role user (bukan admin)
        if session.get('user_role') != 'user':
            flash("🚫 Halaman ini khusus untuk USER biasa, bukan admin.", "warning")
            return redirect(url_for('admin_dashboard') if session.get('user_role') == 'admin' else url_for('beranda'))

        return f(*args, **kwargs)
    return decorated_function

def role_required(*allowed_roles):
    """
    UAS Point 30(1): Decorator fleksibel untuk multiple roles
    Contoh: @role_required('admin', 'user')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Cek apakah user sudah login
            if 'user_id' not in session:
                flash("⚠️ Anda harus login terlebih dahulu.", "warning")
                return redirect(url_for('login'))

            # Cek apakah role user diizinkan
            user_role = session.get('user_role')
            if user_role not in allowed_roles:
                allowed_str = ', '.join(allowed_roles)
                flash(f"🚫 Akses ditolak! Halaman ini hanya untuk: {allowed_str}. Role Anda: {user_role}", "danger")
                
                # Redirect berdasarkan role
                if user_role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user_role == 'user':
                    return redirect(url_for('user_dashboard'))
                else:
                    return redirect(url_for('beranda'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Alias untuk kemudahan penggunaan
admin_or_user_required = role_required('admin', 'user')