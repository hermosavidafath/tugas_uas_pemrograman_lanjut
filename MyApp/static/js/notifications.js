/**
 * Server Notification System
 * Menampilkan notifikasi dengan format "127.0.0.1:5000 says"
 */

// Function untuk menampilkan notifikasi seperti "127.0.0.1:5000 says"
function showServerNotification(message, type = 'success') {
    const serverUrl = window.location.origin;
    const serverMessage = `${serverUrl} says:\n\n${message}`;
    
    if (type === 'success') {
        alert(`✅ ${serverMessage}`);
    } else if (type === 'error') {
        alert(`❌ ${serverMessage}`);
    } else if (type === 'warning') {
        alert(`⚠️ ${serverMessage}`);
    } else if (type === 'info') {
        alert(`ℹ️ ${serverMessage}`);
    } else {
        alert(serverMessage);
    }
}

// Function untuk CRUD operations dengan notifikasi
function performCRUDOperation(url, method, data, successMessage, errorMessage) {
    const options = {
        method: method,
        headers: {}
    };
    
    if (data) {
        if (data instanceof FormData) {
            options.body = data;
        } else {
            options.headers['Content-Type'] = 'application/json';
            options.body = JSON.stringify(data);
        }
    }
    
    return fetch(url, options)
        .then(response => {
            if (response.ok) {
                return response.json();
            } else {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
        })
        .then(result => {
            if (result.success) {
                showServerNotification(successMessage || result.message || 'Operasi berhasil!', 'success');
                return result;
            } else {
                throw new Error(result.error || 'Operasi gagal');
            }
        })
        .catch(error => {
            showServerNotification(errorMessage || error.message || 'Terjadi kesalahan', 'error');
            throw error;
        });
}

// Function untuk konfirmasi dengan notifikasi
function confirmWithNotification(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Export functions untuk digunakan di halaman lain
window.showServerNotification = showServerNotification;
window.performCRUDOperation = performCRUDOperation;
window.confirmWithNotification = confirmWithNotification;