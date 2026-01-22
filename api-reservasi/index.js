const express = require("express");
const sqlite3 = require("sqlite3").verbose();
const cors = require("cors");
const path = require("path");

const app = express();
const PORT = 3000;

// Middleware
app.use(express.json());
app.use(cors());
app.use(express.urlencoded({ extended: true }));

// Database connection
const dbPath = path.join(__dirname, "../MyApp/UTS5.db");
const db = new sqlite3.Database(dbPath, (err) => {
    if (err) {
        console.error("❌ Database tidak bisa dibuka:", err.message);
    } else {
        console.log("✅ Berhasil koneksi ke database UTS5.db");
    }
});

// Helper function untuk pagination
const getPaginationData = (page, limit, total) => {
    return {
        current_page: page,
        per_page: limit,
        total_data: total,
        total_pages: Math.ceil(total / limit),
        has_next: page < Math.ceil(total / limit),
        has_prev: page > 1
    };
};

// =========================
// 🏢 GEDUNG
// =========================

// GET /gedung - Menampilkan semua gedung dengan pagination
app.get("/gedung", (req, res) => {
    let page = parseInt(req.query.page) || 1;
    let limit = parseInt(req.query.limit) || 10;
    let offset = (page - 1) * limit;

    const countQuery = "SELECT COUNT(*) AS total FROM gedung";
    const dataQuery = `
        SELECT gedung_id, nama_gedung, kapasitas, fasilitas, 
               harga_per_hari, status, foto_gedung, deskripsi 
        FROM gedung 
        ORDER BY gedung_id DESC 
        LIMIT ? OFFSET ?
    `;

    db.get(countQuery, [], (err, countResult) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        db.all(dataQuery, [limit, offset], (err, rows) => {
            if (err) {
                return res.status(500).json({ 
                    success: false,
                    error: err.message 
                });
            }

            const pagination = getPaginationData(page, limit, countResult.total);

            res.json({
                success: true,
                message: "Data gedung berhasil diambil",
                pagination: pagination,
                data: rows
            });
        });
    });
});

// GET /gedung/:id - Menampilkan gedung berdasarkan ID
app.get("/gedung/:id", (req, res) => {
    const id = req.params.id;
    const query = "SELECT * FROM gedung WHERE gedung_id = ?";

    db.get(query, [id], (err, row) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (!row) {
            return res.status(404).json({ 
                success: false,
                error: "Gedung tidak ditemukan",
                message: `Gedung dengan ID ${id} tidak ada` 
            });
        }

        res.json({
            success: true,
            message: "Data gedung berhasil diambil",
            data: row
        });
    });
});

// POST /gedung - Menambahkan gedung baru 
app.post("/gedung", (req, res) => {
    const { 
        nama_gedung, 
        kapasitas, 
        fasilitas, 
        harga_per_hari, 
        deskripsi,
        foto_gedung = "",
        status = "tersedia"
    } = req.body;

    // Validasi input (minimal 5 inputan)
    if (!nama_gedung || !kapasitas || !fasilitas || !harga_per_hari || !deskripsi) {
        return res.status(400).json({
            success: false,
            error: "Data tidak lengkap",
            message: "Nama gedung, kapasitas, fasilitas, harga per hari, dan deskripsi wajib diisi"
        });
    }

    // Validasi tipe data
    if (isNaN(kapasitas) || kapasitas <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Kapasitas harus berupa angka positif"
        });
    }

    if (isNaN(harga_per_hari) || harga_per_hari <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Harga per hari harus berupa angka positif"
        });
    }

    const query = `
        INSERT INTO gedung 
        (nama_gedung, kapasitas, fasilitas, harga_per_hari, status, foto_gedung, deskripsi)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    `;

    db.run(query, [nama_gedung, parseInt(kapasitas), fasilitas, parseFloat(harga_per_hari), status, foto_gedung, deskripsi], function (err) {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        res.status(201).json({
            success: true,
            message: "Gedung berhasil ditambahkan",
            data: {
                gedung_id: this.lastID,
                nama_gedung,
                kapasitas: parseInt(kapasitas),
                fasilitas,
                harga_per_hari: parseFloat(harga_per_hari),
                status,
                foto_gedung,
                deskripsi
            }
        });
    });
});

