import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

# buat tabel kegiatan_foto
c.execute("""
CREATE TABLE IF NOT EXISTS kegiatan_foto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kegiatan_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    FOREIGN KEY (kegiatan_id) REFERENCES kegiatan(id) ON DELETE CASCADE
)
""")

# buat tabel prestasi_foto
c.execute("""
CREATE TABLE IF NOT EXISTS prestasi_foto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prestasi_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    FOREIGN KEY (prestasi_id) REFERENCES prestasi(id) ON DELETE CASCADE
)
""")

conn.commit()
conn.close()
print("Migrasi tabel foto selesai.")
