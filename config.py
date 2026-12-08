import streamlit as st

def _secret(key, default=None):
    """Ambil dari st.secrets, fallback ke default kalau tidak ada."""
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

def _secret_bool(key, default=True):
    """Konversi ke bool dengan aman, baik secrets-nya native bool maupun string 'true'/'false'."""
    val = _secret(key, default)
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("true", "1", "yes", "ya")

def _secret_int(key, default=0):
    """Konversi ke int dengan aman."""
    val = _secret(key, default)
    try:
        return int(val)
    except (ValueError, TypeError):
        return default

def _secret_table(table, key, default=None):
    """Ambil dari nested table di secrets, misal [gcp_oauth] client_id = ..."""
    try:
        return st.secrets.get(table, {}).get(key, default)
    except Exception:
        return default

# =====================
# GOOGLE SHEETS CONFIG
# =====================
GOOGLE_CREDENTIALS = _secret("GOOGLE_CREDENTIALS", {})
SPREADSHEET_ID      = _secret("SPREADSHEET_ID", "")
DRIVE_FOLDER_ID      = _secret("DRIVE_FOLDER_ID", "")

SHEET_ID = {
    "peserta"      : _secret_int("SHEET_ID_PESERTA", 0),
    "soal"         : _secret_int("SHEET_ID_SOAL", 0),
    "hasil_detail" : _secret_int("SHEET_ID_HASIL_DETAIL", 0),
    "section"      : _secret_int("SHEET_ID_SECTION", 0),
    "panduan"      : _secret_int("SHEET_ID_PANDUAN", 0),
}

# =====================
# OAUTH UPLOAD CONFIG (untuk soal jenis upload_gambar)
# =====================
GCP_OAUTH_CLIENT_ID     = _secret_table("gcp_oauth", "client_id", "")
GCP_OAUTH_CLIENT_SECRET = _secret_table("gcp_oauth", "client_secret", "")
GCP_OAUTH_REFRESH_TOKEN = _secret_table("gcp_oauth", "refresh_token", "")
UPLOAD_FOLDER_ID        = _secret_table("drive_upload", "folder_id", "")

# =====================
# APP CONFIG
# =====================
APP_TITLE      = _secret("APP_TITLE", "Quiz App")
APP_ICON       = _secret("APP_ICON", "📝")
APP_SUBTITLE   = _secret("APP_SUBTITLE", "Silakan login untuk memulai quiz")
MAKS_ATTEMPT   = _secret_int("MAKS_ATTEMPT", 2)
USE_TIMER      = _secret_bool("USE_TIMER", True)
TAMPILKAN_SKOR = _secret_bool("TAMPILKAN_SKOR", True)
LOGO_URL       = _secret("LOGO_URL", "")
LOGO_WIDTH     = _secret_int("LOGO_WIDTH", 80)

# =====================
# KOLOM CONFIG
# =====================
KOLOM_PESERTA = {
    "email"      : "user_name",
    "id_peserta" : "keypass",
    "nama"       : "nama",
}

KOLOM_SOAL = {
    "id_section"     : "id_section",
    "nama_section"   : "nama_section",
    "id_soal"        : "id_soal",
    "pertanyaan"     : "pertanyaan",
    "gambar_soal"    : "gambar_soal",
    "jenis_soal"     : "jenis_soal",
    "skala_min"       : "skala_min",
    "skala_max"       : "skala_max",
    "skala_label_min" : "skala_label_min",
    "skala_label_max" : "skala_label_max",
    "jawaban_benar"  : "jawaban_benar",
    "skor"           : "skor",
    "waktu_menit"    : "waktu_menit",
    "required"       : "required",
    "pilihan"        : ["pilihan_a", "pilihan_b", "pilihan_c",
                        "pilihan_d", "pilihan_e", "pilihan_f"],
    "gambar_pilihan" : ["gambar_pilihan_a", "gambar_pilihan_b", "gambar_pilihan_c",
                        "gambar_pilihan_d", "gambar_pilihan_e", "gambar_pilihan_f"],
}

KOLOM_HASIL_DETAIL = {
    "timestamp"       : "timestamp",
    "email"           : "user_name",
    "id_peserta"      : "keypass",
    "attempt_ke"      : "attempt_ke",
    "id_section"      : "id_section",
    "nama_section"    : "nama_section",
    "id_soal"         : "id_soal",
    "jenis_soal"      : "jenis_soal",
    "pertanyaan"      : "pertanyaan",
    "jawaban_peserta" : "jawaban_peserta",
    "jawaban_benar"   : "jawaban_benar",
    "benar"           : "benar",
    "skor_didapat"    : "skor_didapat",
}

KOLOM_SECTION = {
    "id_section"    : "id_section",
    "nama_section"  : "nama_section",
    "deskripsi"     : "deskripsi",
    "pesan_penutup" : "pesan_penutup",
}

KOLOM_PANDUAN = {
    "id_section" : "id_section",
    "urutan"     : "urutan",
    "tipe"       : "tipe",
    "judul"      : "judul",
    "konten"     : "konten",
}

PILIHAN_HURUF    = ["a", "b", "c", "d", "e", "f"]
JENIS_SOAL_VALID = ["pilihan_ganda", "skala", "free_text", "short_answer",
                    "instruksi", "checkbox", "pilihan_pk", "upload_gambar"]
