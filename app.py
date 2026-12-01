import streamlit as st
import csv
import io
import math

# ==========================================================
# FUNGSI PERHITUNGAN STATISTIK MANUAL (TANPA LIBRARY STATISTIK)
# ==========================================================

def urutkan_data(data):
    arr = list(data)
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

def hitung_mean(data):
    total = 0.0
    for x in data:
        total += x
    return total / len(data)

def hitung_kuartil_inc(urut, p):
    n = len(urut)
    pos = p * (n - 1)
    bawah = math.floor(pos)
    atas = math.ceil(pos)
    if bawah == atas:
        return urut[bawah]
    return urut[bawah] + (pos - bawah) * (urut[atas] - urut[bawah])

def hitung_modus(urut):
    frek = {}
    for x in urut:
        frek[x] = frek.get(x, 0) + 1
    maks = max(frek.values())
    if maks == 1:
        return "Tidak ada modus"
    daftar = [str(int(k)) if float(k).is_integer() else str(k) for k, v in frek.items() if v == maks]
    return f"{', '.join(daftar)} (frekuensi {maks})"

def hitung_variansi_simpangan(data, mean):
    sq = sum((x - mean) ** 2 for x in data)
    n = len(data)
    var_s = sq / (n - 1)
    var_p = sq / n
    return var_s, math.sqrt(var_s), var_p, math.sqrt(var_p)

def hitung_tabel_sturges(urut):
    n = len(urut)
    k = max(1, math.ceil(1 + 3.322 * math.log10(n)))
    rentang = urut[-1] - urut[0]
    lebar = (rentang / k) if rentang > 0 else 1.0
    tabel = []
    bawah = urut[0]

    for i in range(k):
        atas = bawah + lebar
        if i < k - 1:
            f = sum(1 for x in urut if bawah <= x < atas)
            tutup = ")"
        else:
            f = sum(1 for x in urut if bawah <= x <= atas + 1e-9)
            tutup = "]"
        peluang = f / n
        tabel.append({
            "Kelas": i + 1,
            "Interval Kelas": f"[{bawah:.2f} - {atas:.2f}{tutup}",
            "Frekuensi": f,
            "Frek. Relatif": round(peluang, 4),
            "Persen (%)": f"{peluang * 100:.2f}%",
            "bawah": bawah,
            "atas": atas
        })
        bawah = atas
    return tabel

def buat_svg_histogram(tabel):
    w, h = 640, 320
    pad_k, pad_kn, pad_a, pad_b = 55, 25, 30, 50
    dasar_y = h - pad_b
    frek_maks = max((item["Frekuensi"] for item in tabel), default=1) or 1
    jumlah_kelas = len(tabel)
    lebar_b = (w - pad_k - pad_kn) / jumlah_kelas

    elemen = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#ffffff; border:1px solid #cbd5e1; border-radius:8px;">',
        f'<line x1="{pad_k}" y1="{dasar_y}" x2="{w - pad_kn}" y2="{dasar_y}" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{pad_k}" y1="{pad_a}" x2="{pad_k}" y2="{dasar_y}" stroke="#1e293b" stroke-width="2"/>'
    ]

    for idx, item in enumerate(tabel):
        x1 = pad_k + idx * lebar_b
        tinggi_b = (item["Frekuensi"] / frek_maks) * (h - pad_a - pad_b)
        y1 = dasar_y - tinggi_b
        elemen.append(
            f'<rect x="{x1:.2f}" y="{y1:.2f}" width="{lebar_b:.2f}" height="{tinggi_b:.2f}" '
            f'fill="#3b82f6" stroke="#1e3a8a" stroke-width="1.5"/>'
        )
        if item["Frekuensi"] > 0:
            elemen.append(
                f'<text x="{(x1 + lebar_b / 2):.2f}" y="{(y1 - 6):.2f}" text-anchor="middle" '
                f'font-size="12" font-weight="bold" fill="#1e3a8a">{item["Frekuensi"]}</text>'
            )
        elemen.append(
            f'<text x="{x1:.2f}" y="{dasar_y + 18}" text-anchor="middle" font-size="11" fill="#334155">'
            f'{item["bawah"]:.1f}</text>'
        )

    elemen.append(
        f'<text x="{(pad_k + jumlah_kelas * lebar_b):.2f}" y="{dasar_y + 18}" text-anchor="middle" '
        f'font-size="11" fill="#334155">{tabel[-1]["atas"]:.1f}</text>'
    )
    elemen.append(
        f'<text x="{w / 2}" y="{h - 10}" text-anchor="middle" font-size="13" font-weight="bold" fill="#334155">'
        f'Interval Kelas (Aturan Sturges)</text>'
    )
    elemen.append('</svg>')
    return "\n".join(elemen)


