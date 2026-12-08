from sheets_helper import sheet_to_df
from config import SHEET_ID, KOLOM_PESERTA, KOLOM_HASIL_DETAIL, MAKS_ATTEMPT

def validasi_login(email, id_peserta):
    df        = sheet_to_df(SHEET_ID["peserta"])
    col_email = KOLOM_PESERTA["email"]
    col_id    = KOLOM_PESERTA["id_peserta"]
    col_nama  = KOLOM_PESERTA["nama"]


    # Cek User Name terdaftar, tanpa membedakan huruf besar/kecil
    user_name_input = str(email).strip().casefold()
    user_name_sheet = (
        df[col_email]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.casefold()
    )
    
    match = df[user_name_sheet == user_name_input]
    
    if match.empty:
        return False, "❌ User Name tidak terdaftar.", None
    
    # Cegah login jika ada User Name duplikat
    if len(match) > 1:
        return (
            False,
            "❌ Data User Name bermasalah. Silakan hubungi administrator.",
            None,
        )
    
    # Cek Keypass: tetap membedakan huruf besar/kecil
    row = match.iloc[0]
    
    if str(row[col_id]).strip() != str(id_peserta).strip():
        return False, "❌ Keypass tidak cocok dengan User Name.", None


    # Cek riwayat di Hasil_Detail
    df_detail  = sheet_to_df(SHEET_ID["hasil_detail"])
    attempt_ke = 1
    section_selesai = set()  # set of (id_section, nama_section) yang sudah tersimpan

    if not df_detail.empty and KOLOM_HASIL_DETAIL["email"] in df_detail.columns:
        col_h_email   = KOLOM_HASIL_DETAIL["email"]
        col_attempt   = KOLOM_HASIL_DETAIL["attempt_ke"]
        col_id_sec    = KOLOM_HASIL_DETAIL["id_section"]
        col_nama_sec  = KOLOM_HASIL_DETAIL["nama_section"]

        riwayat = df_detail[
            df_detail[col_h_email].str.lower() == email.lower()
        ]

        if not riwayat.empty:
            attempt_sudah = int(riwayat[col_attempt].astype(int).max())

            # Cek apakah attempt terakhir sudah "selesai" (semua section tersimpan)
            riwayat_last = riwayat[riwayat[col_attempt].astype(int) == attempt_sudah]
            sudah_selesai = "__SELESAI__" in riwayat_last[KOLOM_HASIL_DETAIL["id_soal"]].values

            if sudah_selesai:
                # Attempt terakhir sudah selesai penuh
                if attempt_sudah >= MAKS_ATTEMPT:
                    return False, f"❌ Kamu sudah mengerjakan quiz {MAKS_ATTEMPT}x. Batas maksimal tercapai.", None
                attempt_ke      = attempt_sudah + 1
                section_selesai = set()  # attempt baru, mulai dari awal
            else:
                # Attempt terakhir belum selesai → lanjutkan
                attempt_ke = attempt_sudah
                # Kumpulkan section yang sudah tersimpan di attempt ini
                for _, r in riwayat_last.iterrows():
                    id_sec   = str(r[col_id_sec]).strip()
                    nama_sec = str(r[col_nama_sec]).strip()
                    if id_sec and id_sec != "__SELESAI__":
                        section_selesai.add((id_sec, nama_sec))

    data_peserta = {
        "nama"            : row[col_nama],
        "user_name"       : str(row[col_email]).strip(),
        "keypass"         : str(row[col_id]).strip(),
        "attempt_ke"      : attempt_ke,
        "section_selesai" : section_selesai,
    }
    return True, "✅ Login berhasil!", data_peserta