// PUT /gedung/:id - Mengupdate gedung 
app.put("/gedung/:id", (req, res) => {
    const id = req.params.id;
    const { 
        nama_gedung, 
        kapasitas, 
        fasilitas, 
        harga_per_hari, 
        deskripsi,
        foto_gedung = "",
        status = "tersedia"
    } = req.body;

    // Validasi input 
    if (!nama_gedung || !kapasitas || !fasilitas || !harga_per_hari || !deskripsi) {
        return res.status(400).json({
            success: false,
            error: "Data tidak lengkap",
            message: "Nama gedung, kapasitas, fasilitas, harga per hari, dan deskripsi wajib diisi"
        });
    }

    // Validasi tipe data
    if (isNaN(kapasitas) || kapasitas <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Kapasitas harus berupa angka positif"
        });
    }

    if (isNaN(harga_per_hari) || harga_per_hari <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Harga per hari harus berupa angka positif"
        });
    }

    const query = `
        UPDATE gedung 
        SET nama_gedung = ?, kapasitas = ?, fasilitas = ?, 
            harga_per_hari = ?, status = ?, foto_gedung = ?, deskripsi = ?
        WHERE gedung_id = ?
    `;

    db.run(query, [nama_gedung, parseInt(kapasitas), fasilitas, parseFloat(harga_per_hari), status, foto_gedung, deskripsi, id], function(err) {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (this.changes === 0) {
            return res.status(404).json({ 
                success: false,
                error: "Gedung tidak ditemukan",
                message: `Gedung dengan ID ${id} tidak ada` 
            });
        }

        res.json({
            success: true,
            message: "Gedung berhasil diperbarui",
            data: {
                gedung_id: parseInt(id),
                nama_gedung,
                kapasitas: parseInt(kapasitas),
                fasilitas,
                harga_per_hari: parseFloat(harga_per_hari),
                status,
                foto_gedung,
                deskripsi
            }
        });
    });
});

// DELETE /gedung/:id - Menghapus gedung
app.delete("/gedung/:id", (req, res) => {
    const id = req.params.id;

    // Cek apakah gedung ada
    const checkQuery = "SELECT * FROM gedung WHERE gedung_id = ?";
    db.get(checkQuery, [id], (err, row) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (!row) {
            return res.status(404).json({ 
                success: false,
                error: "Gedung tidak ditemukan",
                message: `Gedung dengan ID ${id} tidak ada` 
            });
        }

        // Hapus gedung
        const deleteQuery = "DELETE FROM gedung WHERE gedung_id = ?";
        db.run(deleteQuery, [id], function(err) {
            if (err) {
                return res.status(500).json({ 
                    success: false,
                    error: err.message 
                });
            }

            res.json({
                success: true,
                message: "Gedung berhasil dihapus",
                data: {
                    deleted_id: parseInt(id),
                    deleted_name: row.nama_gedung
                }
            });
        });
    });
});

// =========================
// 📅 RESERVASI 
// =========================

// GET /reservasi - Menampilkan semua reservasi dengan pagination
app.get("/reservasi", (req, res) => {
    let page = parseInt(req.query.page) || 1;
    let limit = parseInt(req.query.limit) || 10;
    let offset = (page - 1) * limit;

    const countQuery = "SELECT COUNT(*) AS total FROM reservasi";
    const dataQuery = `
        SELECT r.*, g.nama_gedung, u.nama as nama_pemesan 
        FROM reservasi r 
        LEFT JOIN gedung g ON r.gedung_id = g.gedung_id 
        LEFT JOIN pengguna u ON r.pengguna_id = u.pengguna_id 
        ORDER BY r.reservasi_id DESC 
        LIMIT ? OFFSET ?
    `;

    db.get(countQuery, [], (err, countResult) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        db.all(dataQuery, [limit, offset], (err, rows) => {
            if (err) {
                return res.status(500).json({ 
                    success: false,
                    error: err.message 
                });
            }

            const pagination = getPaginationData(page, limit, countResult.total);

            res.json({
                success: true,
                message: "Data reservasi berhasil diambil",
                pagination: pagination,
                data: rows
            });
        });
    });
});

