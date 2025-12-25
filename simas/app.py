from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import check_password_hash
from functools import wraps
import time
import os
from werkzeug.utils import secure_filename
import json

app = Flask(__name__)
app.secret_key = "ganti_dengan_secret_key_yang_panjang"

# --- KONFIGURASI PATHS DAN EKSTENSI ---
DB = 'database.db'

UPLOAD_FOLDER_KEGIATAN = 'static/uploads/kegiatan'
app.config['UPLOAD_FOLDER_KEGIATAN'] = UPLOAD_FOLDER_KEGIATAN

UPLOAD_PRESTASI_MULTI = "static/uploads/prestasi_multi"
app.config["UPLOAD_PRESTASI_MULTI"] = UPLOAD_PRESTASI_MULTI

UPLOAD_KEGIATAN_MULTI = "static/uploads/kegiatan_multi"
app.config["UPLOAD_KEGIATAN_MULTI"] = UPLOAD_KEGIATAN_MULTI

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'} 

os.makedirs(UPLOAD_KEGIATAN_MULTI, exist_ok=True)
os.makedirs(UPLOAD_PRESTASI_MULTI, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ======================================================
# 🔹 FUNGSI KONEKSI DATABASE
# ======================================================
def get_db_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = 1") 
    return conn


# ======================================================
# 🔹 HALAMAN PUBLIC (Dibiarkan sama)
# ======================================================
@app.route('/')
def index():
    conn = get_db_connection()
    kegiatan = conn.execute('SELECT * FROM kegiatan ORDER BY id DESC LIMIT 5').fetchall()
    prestasi = conn.execute('SELECT * FROM prestasi ORDER BY id DESC LIMIT 5').fetchall()
    conn.close()
    return render_template('public/index.html', kegiatan=kegiatan, prestasi=prestasi)

@app.route('/profil')
def profil():
    conn = get_db_connection()
    profil = conn.execute('SELECT * FROM profil ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()
    return render_template('public/profil.html', profil=profil)

@app.route('/kegiatan')
def kegiatan_list():
    conn = get_db_connection()
    kegiatan = conn.execute('SELECT * FROM kegiatan ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('public/kegiatan_list.html', kegiatan=kegiatan)

@app.route('/prestasi')
def prestasi_list():
    conn = get_db_connection()
    prestasi = conn.execute("SELECT * FROM prestasi ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("public/prestasi_list.html", prestasi=prestasi)

@app.route('/kontak')
def kontak():
    conn = get_db_connection()
    kontak = conn.execute('SELECT * FROM kontak ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()
    return render_template('public/kontak.html', kontak=kontak)

@app.route('/prestasi/<int:id>')
def prestasi_detail(id):
    conn = get_db_connection()
    prestasi = conn.execute(
        "SELECT * FROM prestasi WHERE id=?",
        (id,)
    ).fetchone()

    fotos = conn.execute(
        "SELECT filename FROM prestasi_foto WHERE prestasi_id=?",
        (id,)
    ).fetchall()

    conn.close()

    return render_template(
        'public/prestasi_detail.html',
        prestasi=prestasi,
        fotos=fotos
    )

@app.route('/kegiatan/<int:id>')
def kegiatan_detail(id):
    conn = get_db_connection()
    kegiatan = conn.execute(
        "SELECT * FROM kegiatan WHERE id=?",
        (id,)
    ).fetchone()
    conn.close()

    if not kegiatan:
        return redirect(url_for('kegiatan_list'))

    return render_template(
        'public/kegiatan_detail.html',
        kegiatan=kegiatan
    )


# ======================================================
# 🔹 LOGIN ADMIN (Dibiarkan sama)
# ======================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM admin WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password): 
            session['admin'] = user['username']
            flash('Login berhasil!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Login gagal: username atau password salah', 'danger')

    return render_template('admin/login.html')


@app.route('/logout')
def logout():
    session.pop('admin', None)
    flash('Anda telah logout.', 'info')
    return redirect(url_for('index'))


# ======================================================
# 🔹 DEKORATOR ADMIN (Dibiarkan sama)
# ======================================================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin' not in session:
            flash('Harap login terlebih dahulu!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ======================================================
# 🔹 DASHBOARD ADMIN (Dibiarkan sama)
# ======================================================
@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    total_kegiatan = conn.execute('SELECT COUNT(*) FROM kegiatan').fetchone()[0]
    total_prestasi = conn.execute('SELECT COUNT(*) FROM prestasi').fetchone()[0]
    pengajuan_menunggu = conn.execute("SELECT COUNT(*) FROM pengajuan_prestasi WHERE status='menunggu'").fetchone()[0]
    conn.close()
    return render_template('admin/admin_dashboard.html',
                           total_kegiatan=total_kegiatan,
                           total_prestasi=total_prestasi,
                           pengajuan_menunggu=pengajuan_menunggu)

@app.context_processor
def utility_processor():

    # ===== KEGIATAN =====
    def get_foto(kegiatan_id):
        conn = get_db_connection()
        fotos = conn.execute(
            "SELECT filename FROM kegiatan_foto WHERE kegiatan_id=?",
            (kegiatan_id,)
        ).fetchall()
        conn.close()
        return [f['filename'] for f in fotos]

    def get_path_kegiatan(filename):
        return url_for('static', filename='uploads/kegiatan_multi/' + filename)

    # ===== PRESTASI =====
    def get_foto_prestasi(prestasi_id):
        conn = get_db_connection()
        fotos = conn.execute(
            "SELECT filename FROM prestasi_foto WHERE prestasi_id=?",
            (prestasi_id,)
        ).fetchall()
        conn.close()
        return [f['filename'] for f in fotos]

    def get_path_prestasi(filename):
        return url_for('static', filename='uploads/prestasi_multi/' + filename)

    # ===== PENGAJUAN PRESTASI =====
    def get_foto_pengajuan(pengajuan_id):
        conn = get_db_connection()
        fotos = conn.execute(
            "SELECT filename FROM pengajuan_prestasi_foto WHERE pengajuan_id=?",
            (pengajuan_id,)
        ).fetchall()
        conn.close()
        return [f['filename'] for f in fotos]

    def get_path_pengajuan(filename):
        return url_for('static', filename='uploads/prestasi_multi/' + filename)

    # ===== DAFTARKAN KE JINJA =====
    return dict(
        get_foto=get_foto,
        get_path_kegiatan=get_path_kegiatan,

        get_foto_prestasi=get_foto_prestasi,
        get_path_prestasi=get_path_prestasi,

        get_foto_pengajuan=get_foto_pengajuan,
        get_path_pengajuan=get_path_pengajuan
    )



# ======================================================
# 🔹 CRUD KEGIATAN (Multi-Foto Maks 10 - Menggunakan 'filename')
# ======================================================

@app.route('/admin/kegiatan')
@admin_required
def admin_kegiatan_list():
    conn = get_db_connection()
    kegiatan = conn.execute("SELECT * FROM kegiatan ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin/admin_kegiatan_list.html", kegiatan=kegiatan)


@app.route('/admin/kegiatan/tambah', methods=['GET', 'POST'])
@admin_required
def add_kegiatan():
    MAX_PHOTOS = 10 
    if request.method == 'POST':
        judul = request.form['judul']
        deskripsi = request.form['deskripsi']
        tanggal = request.form['tanggal']

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO kegiatan (judul, deskripsi, tanggal) VALUES (?, ?, ?)",
            (judul, deskripsi, tanggal)
        )
        kegiatan_id = cur.lastrowid
        
        files = request.files.getlist('photos[]')
        
        for i, file in enumerate(files):
            if i >= MAX_PHOTOS:
                flash(f"Maksimal hanya {MAX_PHOTOS} foto/dokumen diizinkan.", "warning")
                break

            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"kegiatan_{int(time.time())}_{i}_{filename}" 
                
                save_path = os.path.join(app.config['UPLOAD_KEGIATAN_MULTI'], unique_filename)
                
                try:
                    file.save(save_path)
                    
                    # MENGGUNAKAN 'filename'
                    cur.execute(
                        "INSERT INTO kegiatan_foto (kegiatan_id, filename) VALUES (?, ?)", 
                        (kegiatan_id, unique_filename)
                    )
                except Exception as e:
                    print(f"Error menyimpan file kegiatan: {e}")
                    flash("Gagal menyimpan satu atau lebih foto kegiatan.", "warning")

        conn.commit()
        conn.close()

        flash("Kegiatan berhasil ditambahkan!", "success")
        return redirect(url_for("admin_kegiatan_list"))

    return render_template("admin/add_kegiatan.html")


@app.route('/admin/kegiatan/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_kegiatan(id):
    conn = get_db_connection()
    kegiatan = conn.execute("SELECT * FROM kegiatan WHERE id=?", (id,)).fetchone()
    fotos = conn.execute("SELECT * FROM kegiatan_foto WHERE kegiatan_id=?", (id,)).fetchall()

    if request.method == 'POST':
        judul = request.form['judul']
        deskripsi = request.form['deskripsi']
        tanggal = request.form['tanggal']
        
        MAX_PHOTOS = 10 
        
        conn.execute(
            "UPDATE kegiatan SET judul=?, deskripsi=?, tanggal=? WHERE id=?",
            (judul, deskripsi, tanggal, id)
        )

        files = request.files.getlist('photos[]')
        current_foto_count = len(fotos) 
        
        for i, f in enumerate(files):
            if current_foto_count + i >= MAX_PHOTOS:
                flash(f"Anda mencapai batas maksimum {MAX_PHOTOS} foto/dokumen untuk kegiatan ini.", "warning")
                break
                
            if f and f.filename != '' and allowed_file(f.filename):
                fname = secure_filename(f.filename)
                unique = f"kegiatan_{int(time.time())}_{i}_{fname}"
                f.save(os.path.join(app.config['UPLOAD_KEGIATAN_MULTI'], unique))

                # MENGGUNAKAN 'filename'
                conn.execute(
                    "INSERT INTO kegiatan_foto (kegiatan_id, filename) VALUES (?, ?)",
                    (id, unique)
                )

        conn.commit()
        conn.close()

        flash("Kegiatan berhasil diperbarui!", "info")
        return redirect(url_for('admin_kegiatan_list'))

    conn.close()
    return render_template("admin/edit_kegiatan.html", kegiatan=kegiatan, fotos=fotos)


@app.route('/admin/kegiatan/hapus/<int:id>')
@admin_required
def hapus_kegiatan(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM kegiatan WHERE id=?", (id,))
    conn.commit()
    conn.close()

    flash("Kegiatan berhasil dihapus!", "danger")
    return redirect(url_for('admin_kegiatan_list'))


# ======================================================
# 🔹 CRUD PRESTASI ALUMNI (Multi-Foto Maks 15 - Menggunakan 'filename')
# ======================================================
@app.route('/admin/prestasi')
@admin_required
def admin_prestasi_list():
    conn = get_db_connection()
    prestasi = conn.execute("SELECT * FROM prestasi ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin/admin_prestasi_list.html", prestasi=prestasi)


@app.route('/admin/prestasi/tambah', methods=['GET', 'POST'])
@admin_required
def add_prestasi():
    MAX_PHOTOS = 15 
    if request.method == 'POST':
        nama = request.form['nama']
        bidang = request.form['bidang']
        deskripsi = request.form['deskripsi']
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            "INSERT INTO prestasi (nama, bidang, deskripsi) VALUES (?, ?, ?)",
            (nama, bidang, deskripsi)
        )
        prestasi_id = cur.lastrowid 
        
        files = request.files.getlist('photos[]') 
        
        for i, file in enumerate(files):
            if i >= MAX_PHOTOS:
                flash(f"Maksimal hanya {MAX_PHOTOS} foto/dokumen diizinkan.", "warning")
                break
                
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"prestasi_{int(time.time())}_{i}_{filename}" 
                
                file.save(os.path.join(app.config['UPLOAD_PRESTASI_MULTI'], unique_filename))
                
                # MENGGUNAKAN 'filename'
                cur.execute(
                    "INSERT INTO prestasi_foto (prestasi_id, filename) VALUES (?, ?)",
                    (prestasi_id, unique_filename)
                )
        
        conn.commit()
        conn.close()
        flash('Prestasi berhasil ditambahkan dengan foto.', 'success')
        return redirect(url_for('admin_prestasi_list'))
    
    return render_template('admin/add_prestasi.html')


@app.route('/admin/prestasi/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_prestasi(id):
    conn = get_db_connection()

    prestasi = conn.execute("SELECT * FROM prestasi WHERE id=?", (id,)).fetchone()
    fotos = conn.execute("SELECT * FROM prestasi_foto WHERE prestasi_id=?", (id,)).fetchall() 

    if request.method == "POST":
        nama = request.form['nama']
        bidang = request.form['bidang']
        deskripsi = request.form['deskripsi']
        
        MAX_PHOTOS = 15
        
        conn.execute(
            "UPDATE prestasi SET nama=?, bidang=?, deskripsi=? WHERE id=?",
            (nama, bidang, deskripsi, id)
        )

        files = request.files.getlist("photos[]")
        current_foto_count = len(fotos)

        for i, f in enumerate(files):
            if current_foto_count + i >= MAX_PHOTOS:
                flash(f"Anda mencapai batas maksimum {MAX_PHOTOS} foto/dokumen untuk prestasi ini.", "warning")
                break
                
            if f and f.filename != '' and allowed_file(f.filename):
                fname = secure_filename(f.filename)
                unique = f"prestasi_{int(time.time())}_{i}_{fname}"
                f.save(os.path.join(app.config['UPLOAD_PRESTASI_MULTI'], unique))

                # MENGGUNAKAN 'filename'
                conn.execute(
                    "INSERT INTO prestasi_foto (prestasi_id, filename) VALUES (?, ?)",
                    (id, unique)
                )

        conn.commit()
        conn.close()
        flash("Prestasi berhasil diperbarui!", "success")
        return redirect(url_for("admin_prestasi_list"))

    conn.close()
    return render_template("admin/edit_prestasi.html",
                           prestasi=prestasi, fotos=fotos)


@app.route('/admin/prestasi/hapus/<int:id>')
@admin_required
def hapus_prestasi(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM prestasi WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('Prestasi berhasil dihapus!', 'danger')
    return redirect(url_for('admin_prestasi_list'))


# ======================================================
# 🔹 PENGAJUAN PRESTASI (PUBLIC) - LOGIKA MULTI-FOTO BARU
# ======================================================

@app.route('/prestasi/kirim', methods=['GET', 'POST'])
def kirim_prestasi():
    if request.method == 'POST':
        nama = request.form['nama'] 
        bidang = request.form['bidang']
        deskripsi = request.form['deskripsi']
        
        conn = get_db_connection()
        cur = conn.cursor()
        MAX_PHOTOS = 15
        
        try:
            # 1. Simpan data pengajuan utama (Tanpa kolom 'foto' lama)
            cur.execute(
                "INSERT INTO pengajuan_prestasi (nama, bidang, deskripsi, status) VALUES (?, ?, ?, 'menunggu')",
                (nama, bidang, deskripsi)
            )
            pengajuan_id = cur.lastrowid 
            
            # 2. Proses dan simpan SEMUA foto ke tabel relasi pengajuan
            files = request.files.getlist('photos[]') 
            
            for i, file in enumerate(files):
                if i >= MAX_PHOTOS:
                    flash(f"Maksimal hanya {MAX_PHOTOS} foto/dokumen yang diizinkan.", "warning")
                    break
                    
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    unique_filename = f"pengajuan_{int(time.time())}_{i}_{filename}" 
                    save_path = os.path.join(app.config['UPLOAD_PRESTASI_MULTI'], unique_filename)
                    
                    try:
                        file.save(save_path)
                        
                        # MENGGUNAKAN 'filename'
                        cur.execute(
                            "INSERT INTO pengajuan_prestasi_foto (pengajuan_id, filename) VALUES (?, ?)",
                            (pengajuan_id, unique_filename)
                        )
                    except Exception as e:
                        print(f"Error menyimpan file pengajuan: {e}") 
                        flash("Gagal menyimpan satu atau lebih file bukti.", "warning")
                
            conn.commit()
            flash("Pengajuan prestasi Anda telah dikirim dan menunggu verifikasi admin.", "success")
            return redirect(url_for('prestasi_list'))
        
        except sqlite3.OperationalError as e:
            flash(f"Error Database: {e}. Pastikan skema tabel sudah benar.", "danger")
            return redirect(url_for('kirim_prestasi'))
        
        except Exception as e:
            flash(f"Terjadi kesalahan: {e}", "danger")
            return redirect(url_for('kirim_prestasi'))
            
        finally:
            conn.close()
            
    return render_template('public/kirim_prestasi.html')

# ======================================================
# 🔹 ADMIN MENGELOLA PENGAJUAN (Multi-Foto - Menggunakan 'filename')
# ======================================================

@app.route('/admin/pengajuan')
@admin_required
def admin_pengajuan_list():
    conn = get_db_connection()
    pengajuan = conn.execute(
        "SELECT * FROM pengajuan_prestasi WHERE status='menunggu' ORDER BY id DESC" 
    ).fetchall()
    conn.close()
    return render_template('admin/admin_pengajuan_list.html', pengajuan=pengajuan)


@app.route('/admin/pengajuan/approve/<int:id>')
@admin_required
def approve_pengajuan(id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Ambil Data Pengajuan Utama (Hanya data teks)
    pengajuan_data = cur.execute(
        "SELECT nama, bidang, deskripsi FROM pengajuan_prestasi WHERE id=?", 
        (id,)
    ).fetchone()
    
    if pengajuan_data:
        # 2. Masukkan data ke tabel 'prestasi' publik
        cur.execute(
            "INSERT INTO prestasi (nama, bidang, deskripsi) VALUES (?, ?, ?)",
            (pengajuan_data['nama'], pengajuan_data['bidang'], pengajuan_data['deskripsi'])
        )
        prestasi_id = cur.lastrowid 

        # 3. Ambil SEMUA foto dari tabel relasi pengajuan
        # MENGGUNAKAN 'filename'
        foto_pengajuan = cur.execute(
            "SELECT filename FROM pengajuan_prestasi_foto WHERE pengajuan_id=?", 
            (id,)
        ).fetchall()
        
        # 4. Masukkan semua foto ke tabel 'prestasi_foto' publik
        for foto in foto_pengajuan:
            # MENGGUNAKAN 'filename'
            cur.execute(
                "INSERT INTO prestasi_foto (prestasi_id, filename) VALUES (?, ?)", 
                (prestasi_id, foto['filename'])
            )

        # 5. Hapus pengajuan yang sudah disetujui 
        cur.execute("DELETE FROM pengajuan_prestasi WHERE id=?", (id,))
        
        conn.commit()
        conn.close()
        flash('Pengajuan prestasi diterima dan dipublikasikan.', 'success')
        return redirect(url_for('admin_pengajuan_list'))
    
    flash('Pengajuan tidak ditemukan.', 'danger')
    conn.close()
    return redirect(url_for('admin_pengajuan_list'))


@app.route('/admin/pengajuan/reject/<int:id>')
@admin_required
def reject_pengajuan(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM pengajuan_prestasi WHERE id=?", (id,))
    conn.commit()
    conn.close()

    flash('Pengajuan prestasi ditolak dan data dihapus.', 'danger')
    return redirect(url_for('admin_pengajuan_list'))


# ======================================================
# 🔹 RUN APP
# ======================================================
if __name__ == '__main__':
    app.run(debug=True)