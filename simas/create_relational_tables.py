import sqlite3

DB = 'database.db'

def create_relational_tables():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    print("--- Proses Sinkronisasi Skema Database Dimulai ---")
    
    # 1. DROP (HAPUS) TABEL LAMA DAHULU
    print("Menghapus tabel relasi lama (data foto akan hilang)...")
    cursor.execute("DROP TABLE IF EXISTS kegiatan_foto")
    cursor.execute("DROP TABLE IF EXISTS prestasi_foto")
    cursor.execute("DROP TABLE IF EXISTS pengajuan_prestasi_foto")
    
    # 2. CREATE (BUAT) ULANG TABEL DENGAN NAMA KOLOM 'filename' YANG KONSISTEN
    
    print("Membuat ulang tabel relasi kegiatan_foto...")
    cursor.execute("""
        CREATE TABLE kegiatan_foto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kegiatan_id INTEGER NOT NULL,
            filename TEXT NOT NULL, 
            FOREIGN KEY (kegiatan_id) REFERENCES kegiatan(id) ON DELETE CASCADE
        );
    """)

    print("Membuat ulang tabel relasi prestasi_foto...")
    cursor.execute("""
        CREATE TABLE prestasi_foto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prestasi_id INTEGER NOT NULL,
            filename TEXT NOT NULL, 
            FOREIGN KEY (prestasi_id) REFERENCES prestasi(id) ON DELETE CASCADE
        );
    """)

    print("Membuat ulang tabel relasi pengajuan_prestasi_foto...")
    cursor.execute("""
        CREATE TABLE pengajuan_prestasi_foto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pengajuan_id INTEGER NOT NULL,
            filename TEXT NOT NULL, 
            FOREIGN KEY (pengajuan_id) REFERENCES pengajuan_prestasi(id) ON DELETE CASCADE
        );
    """)
    
    conn.commit()
    conn.close()
    print("✅ SINKRONISASI SKEMA SELESAI. Semua tabel relasi kini menggunakan kolom 'filename'.")

if __name__ == '__main__':
    create_relational_tables()