# ==========================================================
# KONFIGURASI TAMPILAN & HALAMAN START STREAMLIT
# ==========================================================

st.set_page_config(
    page_title="StatKu - Analisis Statistik Deskriptif Data Tunggal",
    page_icon="📊",
    layout="wide"
)

# Tema warna pastel pink-biru menyesuaikan desain StatKu aslimu
st.markdown("""
    <style>
    .stApp { background-color: #eef2f7; }
    .hero-box {
        background: linear-gradient(135deg, #a6daff 0%, #ffd6e7 100%);
        padding: 2.2rem;
        border-radius: 16px;
        text-align: center;
        border: 2px solid #93c5fd;
        margin-bottom: 1.5rem;
    }
    .banner-header {
        background-color: #a6daff;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        border-left: 6px solid #2563eb;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

if "mulai" not in st.session_state:
    st.session_state.mulai = False
if "input_teks" not in st.session_state:
    st.session_state.input_teks = ""

# --- HALAMAN PEMBUKA (START) ---
if not st.session_state.mulai:
    st.markdown("""
        <div class="hero-box">
            <h1 style="color:#0f172a; margin-bottom:0.3rem;">📊 StatKu</h1>
            <h4 style="color:#1e3a8a; margin-top:0;">Aplikasi Analisis Statistik Deskriptif Data Tunggal</h4>
            <p style="color:#334155; font-size:15px; max-width:650px; margin: 1rem auto;">
                Hitung ukuran pemusatan, ukuran letak (kuartil interpolasi linear), ukuran penyebaran,
                deteksi pencilan (pagar Tukey), tabel distribusi frekuensi aturan Sturges, serta histogram secara instan
                — dibangun dari logika algoritma pemrograman dasar tanpa pustaka statistik eksternal.
            </p>
        </div>
    """, unsafe_allow_html=True)

    col_tengah1, col_tengah2, col_tengah3 = st.columns([1.2, 1, 1.2])
    with col_tengah2:
        if st.button("🚀 Start Analisis Sekarang", type="primary", use_container_width=True):
            st.session_state.mulai = True
            st.rerun()
        if st.button("✨ Coba Dengan Contoh Data", use_container_width=True):
            st.session_state.input_teks = "65 55 76 67 80 98 78 34 54"
            st.session_state.mulai = True
            st.rerun()

# --- HALAMAN UTAMA KALKULATOR STATISTIK ---
else:
    col_head, col_back = st.columns([5, 1])
    with col_head:
        st.markdown("""
            <div class="banner-header">
                <h3 style="margin:0; color:#0f172a;">StatKu: Analisis Statistik Deskriptif Data Tunggal</h3>
                <small style="color:#1e293b;">Manual Tanpa Library Statistik | Kuartil Interpolasi Linear & Aturan Sturges</small>
            </div>
        """, unsafe_allow_html=True)
    with col_back:
        st.write("")
        if st.button("⬅️ Halaman Awal", use_container_width=True):
            st.session_state.mulai = False
            st.rerun()

    panel_kiri, panel_kanan = st.columns([1, 1.15], gap="large")

    with panel_kiri:
        st.subheader("1. Input Data Tunggal")
        file_csv = st.file_uploader("Impor File CSV (Opsional)", type=["csv"])
        if file_csv is not None:
            isi = file_csv.getvalue().decode("utf-8-sig")
            pembaca = csv.reader(io.StringIO(isi))
            daftar_angka = []
            for baris in pembaca:
                for sel in baris:
                    bersih = sel.strip()
                    if bersih:
                        try:
                            val = float(bersih)
                            daftar_angka.append(str(int(val)) if val.is_integer() else str(val))
                        except ValueError:
                            continue
            if daftar_angka:
                st.session_state.input_teks = ", ".join(daftar_angka)
            else:
                st.warning("Tidak ada data angka valid di dalam file CSV.")

        teks_mentah = st.text_area(
            "Masukkan angka (pisahkan dengan koma, titik koma, spasi, atau baris baru):",
            value=st.session_state.input_teks,
            height=120,
            placeholder="Contoh: 65 55 76 67 80 98 78 34 54"
        )
        st.session_state.input_teks = teks_mentah

        btn1, btn2, btn3 = st.columns(3)
        proses = btn1.button("▶️ Proses Analisis", type="primary", use_container_width=True)
        contoh = btn2.button("📋 Isi Contoh", use_container_width=True)
        bersih_btn = btn3.button("🗑️ Bersihkan", use_container_width=True)

        if contoh:
            st.session_state.input_teks = "65 55 76 67 80 98 78 34 54"
            st.rerun()
        if bersih_btn:
            st.session_state.input_teks = ""
            st.rerun()

    # Proses perhitungan otomatis jika ada data valid atau tombol Proses ditekan
    if proses or teks_mentah.strip():
        token = (
            teks_mentah.replace(",", " ")
            .replace(";", " ")
            .replace("\n", " ")
            .split()
        )
        if not token:
            with panel_kiri:
                st.warning("Masukkan data angka terlebih dahulu.")
        else:
            try:
                data_asli = [float(item) for item in token]
                if len(data_asli) < 2:
                    with panel_kiri:
                        st.warning("Masukkan minimal 2 angka untuk dianalisis.")
                else:
                    urut = urutkan_data(data_asli)
                    n = len(urut)
                    rentang = urut[-1] - urut[0]
                    mean = hitung_mean(urut)
                    q1 = hitung_kuartil_inc(urut, 0.25)
                    q2 = hitung_kuartil_inc(urut, 0.50)
                    q3 = hitung_kuartil_inc(urut, 0.75)
                    iqr = q3 - q1
                    pagar_bawah = q1 - 1.5 * iqr
                    pagar_atas = q3 + 1.5 * iqr
                    pencilan = [x for x in urut if x < pagar_bawah or x > pagar_atas]
                    var_s, std_s, var_p, std_p = hitung_variansi_simpangan(urut, mean)

                    pencilan_str = (
                        ", ".join(str(int(x)) if x.is_integer() else f"{x:.4f}" for x in pencilan)
                        if pencilan else "Tidak ada pencilan"
                    )

                    laporan = (
                        f"Jumlah Data (n)          : {n}\n"
                        f"Minimum / Maksimum       : {urut[0]:.4f} / {urut[-1]:.4f}\n"
                        f"Jangkauan (Range)        : {rentang:.4f}\n"
                        f"--------------------------------------------------\n"
                        f"Rata-rata (Mean)         : {mean:.4f}\n"
                        f"Median (Q2)              : {q2:.4f}\n"
                        f"Modus                    : {hitung_modus(urut)}\n"
                        f"--------------------------------------------------\n"
                        f"Kuartil 1 (Q1)           : {q1:.4f}\n"
                        f"Kuartil 3 (Q3)           : {q3:.4f}\n"
                        f"IQR (Q3 - Q1)            : {iqr:.4f}\n"
                        f"--------------------------------------------------\n"
                        f"Variansi Sampel (s^2)    : {var_s:.4f}\n"
                        f"Simpangan Baku Sampel (s): {std_s:.4f}\n"
                        f"Variansi Populasi (σ^2)  : {var_p:.4f}\n"
                        f"Simpangan Baku Pop. (σ)  : {std_p:.4f}\n"
                        f"--------------------------------------------------\n"
                        f"Batas Bawah (Q1-1.5*IQR) : {pagar_bawah:.4f}\n"
                        f"Batas Atas (Q3+1.5*IQR)  : {pagar_atas:.4f}\n"
                        f"Pencilan Terdeteksi      : {pencilan_str}"
                    )

                    with panel_kiri:
                        st.subheader("2. Ringkasan Statistik Deskriptif & Pencilan")
                        st.code(laporan, language="text")

                    tabel = hitung_tabel_sturges(urut)
                    tabel_tampil = [
                        {
                            "Kelas": row["Kelas"],
                            "Interval Kelas": row["Interval Kelas"],
                            "Frekuensi": row["Frekuensi"],
                            "Frek. Relatif": f"{row['Frek. Relatif']:.4f}",
                            "Persen (%)": row["Persen (%)"]
                        }
                        for row in tabel
                    ]

                    with panel_kanan:
                        st.subheader("3. Tabel Frekuensi (Sturges), Peluang & Persentase")
                        st.dataframe(tabel_tampil, use_container_width=True, hide_index=True)

                        st.subheader("4. Histogram Distribusi Frekuensi")
                        st.markdown(buat_svg_histogram(tabel), unsafe_allow_html=True)

            except ValueError:
                with panel_kiri:
                    st.error("Format Salah: Pastikan semua input berupa angka.")