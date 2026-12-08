from datetime import datetime
import pandas as pd
from sheets_helper import sheet_to_df, append_rows_batch
from config import SHEET_ID, KOLOM_SOAL, KOLOM_HASIL_DETAIL

def load_soal():
    df             = sheet_to_df(SHEET_ID["soal"])
    sections       = {}
    durasi_section = {}  # {(id_sec, nama_sec): detik}
    for _, row in df.iterrows():
        id_sec   = str(row[KOLOM_SOAL["id_section"]])
        nama_sec = str(row[KOLOM_SOAL["nama_section"]])
        key = (id_sec, nama_sec)
        if key not in sections:
            sections[key] = []
            durasi_section[key] = 0
        sections[key].append(row)

        menit = pd.to_numeric(row[KOLOM_SOAL["waktu_menit"]], errors="coerce")
        menit = 0 if pd.isna(menit) else menit
        durasi_section[key] += menit

    durasi_section_detik = {k: int(v * 60) for k, v in durasi_section.items()}
    total_detik           = sum(durasi_section_detik.values())
    return sections, total_detik, durasi_section_detik

def hitung_skor_section(soal_list, jawaban, id_sec, nama_sec):
    detail_per_soal = []
    for row in soal_list:
        id_soal     = str(row[KOLOM_SOAL["id_soal"]])
        pertanyaan  = str(row[KOLOM_SOAL["pertanyaan"]])
        jenis       = str(row.get(KOLOM_SOAL["jenis_soal"], "pilihan_ganda")).strip().lower()
        jwb_peserta = str(jawaban.get(id_soal, "")).strip()

        if jenis == "pilihan_ganda":
            jwb_benar    = str(row[KOLOM_SOAL["jawaban_benar"]]).strip().lower()
            skor_soal    = float(row[KOLOM_SOAL["skor"]] or 0)
            benar        = jwb_peserta.lower() == jwb_benar
            skor_didapat = skor_soal if benar else 0
            detail_per_soal.append({
                "id_section"      : id_sec,
                "nama_section"    : nama_sec,
                "id_soal"         : id_soal,
                "jenis_soal"      : jenis,
                "pertanyaan"      : pertanyaan,
                "jawaban_peserta" : jwb_peserta if jwb_peserta else "tidak dijawab",
                "jawaban_benar"   : jwb_benar,
                "benar"           : benar,
                "skor_didapat"    : skor_didapat,
            })
        elif jenis == "skala":
            detail_per_soal.append({
                "id_section"      : id_sec,
                "nama_section"    : nama_sec,
                "id_soal"         : id_soal,
                "jenis_soal"      : jenis,
                "pertanyaan"      : pertanyaan,
                "jawaban_peserta" : jwb_peserta if jwb_peserta else "tidak dijawab",
                "jawaban_benar"   : "",
                "benar"           : "",
                "skor_didapat"    : "",
            })
        elif jenis == "free_text":
            jwb_benar = str(row[KOLOM_SOAL["jawaban_benar"]]).strip()
            detail_per_soal.append({
                "id_section"      : id_sec,
                "nama_section"    : nama_sec,
                "id_soal"         : id_soal,
                "jenis_soal"      : jenis,
                "pertanyaan"      : pertanyaan,
                "jawaban_peserta" : jwb_peserta if jwb_peserta else "tidak dijawab",
                "jawaban_benar"   : jwb_benar,
                "benar"           : "",
                "skor_didapat"    : "",
            })
        elif jenis == "pilihan_pk":
            jwb_benar = str(row[KOLOM_SOAL["jawaban_benar"]]).strip()
            detail_per_soal.append({
                "id_section"      : id_sec,
                "nama_section"    : nama_sec,
                "id_soal"         : id_soal,
                "jenis_soal"      : jenis,
                "pertanyaan"      : pertanyaan,
                "jawaban_peserta" : jwb_peserta if jwb_peserta else "tidak dijawab",
                "jawaban_benar"   : jwb_benar,
                "benar"           : "",
                "skor_didapat"    : "",
            })
        elif jenis == "upload_gambar":
            detail_per_soal.append({
                "id_section"      : id_sec,
                "nama_section"    : nama_sec,
                "id_soal"         : id_soal,
                "jenis_soal"      : jenis,
                "pertanyaan"      : pertanyaan,
                "jawaban_peserta" : jwb_peserta if jwb_peserta else "tidak dijawab",
                "jawaban_benar"   : "",
                "benar"           : "",
                "skor_didapat"    : "",
            })

    return detail_per_soal

