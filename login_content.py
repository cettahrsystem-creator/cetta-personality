# =====================
# KONTEN HALAMAN LOGIN
# Edit file ini untuk mengubah teks-teks di halaman login
# tanpa perlu menyentuh page_login.py.
# =====================

# --- Hero (banner besar di paling atas) ---
HERO_EYEBROW = "Tahap Seleksi · Personality Test & Screening Questions"
HERO_TITLE   = "Selamat, Anda Telah Lolos ke Tahap Berikutnya"
HERO_TEXT    = (
    "Selamat, Anda telah lolos ke tahap selanjutnya dalam proses rekrutmen ini! "
    "Di tahap ini, Anda akan menjawab pertanyaan screening dan mengerjakan beberapa soal menganai kepribadian singkat. "
    "Jawab saja dengan jujur, tidak ada jawaban benar atau salah. "
    "Sebelum memulai, mohon pahami terlebih dahulu penjelasan mengenai proses tes berikut."
)

# --- Card 1: Tes Kepribadian ---
# Durasi dihitung OTOMATIS dari total menit semua soal (dibulatkan ke atas
# ke kelipatan 15 menit terdekat) -> tidak perlu diisi manual di sini.
CARD1_JUDUL              = "📑 Personality Test"
CARD1_DESKRIPSI_TEMPLATE = (
    "Durasi sekitar {durasi} menit. Jawablah setiap pertanyaan "
    "sesuai dengan kondisi Anda yang sebenarnya."
)

# --- Card 2: Skrining Kesehatan (semua manual, tidak dihitung otomatis) ---
CARD2_JUDUL     = "🔍 Screening Questions"
CARD2_DURASI    = "5 menit"
CARD2_DESKRIPSI = "Kuesioner singkat mengenai kesehatan untuk digunakan sebagai bagian dari kebutuhan proses rekrutmen di CETTA."

# --- Card: Hal yang Perlu Dipersiapkan ---
CHECKLIST_JUDUL = "🟡 Hal yang Perlu Dipersiapkan"
CHECKLIST_ITEMS = [
    "Koneksi internet yang stabil dan baterai perangkat di atas 30 persen",
    "Tambahkan waktu luang sekitar 20 menit tanpa gangguan",
    "Tempat yang tenang agar dapat menjawab dengan fokus",
]

# --- Card: Panduan Pengerjaan (header statis; isi blok diambil dari sheet Panduan) ---
PANDUAN_JUDUL = "📖 Panduan Pengerjaan"
PANDUAN_INTRO = "Mohon simak slide panduan berikut sebelum memulai tes."

# --- Card: Kerahasiaan Data ---
PRIVACY_JUDUL = "🔒 Kerahasiaan Data Anda"
PRIVACY_TEXT  = (
    "Jawaban tes kepribadian dan data kesehatan Anda hanya dapat diakses "
    "oleh tim HR yang berwenang, dan digunakan semata-mata untuk kebutuhan "
    "proses rekrutmen ini."
)

# --- Bagian Verifikasi (di atas form login) ---
VERIFIKASI_JUDUL   = "Verifikasi untuk Melanjutkan"
VERIFIKASI_CAPTION = "Silakan masukkan User Name dan Keypass yang telah diberikan kepada Anda."

# --- Checkbox konfirmasi ---
KONFIRMASI_TEXT = "Saya telah membaca penjelasan tes ini dan menyimak panduan pengerjaan yang tersedia di atas."
LOCK_HINT_TEXT  = "Mohon centang kotak konfirmasi terlebih dahulu untuk mengaktifkan tombol masuk."

# --- Tombol submit ---
BUTTON_TEXT = "Masuk dan Mulai Tes"

# --- Bantuan di bawah form ---
KONTAK_HR_TEXT      = "Mengalami kendala?"
KONTAK_HR_LINK_TEXT = "Hubungi Tim HR"
KONTAK_HR_URL       = "https://wa.me/6285280372472"  # GANTI dengan email/link HR yang sebenarnya
