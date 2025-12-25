import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect('database.db')
c = conn.cursor()

# ============================
# TABEL ADMIN
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
''')

# ============================
# TABEL KEGIATAN
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS kegiatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    judul TEXT NOT NULL,
    tanggal TEXT,
    deskripsi TEXT
)
''')

# ============================
# TABEL PRESTASI (FINAL)
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS prestasi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    bidang TEXT NOT NULL,
    deskripsi TEXT NOT NULL,
    foto TEXT
)
''')

# ============================
# TABEL PENGAJUAN PRESTASI (ALUMNI INPUT)
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS pengajuan_prestasi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    bidang TEXT NOT NULL,
    deskripsi TEXT NOT NULL,
    foto TEXT,
    status TEXT DEFAULT 'pending',
    created_at TEXT
)
''')

# ============================
# TABEL PROFIL SEKOLAH
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS profil (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visi TEXT,
    misi TEXT,
    sejarah TEXT
)
''')

# ============================
# TABEL KONTAK SEKOLAH
# ============================
c.execute('''
CREATE TABLE IF NOT EXISTS kontak (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    alamat TEXT,
    telepon TEXT,
    email TEXT,
    maps_embed TEXT
)
''')

# Tambahkan admin default
hashed = generate_password_hash('admin123')
try:
    c.execute("INSERT INTO admin (username, password) VALUES (?, ?)", ("admin", hashed))
except sqlite3.IntegrityError:
    pass

conn.commit()
conn.close()

print("✅ Database berhasil dibuat! (username: admin, password: admin123)")
