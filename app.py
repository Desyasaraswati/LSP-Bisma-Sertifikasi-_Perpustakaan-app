from flask import Flask, render_template, request, redirect, url_for, session, flash
from database.db_config import get_db_connection
from models.buku import Buku
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "kunci_rahasia_super_aman_smpn3selat"

# ==========================================
# KONFIGURASI ATURAN PEMINJAMAN
# ==========================================
DURASI_PINJAM_HARI = 7   # Batas awal: 7 hari
DURASI_PERPANJANG  = 7   # Tambahan waktu perpanjangan: +7 hari
MAKS_PERPANJANG    = 1   # Maksimal 1x perpanjangan per transaksi

def format_waktu(dt_obj):
    if not dt_obj: return "-"
    hari_indo = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    return f"{hari_indo[dt_obj.weekday()]}, {dt_obj.strftime('%d-%m-%Y %H:%M')}"

def hitung_durasi(waktu_pinjam, waktu_selesai=None):
    """Hitung durasi peminjaman dalam hari."""
    if not waktu_pinjam:
        return 0
    selesai = waktu_selesai if waktu_selesai else datetime.now()
    return max(0, (selesai - waktu_pinjam).days)

def cek_terlambat(batas_kembali):
    """Return (terlambat: bool, hari_terlambat: int)."""
    if not batas_kembali:
        return False, 0
    now = datetime.now()
    if now > batas_kembali:
        return True, (now - batas_kembali).days
    return False, 0


# ==========================================
# ROUTE 1: LOGIN / REGISTER
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action   = request.form.get('action')
        username = request.form.get('username')
        password = request.form.get('password')
        role     = request.form.get('role')

        if role == 'admin' and action == 'login':
            if password == 'admin123':
                session['user'] = 'Admin'
                session['role'] = 'admin'
                return redirect(url_for('admin_dashboard'))
            else:
                flash("Password Admin Salah!", "danger")

        elif role == 'siswa' and action == 'login':
            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute("SELECT * FROM siswa WHERE username=%s AND password=%s", (username, password))
            akun = cursor.fetchone()
            cursor.close(); db.close()
            if akun:
                session['user'] = username
                session['role'] = 'siswa'
                return redirect(url_for('siswa_dashboard'))
            else:
                flash("Username atau Password Salah!", "danger")

        elif role == 'siswa' and action == 'register':
            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute("SELECT * FROM siswa WHERE username=%s", (username,))
            if cursor.fetchone():
                flash("Username sudah terpakai!", "warning")
                cursor.close(); db.close()
            else:
                cursor.execute("INSERT INTO siswa (username, password) VALUES (%s,%s)", (username, password))
                db.commit()
                session['user'] = username
                session['role'] = 'siswa'
                cursor.close(); db.close()
                return redirect(url_for('siswa_dashboard'))
    return render_template('login.html')