// GET /reservasi/:id - Menampilkan reservasi berdasarkan ID
app.get("/reservasi/:id", (req, res) => {
    const id = req.params.id;
    const query = `
        SELECT r.*, g.nama_gedung, u.nama as nama_pemesan 
        FROM reservasi r 
        LEFT JOIN gedung g ON r.gedung_id = g.gedung_id 
        LEFT JOIN pengguna u ON r.pengguna_id = u.pengguna_id 
        WHERE r.reservasi_id = ?
    `;

    db.get(query, [id], (err, row) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (!row) {
            return res.status(404).json({ 
                success: false,
                error: "Reservasi tidak ditemukan",
                message: `Reservasi dengan ID ${id} tidak ada` 
            });
        }

        res.json({
            success: true,
            message: "Data reservasi berhasil diambil",
            data: row
        });
    });
});

// POST /reservasi - Menambahkan reservasi baru
app.post("/reservasi", (req, res) => {
    const { 
        gedung_id, 
        pengguna_id, 
        tanggal_mulai, 
        tanggal_selesai, 
        total_hari,
        total_harga,
        keterangan = "",
        status_reservasi = "pending"
    } = req.body;

    // Validasi input
    if (!gedung_id || !pengguna_id || !tanggal_mulai || !tanggal_selesai || !total_hari || !total_harga) {
        return res.status(400).json({
            success: false,
            error: "Data tidak lengkap",
            message: "Gedung ID, pengguna ID, tanggal mulai, tanggal selesai, total hari, dan total harga wajib diisi"
        });
    }

    // Validasi tipe data
    if (isNaN(gedung_id) || gedung_id <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Gedung ID harus berupa angka positif"
        });
    }

    if (isNaN(pengguna_id) || pengguna_id <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Pengguna ID harus berupa angka positif"
        });
    }

    if (isNaN(total_hari) || total_hari <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Total hari harus berupa angka positif"
        });
    }

    if (isNaN(total_harga) || total_harga <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Total harga harus berupa angka positif"
        });
    }

    const query = `
        INSERT INTO reservasi 
        (gedung_id, pengguna_id, tanggal_mulai, tanggal_selesai, total_hari, total_harga, keterangan, status_reservasi)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `;

    db.run(query, [parseInt(gedung_id), parseInt(pengguna_id), tanggal_mulai, tanggal_selesai, parseInt(total_hari), parseFloat(total_harga), keterangan, status_reservasi], function (err) {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        res.status(201).json({
            success: true,
            message: "Reservasi berhasil ditambahkan",
            data: {
                reservasi_id: this.lastID,
                gedung_id: parseInt(gedung_id),
                pengguna_id: parseInt(pengguna_id),
                tanggal_mulai,
                tanggal_selesai,
                total_hari: parseInt(total_hari),
                total_harga: parseFloat(total_harga),
                keterangan,
                status_reservasi: status_reservasi
            }
        });
    });
});

