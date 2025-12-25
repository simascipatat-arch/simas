import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

try:
    c.execute("ALTER TABLE prestasi ADD COLUMN foto_list TEXT")
    print("Kolom foto_list ditambahkan!")
except:
    print("Kolom foto_list sudah ada.")

conn.commit()
conn.close()