# ==========================================
# ROUTE 2: DASHBOARD ADMIN
# ==========================================
@app.route('/admin', methods=['GET', 'POST'])
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'tambah_buku':
            judul    = request.form.get('judul').strip()
            jenis    = request.form.get('jenis')
            penulis  = request.form.get('penulis', '').strip()
            penerbit = request.form.get('penerbit', '').strip()
            stok     = int(request.form.get('stok', 0))
            cursor.execute("SELECT id FROM buku WHERE judul=%s", (judul,))
            if cursor.fetchone():
                flash(f"Buku '{judul}' sudah ada!", "warning")
            else:
                buku_baru = Buku(judul, jenis, stok)
                cursor.execute(
                    "INSERT INTO buku (judul,jenis,penulis,penerbit,stok,stok_rusak,stok_hilang,waktu_tambah) VALUES (%s,%s,%s,%s,%s,0,0,NOW())",
                    (buku_baru.judul, buku_baru._jenis, penulis, penerbit, buku_baru.get_stok())
                )
                db.commit()
                flash(f"Buku '{judul}' berhasil ditambahkan!", "success")
            cursor.close(); db.close()
            return redirect(url_for('admin_dashboard'))

        elif action == 'tambah_kategori':
            nama = request.form.get('nama_kategori', '').strip()
            if nama:
                cursor.execute("SELECT id FROM kategori WHERE nama=%s", (nama,))
                if cursor.fetchone():
                    flash(f"Kategori '{nama}' sudah ada!", "warning")
                else:
                    cursor.execute("INSERT INTO kategori (nama) VALUES (%s)", (nama,))
                    db.commit()
                    flash(f"Kategori '{nama}' ditambahkan!", "success")
            cursor.close(); db.close()
            return redirect(url_for('admin_dashboard'))

        elif action == 'edit_buku':
            id_buku     = request.form.get('id_buku')
            judul       = request.form.get('judul').strip()
            jenis       = request.form.get('jenis')
            penulis     = request.form.get('penulis', '').strip()
            penerbit    = request.form.get('penerbit', '').strip()
            stok        = int(request.form.get('stok', 0))
            stok_rusak  = int(request.form.get('stok_rusak', 0))
            stok_hilang = int(request.form.get('stok_hilang', 0))
            cursor.execute("SELECT id FROM buku WHERE judul=%s AND id!=%s", (judul, id_buku))
            if cursor.fetchone():
                flash(f"Judul '{judul}' sudah digunakan buku lain!", "warning")
            else:
                cursor.execute(
                    "UPDATE buku SET judul=%s,jenis=%s,penulis=%s,penerbit=%s,stok=%s,stok_rusak=%s,stok_hilang=%s WHERE id=%s",
                    (judul, jenis, penulis, penerbit, stok, stok_rusak, stok_hilang, id_buku)
                )
                db.commit()
                flash(f"Buku '{judul}' berhasil diperbarui!", "success")
            cursor.close(); db.close()
            return redirect(url_for('admin_dashboard'))

    # --- Statistik ---
    cursor.execute("SELECT COALESCE(SUM(stok),0) FROM buku")
    ready_stock = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE status='Dipinjam' AND MONTH(waktu_pinjam)=MONTH(NOW()) AND YEAR(waktu_pinjam)=YEAR(NOW())")
    belum_kembali_bulan = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE status='Dipinjam' AND waktu_pinjam>=DATE_SUB(NOW(),INTERVAL 7 DAY)")
    belum_kembali_minggu = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE status='Dipinjam' AND DATE(waktu_pinjam)=CURDATE()")
    belum_kembali_hari = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(stok_rusak),0) FROM buku")
    total_rusak = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(stok_hilang),0) FROM buku")
    total_hilang = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE status='Dikembalikan'")
    total_kembali = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE status='Dipinjam' AND batas_kembali IS NOT NULL AND batas_kembali < NOW()")
    total_terlambat = cursor.fetchone()[0]

    stats = {
        'ready_stock': ready_stock,
        'belum_kembali': belum_kembali_bulan,
        'belum_kembali_minggu': belum_kembali_minggu,
        'belum_kembali_hari': belum_kembali_hari,
        'rusak': total_rusak,
        'hilang': total_hilang,
        'total_kembali': total_kembali,
        'terlambat': total_terlambat,
    }

    # Daftar buku
    cursor.execute("""
        SELECT id, judul, jenis, penulis, penerbit, stok, stok_rusak, stok_hilang, waktu_tambah,
               (SELECT COUNT(*) FROM peminjaman p WHERE p.id_buku=buku.id AND p.status='Dipinjam') AS dipinjam
        FROM buku ORDER BY waktu_tambah DESC
    """)
    daftar_buku = []
    for r in cursor.fetchall():
        daftar_buku.append({
            'id': r[0], 'judul': r[1], 'jenis': r[2], 'penulis': r[3] or '-',
            'penerbit': r[4] or '-', 'stok': r[5], 'rusak': r[6], 'hilang': r[7],
            'waktu': format_waktu(r[8]), 'dipinjam': r[9]
        })

    cursor.execute("SELECT id, nama FROM kategori ORDER BY nama")
    kategori = cursor.fetchall()

    # Riwayat + filter
    filter_status = request.args.get('filter', 'Semua')
    filter_waktu  = request.args.get('waktu', 'Semua')

    q = """
        SELECT p.id, p.nama_siswa, b.judul, p.status,
               p.waktu_pinjam, p.waktu_kembali, p.batas_kembali, p.diperpanjang
        FROM peminjaman p JOIN buku b ON p.id_buku=b.id WHERE 1=1
    """
    if filter_status == 'Dipinjam':
        q += " AND p.status='Dipinjam'"
    elif filter_status == 'Dikembalikan':
        q += " AND p.status='Dikembalikan'"
    elif filter_status == 'Terlambat':
        q += " AND p.status='Dipinjam' AND p.batas_kembali IS NOT NULL AND p.batas_kembali < NOW()"

    if filter_waktu == 'Hari Ini':
        q += " AND DATE(p.waktu_pinjam)=CURDATE()"
    elif filter_waktu == 'Minggu Ini':
        q += " AND p.waktu_pinjam>=DATE_SUB(NOW(),INTERVAL 7 DAY)"
    elif filter_waktu == 'Bulan Ini':
        q += " AND MONTH(p.waktu_pinjam)=MONTH(NOW()) AND YEAR(p.waktu_pinjam)=YEAR(NOW())"
    q += " ORDER BY p.id DESC"
    cursor.execute(q)

    riwayat = []
    for r in cursor.fetchall():
        terlambat, hari_terlambat = cek_terlambat(r[6]) if r[3] == 'Dipinjam' else (False, 0)
        if r[3] == 'Dikembalikan' and r[4] and r[5]:
            durasi = hitung_durasi(r[4], r[5])
        else:
            durasi = hitung_durasi(r[4]) if r[4] else 0
        riwayat.append({
            'id': r[0], 'nama_siswa': r[1], 'judul': r[2], 'status': r[3],
            'waktu_pinjam': format_waktu(r[4]), 'waktu_kembali': format_waktu(r[5]),
            'batas_kembali': format_waktu(r[6]), 'diperpanjang': r[7] or 0,
            'durasi': durasi, 'terlambat': terlambat, 'hari_terlambat': hari_terlambat,
        })

    cursor.close(); db.close()
    return render_template('admin.html',
        buku=daftar_buku, riwayat=riwayat,
        current_filter=filter_status, current_waktu=filter_waktu,
        stats=stats, kategori=kategori
    )


