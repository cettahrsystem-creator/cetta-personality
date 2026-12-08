
import io
import requests
import streamlit as st
from PIL import Image
from datetime import datetime

def load_image_from_drive(file_url):
    try:
        if not file_url or str(file_url).strip() in ["", "nan"]:
            return None
        if "drive.google.com" in file_url:
            file_id = file_url.split("/d/")[1].split("/")[0]
            url     = f"https://drive.google.com/uc?export=download&id={file_id}"
        else:
            url = file_url
        response = requests.get(url, timeout=10)
        img      = Image.open(io.BytesIO(response.content))
        return img
    except:
        return None

def format_timer(detik):
    menit = int(detik // 60)
    sisa  = int(detik % 60)
    return f"{menit:02d}:{sisa:02d}"

def render_panduan_blocks(blocks, skip_first_judul=False):
    """
    Render daftar blok panduan (catatan/embed) secara berurutan.
    blocks: list of dict [{"tipe": ..., "judul": ..., "konten": ...}, ...]
    sudah terurut sesuai kolom 'urutan' dari sheet.

    skip_first_judul: kalau True, judul blok pertama TIDAK dicetak ulang
    sebagai heading di dalam isi — dipakai saat judul blok pertama sudah
    dipakai sebagai title expander itu sendiri, biar tidak duplikat.
    """
    for i, blok in enumerate(blocks):
        tipe   = blok.get("tipe", "").strip().lower()
        judul  = blok.get("judul", "").strip()
        konten = blok.get("konten", "").strip()

        if not konten or konten == "nan":
            continue

        tampilkan_judul = judul and judul != "nan" and not (skip_first_judul and i == 0)
        if tampilkan_judul:
            st.markdown(f"**{judul}**")

        if tipe == "catatan":
            st.markdown(konten)
        elif tipe == "embed":
            st.components.v1.iframe(konten, height=480, scrolling=True)

        if i < len(blocks) - 1:
            st.write("")

def label_expander_panduan(blocks, default="📖 Panduan Pengerjaan"):
    """
    Ambil judul dari blok pertama untuk dipakai sebagai title expander.
    Kalau blok pertama tidak punya judul, fallback ke teks default.
    """
    if not blocks:
        return default
    judul_pertama = blocks[0].get("judul", "").strip()
    if judul_pertama and judul_pertama != "nan":
        return f"{judul_pertama}"
    return default