// PUT /reservasi/:id - Mengupdate reservasi
app.put("/reservasi/:id", (req, res) => {
    const id = req.params.id;
    const { 
        gedung_id, 
        pengguna_id, 
        tanggal_mulai, 
        tanggal_selesai, 
        total_hari,
        total_harga,
        keterangan = "",
        status_reservasi = "pending"
    } = req.body;

    // Validasi input
    if (!gedung_id || !pengguna_id || !tanggal_mulai || !tanggal_selesai || !total_hari || !total_harga) {
        return res.status(400).json({
            success: false,
            error: "Data tidak lengkap",
            message: "Gedung ID, pengguna ID, tanggal mulai, tanggal selesai, total hari, dan total harga wajib diisi"
        });
    }

    // Validasi tipe data
    if (isNaN(gedung_id) || gedung_id <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Gedung ID harus berupa angka positif"
        });
    }

    if (isNaN(pengguna_id) || pengguna_id <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Pengguna ID harus berupa angka positif"
        });
    }

    if (isNaN(total_hari) || total_hari <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Total hari harus berupa angka positif"
        });
    }

    if (isNaN(total_harga) || total_harga <= 0) {
        return res.status(400).json({
            success: false,
            error: "Data tidak valid",
            message: "Total harga harus berupa angka positif"
        });
    }

    const query = `
        UPDATE reservasi 
        SET gedung_id = ?, pengguna_id = ?, tanggal_mulai = ?, tanggal_selesai = ?, 
            total_hari = ?, total_harga = ?, keterangan = ?, status_reservasi = ?
        WHERE reservasi_id = ?
    `;

    db.run(query, [parseInt(gedung_id), parseInt(pengguna_id), tanggal_mulai, tanggal_selesai, parseInt(total_hari), parseFloat(total_harga), keterangan, status_reservasi, id], function(err) {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (this.changes === 0) {
            return res.status(404).json({ 
                success: false,
                error: "Reservasi tidak ditemukan",
                message: `Reservasi dengan ID ${id} tidak ada` 
            });
        }

        res.json({
            success: true,
            message: "Reservasi berhasil diperbarui",
            data: {
                reservasi_id: parseInt(id),
                gedung_id: parseInt(gedung_id),
                pengguna_id: parseInt(pengguna_id),
                tanggal_mulai,
                tanggal_selesai,
                total_hari: parseInt(total_hari),
                total_harga: parseFloat(total_harga),
                keterangan,
                status_reservasi: status_reservasi
            }
        });
    });
});

// DELETE /reservasi/:id - Menghapus reservasi
app.delete("/reservasi/:id", (req, res) => {
    const id = req.params.id;

    // Cek apakah reservasi ada
    const checkQuery = "SELECT * FROM reservasi WHERE reservasi_id = ?";
    db.get(checkQuery, [id], (err, row) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        if (!row) {
            return res.status(404).json({ 
                success: false,
                error: "Reservasi tidak ditemukan",
                message: `Reservasi dengan ID ${id} tidak ada` 
            });
        }

        // Hapus reservasi
        const deleteQuery = "DELETE FROM reservasi WHERE reservasi_id = ?";
        db.run(deleteQuery, [id], function(err) {
            if (err) {
                return res.status(500).json({ 
                    success: false,
                    error: err.message 
                });
            }

            res.json({
                success: true,
                message: "Reservasi berhasil dihapus",
                data: {
                    deleted_id: parseInt(id),
                    deleted_info: `Reservasi untuk gedung ${row.gedung_id}`
                }
            });
        });
    });
});

// =========================
// 📅 BACKWARD COMPATIBILITY - PEMESANAN ENDPOINTS
// =========================

// GET /pemesanan - Redirect to /reservasi for backward compatibility
app.get("/pemesanan", (req, res) => {
    res.redirect(301, `/reservasi?${new URLSearchParams(req.query).toString()}`);
});

// GET /pemesanan/:id - Redirect to /reservasi/:id for backward compatibility
app.get("/pemesanan/:id", (req, res) => {
    res.redirect(301, `/reservasi/${req.params.id}`);
});

// POST /pemesanan - Redirect to /reservasi for backward compatibility
app.post("/pemesanan", (req, res) => {
    res.redirect(307, "/reservasi"); // 307 preserves POST method and body
});

// PUT /pemesanan/:id - Redirect to /reservasi/:id for backward compatibility
app.put("/pemesanan/:id", (req, res) => {
    res.redirect(307, `/reservasi/${req.params.id}`); // 307 preserves PUT method and body
});

// DELETE /pemesanan/:id - Redirect to /reservasi/:id for backward compatibility
app.delete("/pemesanan/:id", (req, res) => {
    res.redirect(307, `/reservasi/${req.params.id}`); // 307 preserves DELETE method
});

// =========================
// 👥 PENGGUNA ENDPOINTS
// =========================