# ==========================================
# ROUTE 3: EXPORT LOG TXT
# ==========================================
@app.route('/admin/simpan_log')
def admin_simpan_log():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        SELECT p.nama_siswa, b.judul, p.status, p.waktu_pinjam,
               p.waktu_kembali, p.batas_kembali, p.diperpanjang
        FROM peminjaman p JOIN buku b ON p.id_buku=b.id ORDER BY p.id DESC
    """)
    hasil = cursor.fetchall()
    import os
    os.makedirs("file_storage", exist_ok=True)
    with open("file_storage/log_peminjaman.txt", "w", encoding="utf-8") as f:
        f.write("LAPORAN RIWAYAT PEMINJAMAN BUKU PERPUSTAKAAN\n")
        f.write("Decya Library\n")
        f.write(f"Dicetak: {datetime.now().strftime('%d-%m-%Y %H:%M')}\n")
        f.write("=" * 100 + "\n")
        for b in hasil:
            wp  = b[3].strftime('%d-%m-%Y %H:%M') if b[3] else "-"
            wk  = b[4].strftime('%d-%m-%Y %H:%M') if b[4] else "Belum"
            bts = b[5].strftime('%d-%m-%Y %H:%M') if b[5] else "-"
            ext = "Ya" if b[6] else "Tidak"
            terlambat, hari = cek_terlambat(b[5]) if b[2] == 'Dipinjam' else (False, 0)
            ket = f"TERLAMBAT {hari} hari" if terlambat else b[2]
            f.write(f"Siswa: {b[0]:<18} | Buku: {b[1]:<28} | Pinjam: {wp} | Batas: {bts} | Kembali: {wk} | Perpanjang: {ext} | Status: {ket}\n")
    cursor.close(); db.close()
    flash("Log berhasil disimpan di 'file_storage/log_peminjaman.txt'", "success")
    return redirect(url_for('admin_dashboard'))


# ==========================================
# ROUTE 4: DASHBOARD SISWA
# ==========================================
@app.route('/siswa', methods=['GET', 'POST'])
def siswa_dashboard():
    if 'role' not in session or session['role'] != 'siswa':
        return redirect(url_for('login'))

    nama_siswa = session['user']
    db = get_db_connection()
    cursor = db.cursor()

    # PINJAM
    if request.method == 'POST' and request.form.get('action') == 'pinjam':
        id_buku = request.form.get('id_buku')
        cursor.execute("SELECT judul, jenis, stok FROM buku WHERE id=%s", (id_buku,))
        buku_db = cursor.fetchone()
        buku_obj = Buku(buku_db[0], buku_db[1], buku_db[2])
        if buku_obj.cek_ketersediaan():
            batas = datetime.now() + timedelta(days=DURASI_PINJAM_HARI)
            cursor.execute("UPDATE buku SET stok=stok-1 WHERE id=%s", (id_buku,))
            cursor.execute(
                "INSERT INTO peminjaman (nama_siswa,id_buku,status,batas_kembali,diperpanjang) VALUES (%s,%s,'Dipinjam',%s,0)",
                (nama_siswa, id_buku, batas)
            )
            db.commit()
            flash(f"Berhasil meminjam '{buku_obj.judul}'! Batas kembali: {batas.strftime('%d-%m-%Y')}.", "success")
        else:
            flash(f"Maaf, stok buku '{buku_obj.judul}' habis!", "danger")
        cursor.close(); db.close()
        return redirect(url_for('siswa_dashboard'))

    # KEMBALIKAN
    if request.method == 'POST' and request.form.get('action') == 'kembali':
        id_transaksi = request.form.get('id_transaksi')
        cursor.execute("SELECT id_buku FROM peminjaman WHERE id=%s AND status='Dipinjam'", (id_transaksi,))
        trx = cursor.fetchone()
        if trx:
            cursor.execute("UPDATE peminjaman SET status='Dikembalikan',waktu_kembali=NOW() WHERE id=%s", (id_transaksi,))
            cursor.execute("UPDATE buku SET stok=stok+1 WHERE id=%s", (trx[0],))
            db.commit()
            flash("Buku berhasil dikembalikan!", "success")
        cursor.close(); db.close()
        return redirect(url_for('siswa_dashboard'))

    # PERPANJANG
    if request.method == 'POST' and request.form.get('action') == 'perpanjang':
        id_transaksi = request.form.get('id_transaksi')
        cursor.execute(
            "SELECT id, batas_kembali, diperpanjang FROM peminjaman WHERE id=%s AND status='Dipinjam'",
            (id_transaksi,)
        )
        trx = cursor.fetchone()
        if trx:
            if (trx[2] or 0) >= MAKS_PERPANJANG:
                flash(f"Perpanjangan maksimal {MAKS_PERPANJANG}x sudah tercapai!", "warning")
            else:
                batas_lama = trx[1] if trx[1] else datetime.now()
                batas_baru = batas_lama + timedelta(days=DURASI_PERPANJANG)
                cursor.execute(
                    "UPDATE peminjaman SET batas_kembali=%s, diperpanjang=diperpanjang+1 WHERE id=%s",
                    (batas_baru, id_transaksi)
                )
                db.commit()
                flash(f"Peminjaman diperpanjang! Batas baru: {batas_baru.strftime('%d-%m-%Y')}.", "success")
        cursor.close(); db.close()
        return redirect(url_for('siswa_dashboard'))

    # --- GET: Data ---
    # Statistik pribadi
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE nama_siswa=%s", (nama_siswa,))
    total_pinjam = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE nama_siswa=%s AND status='Dipinjam'", (nama_siswa,))
    sedang_dipinjam = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM peminjaman WHERE nama_siswa=%s AND status='Dikembalikan'", (nama_siswa,))
    sudah_kembali = cursor.fetchone()[0]
    cursor.execute("""
        SELECT COUNT(*) FROM peminjaman
        WHERE nama_siswa=%s AND status='Dipinjam' AND batas_kembali IS NOT NULL AND batas_kembali < NOW()
    """, (nama_siswa,))
    terlambat_count = cursor.fetchone()[0]

    statistik = {
        'total_pinjam': total_pinjam,
        'sedang_dipinjam': sedang_dipinjam,
        'sudah_kembali': sudah_kembali,
        'terlambat': terlambat_count,
    }

    # Daftar buku tersedia
    cursor.execute("SELECT id, judul, jenis, penulis, penerbit, stok FROM buku ORDER BY judul")
    daftar_buku = [
        {'id': r[0], 'judul': r[1], 'jenis': r[2], 'penulis': r[3] or '-', 'penerbit': r[4] or '-', 'stok': r[5]}
        for r in cursor.fetchall()
    ]

    # Buku sedang dipinjam + status keterlambatan
    cursor.execute("""
        SELECT p.id, b.judul, p.waktu_pinjam, b.penulis, p.batas_kembali, p.diperpanjang
        FROM peminjaman p JOIN buku b ON p.id_buku=b.id
        WHERE p.nama_siswa=%s AND p.status='Dipinjam'
    """, (nama_siswa,))
    buku_dipinjam = []
    for r in cursor.fetchall():
        terlambat, hari_terlambat = cek_terlambat(r[4])
        durasi    = hitung_durasi(r[2])
        sisa_hari = int((r[4] - datetime.now()).days) if r[4] else None
        buku_dipinjam.append({
            'id': r[0], 'judul': r[1],
            'waktu_pinjam': format_waktu(r[2]),
            'penulis': r[3] or '-',
            'batas_kembali': format_waktu(r[4]),
            'diperpanjang': r[5] or 0,
            'durasi': durasi,
            'sisa_hari': sisa_hari,
            'terlambat': terlambat,
            'hari_terlambat': hari_terlambat,
            'bisa_perpanjang': (r[5] or 0) < MAKS_PERPANJANG,
        })

    # Riwayat 10 terakhir yang sudah dikembalikan
    cursor.execute("""
        SELECT b.judul, p.waktu_pinjam, p.waktu_kembali, p.batas_kembali
        FROM peminjaman p JOIN buku b ON p.id_buku=b.id
        WHERE p.nama_siswa=%s AND p.status='Dikembalikan'
        ORDER BY p.id DESC LIMIT 10
    """, (nama_siswa,))
    riwayat_siswa = []
    for r in cursor.fetchall():
        durasi = hitung_durasi(r[1], r[2])
        # Apakah dikembalikan setelah batas?
        terlambat_saat_itu = r[2] and r[3] and r[2] > r[3]
        riwayat_siswa.append({
            'judul': r[0],
            'waktu_pinjam': format_waktu(r[1]),
            'waktu_kembali': format_waktu(r[2]),
            'durasi': durasi,
            'terlambat': terlambat_saat_itu,
        })

    cursor.close(); db.close()
    return render_template('siswa.html',
        buku=daftar_buku,
        dipinjam=buku_dipinjam,
        statistik=statistik,
        riwayat=riwayat_siswa,
        maks_perpanjang=MAKS_PERPANJANG,
        durasi_pinjam=DURASI_PINJAM_HARI,
    )


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)