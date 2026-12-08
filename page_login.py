
import streamlit as st
import pandas as pd
import time
import math
from sheets_helper import sheet_to_df
from auth import validasi_login
from quiz_logic import load_soal
from helpers import load_image_from_drive, render_panduan_blocks
from config import (
    SHEET_ID, KOLOM_SOAL, KOLOM_SECTION, KOLOM_PANDUAN,
    LOGO_URL, LOGO_WIDTH,
)
import login_content as lc

CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Inter:wght@400;500;600&family=Source+Sans+Pro:wght@400;600&display=swap');

  :root{
    --hero-a:#F0A23D;
    --hero-b:#1B3A6B;

    --accent:#D9502A;
    --accent-hover:#C2431F;
    --accent-text:#FFFFFF;

    --privacy-bg:#F1FBF6;
    --privacy-border:#D3EFDF;
    --privacy-text:#2F5B48;

    --confirm-bg:#FFF6E8;
    --confirm-border:#F0D9AA;
    --confirm-text:#5B4321;

    --border:#EFE2CC;
    --surface:#FFFFFF;
    --text:#242220;
    --text-soft:#6B6156;
  }

  [data-testid="stAppViewContainer"], .stApp {
    font-family: 'Source Sans Pro', 'Inter', sans-serif;
  }

  .hero {
      background: linear-gradient(135deg, var(--hero-a) 0%, var(--hero-b) 100%);
      border-radius: 20px; padding: 30px 26px; color: #FFFFFF; margin-bottom: 18px;
  }
  .hero .eyebrow {
      font-size: 12.5px; font-weight: 600; text-transform: uppercase;
      letter-spacing: .08em; background: rgba(255,255,255,.18);
      display: inline-block; padding: 5px 12px; border-radius: 99px; margin-bottom: 12px;
  }
  .hero h1 { font-family: 'Baloo 2'; font-weight: 800; font-size: 25px; margin: 0 0 8px; line-height: 1.3; color: #FFFFFF; }
  .hero p { margin: 0; font-size: 14.5px; opacity: .95; line-height: 1.65; color: #FFFFFF; }

  .info-card {
      background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
      padding: 20px 22px; margin-bottom: 14px;
  }
  .info-card h3 { font-family: 'Baloo 2'; font-size: 16px; margin: 0 0 8px; color: var(--text); font-weight: 700; }
  .info-card p, .info-card li { font-size: 13.5px; color: var(--text-soft); line-height: 1.65; margin: 0 0 4px; }
  .info-card ul { margin: 8px 0 0; padding-left: 18px; }

  .privacy-card { background: var(--privacy-bg); border-color: var(--privacy-border); }
  .privacy-card h3, .privacy-card p { color: var(--privacy-text); }

  [data-testid="stCheckbox"] {
      background: var(--confirm-bg); border: 1px solid var(--confirm-border);
      border-radius: 10px; padding: 10px 14px; margin-bottom: 8px;
  }
  [data-testid="stCheckbox"] label p { color: var(--confirm-text) !important; font-size: 13.5px; }

  [data-testid="stFormSubmitButton"] button {
      background: var(--accent) !important; color: var(--accent-text) !important;
      border: none !important; border-radius: 8px !important; font-weight: 600 !important;
      font-family: 'Source Sans Pro', sans-serif !important;
  }
  [data-testid="stFormSubmitButton"] button:hover:not(:disabled) {
      background: var(--accent-hover) !important;
  }
</style>
"""

@st.cache_data(ttl=300)
def load_deskripsi():
    df        = sheet_to_df(SHEET_ID["section"])
    deskripsi = {}
    for _, row in df.iterrows():
        id_sec   = str(row[KOLOM_SECTION["id_section"]]).strip()
        nama_sec = str(row[KOLOM_SECTION["nama_section"]]).strip()
        desk     = str(row[KOLOM_SECTION["deskripsi"]]).strip()
        penutup  = str(row[KOLOM_SECTION["pesan_penutup"]]).strip()
        deskripsi[id_sec] = {
            "nama_section"  : nama_sec,
            "deskripsi"     : desk,
            "pesan_penutup" : penutup,
        }
    return deskripsi

@st.cache_data(ttl=300)
def load_panduan():
    """
    Baca tab Panduan, kelompokkan per id_section, urutkan sesuai kolom 'urutan'.
    Return: {id_section: [list of blok, sudah terurut]}
    """
    df = sheet_to_df(SHEET_ID["panduan"])
    if df.empty:
        return {}

    df["_urutan_num"] = pd.to_numeric(df[KOLOM_PANDUAN["urutan"]], errors="coerce").fillna(999)
    df = df.sort_values("_urutan_num")

    panduan = {}
    for _, row in df.iterrows():
        id_sec = str(row[KOLOM_PANDUAN["id_section"]]).strip()
        blok = {
            "tipe"   : str(row.get(KOLOM_PANDUAN["tipe"], "")).strip(),
            "judul"  : str(row.get(KOLOM_PANDUAN["judul"], "")).strip(),
            "konten" : str(row.get(KOLOM_PANDUAN["konten"], "")).strip(),
        }
        panduan.setdefault(id_sec, []).append(blok)
    return panduan

@st.cache_data(ttl=300)
def load_logo(url):
    return load_image_from_drive(url)

@st.cache_data(ttl=300)
def hitung_durasi_dibulatkan():
    """Total menit semua soal (semua section dianggap Tes Kepribadian), dibulatkan ke atas ke kelipatan 15."""
    df_soal = sheet_to_df(SHEET_ID["soal"])
    total   = pd.to_numeric(df_soal[KOLOM_SOAL["waktu_menit"]], errors="coerce").fillna(0).sum()
    if total <= 0:
        return 0
    return int(math.ceil(total / 15.0) * 15)

def halaman_login():
    st.markdown(CSS, unsafe_allow_html=True)

    # =====================
    # TOMBOL CLEAR CACHE
    # =====================
    col_spacer, col_refresh = st.columns([8, 1])
    with col_refresh:
        if st.button("🔄", help="Muat ulang data terbaru"):
            st.cache_data.clear()
            st.toast("Cache dibersihkan, data dimuat ulang.", icon="✅")
            st.rerun()

    # =====================
    # LOGO (opsional)
    # =====================
    logo = load_logo(LOGO_URL) if LOGO_URL else None
    if logo is not None:
        st.image(logo, width=LOGO_WIDTH)

    # =====================
    # HERO
    # =====================
    st.markdown(f"""
        <div class="hero">
            <span class="eyebrow">{lc.HERO_EYEBROW}</span>
            <h1>{lc.HERO_TITLE}</h1>
            <p>{lc.HERO_TEXT}</p>
        </div>
    """, unsafe_allow_html=True)

    # =====================
    # 2 CARD: TES KEPRIBADIAN & SKRINING KESEHATAN
    # =====================
    durasi_kepribadian = hitung_durasi_dibulatkan()
    card1_desk = lc.CARD1_DESKRIPSI_TEMPLATE.format(durasi=durasi_kepribadian)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
            <div class="info-card">
                <h3>{lc.CARD2_JUDUL}</h3>
                <p>Durasi sekitar {lc.CARD2_DURASI}. {lc.CARD2_DESKRIPSI}</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="info-card">
                <h3>{lc.CARD1_JUDUL}</h3>
                <p>{card1_desk}</p>
            </div>
        """, unsafe_allow_html=True)


    # =====================
    # CARD: HAL YANG PERLU DIPERSIAPKAN
    # =====================
    items_html = "".join(f"<li>{item}</li>" for item in lc.CHECKLIST_ITEMS)
    st.markdown(f"""
        <div class="info-card">
            <h3>{lc.CHECKLIST_JUDUL}</h3>
            <ul>{items_html}</ul>
        </div>
    """, unsafe_allow_html=True)

    # =====================
    # CARD: PANDUAN PENGERJAAN (header statis + blok dari sheet, selalu terbuka)
    # =====================
    panduan      = load_panduan()
    blocks_login = panduan.get("0", [])
    if blocks_login:
        with st.container(border=True):
            st.markdown(f"**{lc.PANDUAN_JUDUL}**")
            st.caption(lc.PANDUAN_INTRO)
            render_panduan_blocks(blocks_login)

    # =====================
    # CARD: KERAHASIAAN DATA
    # =====================
    st.markdown(f"""
        <div class="info-card privacy-card">
            <h3>{lc.PRIVACY_JUDUL}</h3>
            <p>{lc.PRIVACY_TEXT}</p>
        </div>
    """, unsafe_allow_html=True)

    # =====================
    # VERIFIKASI — pakai elemen native Streamlit, warna ikut tema default (adaptif)
    # =====================
    st.subheader(lc.VERIFIKASI_JUDUL)
    st.caption(lc.VERIFIKASI_CAPTION)

    deskripsi = load_deskripsi()

    # =====================
    # CHECKBOX WAJIB SEBELUM LOGIN
    # =====================
    sudah_baca = st.checkbox(lc.KONFIRMASI_TEXT, key="sudah_baca_petunjuk")
    if not sudah_baca:
        st.caption(lc.LOCK_HINT_TEXT)

    # =====================
    # FORM LOGIN — input pakai style default Streamlit (adaptif tema)
    # =====================
    with st.form("form_login"):
        email      = st.text_input("User Name", placeholder="contoh: QoB5ajl")
        id_peserta = st.text_input("Keypass")
        submit     = st.form_submit_button(
            lc.BUTTON_TEXT,
            use_container_width = True,
            disabled             = not sudah_baca,
        )

    st.caption(f"{lc.KONTAK_HR_TEXT} [{lc.KONTAK_HR_LINK_TEXT}]({lc.KONTAK_HR_URL})")

    if submit:
        if not sudah_baca:
            st.error("❌ Kamu wajib mencentang bahwa sudah membaca petunjuk pengerjaan.")
            return
        if not email or not id_peserta:
            st.error("❌ User Name dan Keypass wajib diisi.")
            return
        with st.spinner("Memvalidasi identitas..."):
            valid, pesan, data = validasi_login(email, id_peserta)
        if not valid:
            st.error(pesan)
            return

        st.session_state.logged_in       = True
        st.session_state.email           = data["user_name"]
        st.session_state.id_peserta      = data["keypass"]
        st.session_state.nama            = data["nama"]

        st.session_state.attempt_ke      = data["attempt_ke"]
        st.session_state.deskripsi       = deskripsi
        st.session_state.panduan         = panduan
        st.session_state.section_selesai = data["section_selesai"]
        st.session_state.submitted_sections = data["section_selesai"].copy()
        with st.spinner("Memuat soal..."):
            sections, total_detik, durasi_section = load_soal()
            st.session_state.soal_data = sections

            sisa_detik = sum(
                d for key, d in durasi_section.items()
                if key not in st.session_state.section_selesai
            )
            st.session_state.timer_durasi = sisa_detik
            st.session_state.timer_start  = time.time()
        st.session_state.halaman = "quiz"
        st.rerun()