// GET /pengguna - Menampilkan semua pengguna dengan pagination
app.get("/pengguna", (req, res) => {
    let page = parseInt(req.query.page) || 1;
    let limit = parseInt(req.query.limit) || 10;
    let offset = (page - 1) * limit;

    const countQuery = "SELECT COUNT(*) AS total FROM pengguna";
    const dataQuery = `
        SELECT pengguna_id, nama, email, telepon, role 
        FROM pengguna 
        ORDER BY pengguna_id DESC 
        LIMIT ? OFFSET ?
    `;

    db.get(countQuery, [], (err, countResult) => {
        if (err) {
            return res.status(500).json({ 
                success: false,
                error: err.message 
            });
        }

        db.all(dataQuery, [limit, offset], (err, rows) => {
            if (err) {
                return res.status(500).json({ 
                    success: false,
                    error: err.message 
                });
            }

            const pagination = getPaginationData(page, limit, countResult.total);

            res.json({
                success: true,
                message: "Data pengguna berhasil diambil",
                pagination: pagination,
                data: rows
            });
        });
    });
});

// =========================
// 📊 STATISTIK ENDPOINTS
// =========================

// GET /stats - Menampilkan statistik sistem
app.get("/stats", (req, res) => {
    const queries = {
        total_gedung: "SELECT COUNT(*) as count FROM gedung",
        total_reservasi: "SELECT COUNT(*) as count FROM reservasi",
        total_pengguna: "SELECT COUNT(*) as count FROM pengguna",
        reservasi_pending: "SELECT COUNT(*) as count FROM reservasi WHERE status_reservasi = 'pending'",
        reservasi_approved: "SELECT COUNT(*) as count FROM reservasi WHERE status_reservasi = 'approved'",
        total_revenue: "SELECT SUM(total_harga) as total FROM reservasi WHERE status_reservasi = 'approved'"
    };

    const stats = {};
    let completed = 0;
    const totalQueries = Object.keys(queries).length;

    Object.entries(queries).forEach(([key, query]) => {
        db.get(query, [], (err, row) => {
            if (err) {
                stats[key] = 0;
            } else {
                stats[key] = row.count || row.total || 0;
            }
            
            completed++;
            if (completed === totalQueries) {
                res.json({
                    success: true,
                    message: "Statistik berhasil diambil",
                    data: stats
                });
            }
        });
    });
});

// =========================
// 🏠 ROOT ENDPOINT
// =========================

app.get("/", (req, res) => {
    res.json({
        success: true,
        message: "API Reservasi Gedung - Kelompok 5",
        version: "1.0.0",
        endpoints: {
            gedung: {
                "GET /gedung": "Menampilkan semua gedung dengan pagination",
                "GET /gedung/:id": "Menampilkan gedung berdasarkan ID",
                "POST /gedung": "Menambahkan gedung baru",
                "PUT /gedung/:id": "Mengupdate gedung",
                "DELETE /gedung/:id": "Menghapus gedung"
            },
            reservasi: {
                "GET /reservasi": "Menampilkan semua reservasi dengan pagination",
                "GET /reservasi/:id": "Menampilkan reservasi berdasarkan ID",
                "POST /reservasi": "Menambahkan reservasi baru",
                "PUT /reservasi/:id": "Mengupdate reservasi",
                "DELETE /reservasi/:id": "Menghapus reservasi"
            },
            pengguna: {
                "GET /pengguna": "Menampilkan semua pengguna dengan pagination"
            },
            stats: {
                "GET /stats": "Menampilkan statistik sistem"
            }
        },
        author: "Astiwi (647) & Fathya (635)"
    });
});

// Error handler
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({
        success: false,
        error: "Internal Server Error",
        message: err.message
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        success: false,
        error: "Endpoint tidak ditemukan",
        message: `Endpoint ${req.method} ${req.path} tidak tersedia`
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`🚀 Server API berjalan di http://localhost:${PORT}`);
    console.log(`📚 Dokumentasi API: http://localhost:${PORT}`);
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('\n🛑 Menutup server...');
    db.close((err) => {
        if (err) {
            console.error('❌ Error menutup database:', err.message);
        } else {
            console.log('✅ Database ditutup');
        }
        process.exit(0);
    });
});