def simpan_hasil_section(soal_list, jawaban, id_sec, nama_sec,
                         durasi_pengerjaan, email, id_peserta, attempt_ke):
    """Simpan 1 section ke Hasil_Detail pakai batch — 1 API call"""
    ts     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    detail = hitung_skor_section(soal_list, jawaban, id_sec, nama_sec)

    print("DEBUG email saat menyimpan:", repr(email))

    rows = []
    for d in detail:
        rows.append({
            KOLOM_HASIL_DETAIL["timestamp"]       : ts,
            KOLOM_HASIL_DETAIL["email"]           : email,
            KOLOM_HASIL_DETAIL["id_peserta"]      : id_peserta,
            KOLOM_HASIL_DETAIL["attempt_ke"]      : attempt_ke,
            KOLOM_HASIL_DETAIL["id_section"]      : d["id_section"],
            KOLOM_HASIL_DETAIL["nama_section"]    : d["nama_section"],
            KOLOM_HASIL_DETAIL["id_soal"]         : d["id_soal"],
            KOLOM_HASIL_DETAIL["jenis_soal"]      : d["jenis_soal"],
            KOLOM_HASIL_DETAIL["pertanyaan"]      : d["pertanyaan"],
            KOLOM_HASIL_DETAIL["jawaban_peserta"] : d["jawaban_peserta"],
            KOLOM_HASIL_DETAIL["jawaban_benar"]   : d["jawaban_benar"],
            KOLOM_HASIL_DETAIL["benar"]           : d["benar"],
            KOLOM_HASIL_DETAIL["skor_didapat"]    : d["skor_didapat"],
        })

    append_rows_batch(SHEET_ID["hasil_detail"], rows)

def tandai_selesai(email, id_peserta, attempt_ke):
    """
    Tandai attempt ini selesai dengan insert 1 baris flag __SELESAI__
    Dipakai untuk deteksi apakah attempt sudah penuh saat login berikutnya
    """
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    append_rows_batch(SHEET_ID["hasil_detail"], [{
        KOLOM_HASIL_DETAIL["timestamp"]       : ts,
        KOLOM_HASIL_DETAIL["email"]           : email,
        KOLOM_HASIL_DETAIL["id_peserta"]      : id_peserta,
        KOLOM_HASIL_DETAIL["attempt_ke"]      : attempt_ke,
        KOLOM_HASIL_DETAIL["id_section"]      : "__SELESAI__",
        KOLOM_HASIL_DETAIL["nama_section"]    : "__SELESAI__",
        KOLOM_HASIL_DETAIL["id_soal"]         : "__SELESAI__",
        KOLOM_HASIL_DETAIL["jenis_soal"]      : "",
        KOLOM_HASIL_DETAIL["pertanyaan"]      : "",
        KOLOM_HASIL_DETAIL["jawaban_peserta"] : "",
        KOLOM_HASIL_DETAIL["jawaban_benar"]   : "",
        KOLOM_HASIL_DETAIL["benar"]           : "",
        KOLOM_HASIL_DETAIL["skor_didapat"]    : "",
    }])

def rekap_skor(email, id_peserta, attempt_ke):
    """
    Hitung skor didapat vs skor maksimal per section, untuk attempt tertentu.
    Hanya soal jenis pilihan_ganda yang dihitung (jenis lain tidak punya skor pasti).
    Return: list of dict [{"section": ..., "skor": ..., "skor_maks": ...}, ...]
    """
    df_soal   = sheet_to_df(SHEET_ID["soal"])
    df_detail = sheet_to_df(SHEET_ID["hasil_detail"])

    # --- Skor maksimal per section (dari master soal) ---
    df_pg = df_soal[
        df_soal[KOLOM_SOAL["jenis_soal"]].astype(str).str.strip().str.lower() == "pilihan_ganda"
    ].copy()
    df_pg["skor_num"] = pd.to_numeric(df_pg[KOLOM_SOAL["skor"]], errors="coerce").fillna(0)
    skor_maks_map = (
        df_pg.groupby([KOLOM_SOAL["id_section"], KOLOM_SOAL["nama_section"]])["skor_num"]
        .sum()
        .to_dict()
    )

    # --- Skor didapat per section (dari Hasil_Detail milik peserta+attempt ini) ---
    skor_didapat_map = {}
    if not df_detail.empty and KOLOM_HASIL_DETAIL["email"] in df_detail.columns:
        df_detail = df_detail.copy()
        df_detail["_attempt_num"] = pd.to_numeric(
            df_detail[KOLOM_HASIL_DETAIL["attempt_ke"]], errors="coerce"
        )
        mask = (
            (df_detail[KOLOM_HASIL_DETAIL["email"]].str.lower() == email.lower()) &
            (df_detail[KOLOM_HASIL_DETAIL["id_peserta"]].astype(str).str.strip() == str(id_peserta).strip()) &
            (df_detail["_attempt_num"] == float(attempt_ke)) &
            (df_detail[KOLOM_HASIL_DETAIL["id_section"]] != "__SELESAI__")
        )
        df_milik = df_detail[mask].copy()
        df_milik["skor_num"] = pd.to_numeric(
            df_milik[KOLOM_HASIL_DETAIL["skor_didapat"]], errors="coerce"
        ).fillna(0)
        skor_didapat_map = (
            df_milik.groupby([KOLOM_HASIL_DETAIL["id_section"], KOLOM_HASIL_DETAIL["nama_section"]])["skor_num"]
            .sum()
            .to_dict()
        )

    hasil = []
    for key, skor_maks in skor_maks_map.items():
        _, nama_sec = key
        hasil.append({
            "section"   : nama_sec,
            "skor"      : skor_didapat_map.get(key, 0),
            "skor_maks" : skor_maks,
        })
    return hasil
