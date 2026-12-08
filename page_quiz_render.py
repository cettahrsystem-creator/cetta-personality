import streamlit as st

from helpers import load_image_from_drive
from drive_upload_helper import upload_image_to_drive
from config import KOLOM_SOAL, PILIHAN_HURUF


@st.cache_data(ttl=3600, show_spinner=False)
def _load_image_cached(url):
    """
    Cache gambar per URL selama 1 jam, supaya rerun (misal klik jawaban
    di soal lain dalam section yang sama) tidak fetch ulang gambar yang
    sudah pernah diambil sebelumnya.
    """
    return load_image_from_drive(url)


def _get_browser_sync_key():
    """Identitas attempt untuk membatasi sinkronisasi widget restore."""
    id_peserta = str(
        st.session_state.get("id_peserta", "")
    ).strip()

    attempt_ke = str(
        st.session_state.get("attempt_ke", "")
    ).strip()

    return (
        f"cetta_quiz_answers:"
        f"{id_peserta}:"
        f"attempt:{attempt_ke}"
    )


def _sync_restored_widget_state(
    id_soal,
    value,
    widget_key,
):
    """
    Setelah browser restore, isi state widget satu kali dari
    st.session_state.jawaban sebelum widget dibuat.

    Ini menangani kondisi ketika widget sempat dibuat pada run
    pertama sebelum trigger RESTORE diterima.
    """
    if not st.session_state.get(
        "_browser_restore_done",
        False,
    ):
        return False

    sync_key = _get_browser_sync_key()

    synced = st.session_state.setdefault(
        "_browser_widget_sync_done",
        set(),
    )

    sync_id = f"{sync_key}:{id_soal}"

    if sync_id in synced:
        return False

    if value is not None:
        st.session_state[widget_key] = value

    synced.add(sync_id)
    return True


def render_soal(row, id_soal, jenis, quiz_locked, section_locked, no_urut, nama_section):
    locked      = quiz_locked or section_locked
    pertanyaan  = str(row[KOLOM_SOAL["pertanyaan"]])
    gambar_soal = str(row[KOLOM_SOAL["gambar_soal"]]).strip()
    required    = str(row.get(KOLOM_SOAL["required"], "")).strip().lower() == "ya"
    label_soal  = f"{no_urut}"

    # Jenis instruksi — tidak ada label nomor soal
    if jenis == "instruksi":
        _render_instruksi(pertanyaan, gambar_soal)
        return

    with st.container(border=True):
        if required:
            st.markdown(f"**{label_soal}:** {pertanyaan} :red[*]")
        else:
            st.markdown(f"**{label_soal}:** {pertanyaan}")

        if gambar_soal and gambar_soal not in ["", "nan"]:
            img = _load_image_cached(gambar_soal)
            if img:
                st.image(img, use_container_width=True)

        if jenis == "pilihan_ganda":
            _render_pilihan_ganda(row, id_soal, locked, label_soal)
        elif jenis == "skala":
            _render_skala(row, id_soal, locked, label_soal)
        elif jenis == "free_text":
            _render_free_text(id_soal, locked, label_soal)
        elif jenis == "short_answer":
            _render_short_answer(id_soal, locked, label_soal)
        elif jenis == "checkbox":
            _render_checkbox(row, id_soal, locked, label_soal)
        elif jenis == "pilihan_pk":
            _render_pilihan_pk(row, id_soal, locked)
        elif jenis == "upload_gambar":
            _render_upload_gambar(id_soal, locked, label_soal)


def _get_pilihan_list(row):
    pilihan_list = []
    for huruf in PILIHAN_HURUF:
        teks = str(row.get(f"pilihan_{huruf}", "")).strip()
        if teks and teks != "nan":
            pilihan_list.append((huruf, teks))
    return pilihan_list


def _render_instruksi(pertanyaan, gambar_soal):
    """Hanya tampilkan teks/gambar tanpa input — tidak ada label nomor"""
    st.markdown(pertanyaan)
    if gambar_soal and gambar_soal not in ["", "nan"]:
        img = _load_image_cached(gambar_soal)
        if img:
            st.image(img, use_container_width=True)


def _render_pilihan_ganda(row, id_soal, locked, label_soal):
    pilihan_labels = []
    pilihan_values = []

    for huruf in PILIHAN_HURUF:
        teks       = str(row.get(f"pilihan_{huruf}", "")).strip()
        gambar_jwb = str(row.get(f"gambar_pilihan_{huruf}", "")).strip()

        if teks and teks != "nan":
            pilihan_labels.append(f"{huruf.upper()}. {teks}")
            pilihan_values.append(huruf)

        elif gambar_jwb and gambar_jwb != "nan":
            pilihan_labels.append(f"{huruf.upper()}. [Gambar]")
            pilihan_values.append(huruf)

    for huruf in PILIHAN_HURUF:
        gambar_jwb = str(
            row.get(
                f"gambar_pilihan_{huruf}",
                "",
            )
        ).strip()

        if gambar_jwb and gambar_jwb != "nan":
            img_jwb = _load_image_cached(gambar_jwb)

            if img_jwb:
                st.image(
                    img_jwb,
                    caption=f"Pilihan {huruf.upper()}",
                    width=200,
                )

    jawaban_skrg = st.session_state.jawaban.get(
        id_soal,
        None,
    )

    index_default = (
        pilihan_values.index(jawaban_skrg)
        if jawaban_skrg in pilihan_values
        else None
    )

    widget_key = f"soal_{id_soal}"

    restored_synced = _sync_restored_widget_state(
        id_soal,
        jawaban_skrg,
        widget_key,
    )

    pilihan_dipilih = st.radio(
        label            = f"Jawaban {label_soal}:",
        options          = pilihan_values,
        format_func      = lambda x, pl=pilihan_labels, pv=pilihan_values: next(
            (p for p in pl if p.startswith(x.upper())),
            x,
        ),
        index            = None if restored_synced else index_default,
        key              = widget_key,
        disabled         = locked,
        horizontal       = False,
        label_visibility = "collapsed",
    )

    if pilihan_dipilih and not locked:
        st.session_state.jawaban[id_soal] = (
            pilihan_dipilih
        )


def _render_skala(row, id_soal, locked, label_soal):
    skala_min_raw = row.get(
        KOLOM_SOAL["skala_min"],
        "",
    )

    skala_max_raw = row.get(
        KOLOM_SOAL["skala_max"],
        "",
    )

    skala_min = (
        int(skala_min_raw)
        if str(skala_min_raw).strip()
        not in ["", "nan"]
        else 1
    )

    skala_max = (
        int(skala_max_raw)
        if str(skala_max_raw).strip()
        not in ["", "nan"]
        else 10
    )

    label_min = str(
        row.get(
            KOLOM_SOAL["skala_label_min"],
            "",
        )
    ).strip()

    label_max = str(
        row.get(
            KOLOM_SOAL["skala_label_max"],
            "",
        )
    ).strip()

    opsi = list(
        range(
            skala_min,
            skala_max + 1,
        )
    )

    jawaban_ada = str(
        st.session_state.jawaban.get(
            id_soal,
            "",
        )
    ).strip()

    nilai_default = None

    if jawaban_ada:
        try:
            nilai_default = int(
                jawaban_ada
            )
        except ValueError:
            nilai_default = None

    index_default = (
        opsi.index(nilai_default)
        if nilai_default in opsi
        else None
    )

    widget_key = f"soal_{id_soal}"

    restored_synced = _sync_restored_widget_state(
        id_soal,
        nilai_default,
        widget_key,
    )

    nilai = st.radio(
        label            = f"Jawaban {label_soal}:",
        options          = opsi,
        index            = None if restored_synced else index_default,
        key              = widget_key,
        disabled         = locked,
        horizontal       = True,
        label_visibility = "collapsed",
    )

    keterangan = []

    if label_min and label_min not in ["", "nan"]:
        keterangan.append(
            f"**{skala_min}** = {label_min}"
        )

    if label_max and label_max not in ["", "nan"]:
        keterangan.append(
            f"**{skala_max}** = {label_max}"
        )

    if keterangan:
        st.caption(
            "  ·  ".join(keterangan)
        )

    if nilai is not None and not locked:
        st.session_state.jawaban[id_soal] = (
            str(nilai)
        )


def _render_free_text(id_soal, locked, label_soal):
    teks_default = st.session_state.jawaban.get(
        id_soal,
        "",
    )

    widget_key = f"soal_{id_soal}"

    restored_synced = _sync_restored_widget_state(
        id_soal,
        teks_default,
        widget_key,
    )

    teks = st.text_area(
        label            = f"Jawaban {label_soal}:",
        value            = "" if restored_synced else teks_default,
        key              = widget_key,
        disabled         = locked,
        height           = 120,
        placeholder      = "Tuliskan jawabanmu di sini...",
        label_visibility = "collapsed",
    )

    if not locked:
        st.session_state.jawaban[id_soal] = teks


def _render_short_answer(id_soal, locked, label_soal):
    """Text input 1 baris — untuk jawaban pendek"""
    teks_default = st.session_state.jawaban.get(
        id_soal,
        "",
    )

    widget_key = f"soal_{id_soal}"

    restored_synced = _sync_restored_widget_state(
        id_soal,
        teks_default,
        widget_key,
    )

    teks = st.text_input(
        label            = f"Jawaban {label_soal}:",
        value            = "" if restored_synced else teks_default,
        key              = widget_key,
        disabled         = locked,
        placeholder      = "Tuliskan jawaban singkatmu...",
        label_visibility = "collapsed",
    )

    if not locked:
        st.session_state.jawaban[id_soal] = teks


def _render_checkbox(row, id_soal, locked, label_soal):
    """Checkbox — bisa pilih lebih dari 1, disimpan sebagai 'a,c'"""
    pilihan_list = _get_pilihan_list(row)

    if not pilihan_list:
        st.warning(
            "Tidak ada pilihan untuk soal ini."
        )
        return

    # Parse jawaban yang sudah ada
    jawaban_ada = st.session_state.jawaban.get(
        id_soal,
        "",
    )

    checked_huruf = (
        set(jawaban_ada.split(","))
        if jawaban_ada
        else set()
    )

    st.caption(
        "Pilih semua yang sesuai:"
    )

    new_checked = set()

    for huruf, teks in pilihan_list:
        checkbox_key = f"soal_{id_soal}_cb_{huruf}"

        restored_synced = _sync_restored_widget_state(
            f"{id_soal}_cb_{huruf}",
            huruf in checked_huruf,
            checkbox_key,
        )

        is_checked = st.checkbox(
            label    = f"{huruf.upper()}. {teks}",
            value    = False if restored_synced else (huruf in checked_huruf),
            key      = checkbox_key,
            disabled = locked,
        )

        if is_checked:
            new_checked.add(huruf)

    if not locked:
        # Simpan sebagai "a,c" urut abjad
        hasil = (
            ",".join(
                sorted(new_checked)
            )
            if new_checked
            else ""
        )

        st.session_state.jawaban[id_soal] = hasil

    if new_checked:
        labels_checked = [
            f"{h.upper()}. {t}"
            for h, t in pilihan_list
            if h in new_checked
        ]

        st.caption(
            f"✅ Dipilih: "
            f"{', '.join(labels_checked)}"
        )


def _render_pilihan_pk(row, id_soal, locked):
    pilihan_list = _get_pilihan_list(row)

    if not pilihan_list:
        st.warning(
            "Tidak ada pilihan untuk soal ini."
        )
        return

    jawaban_ada = st.session_state.jawaban.get(
        id_soal,
        "",
    )

    current_p = None
    current_k = None

    if jawaban_ada and "|" in jawaban_ada:
        parts = dict(
            item.split(":")
            for item in jawaban_ada.split("|")
        )

        current_p = parts.get("P")
        current_k = parts.get("K")

    header_cols = st.columns(
        [4, 1, 1]
    )

    with header_cols[0]:
        st.markdown("**Pilihan**")

    with header_cols[1]:
        st.markdown("**P**")

    with header_cols[2]:
        st.markdown("**K**")

    st.divider()

    new_p = current_p
    new_k = current_k

    for huruf, teks in pilihan_list:
        cols = st.columns(
            [4, 1, 1]
        )

        with cols[0]:
            st.write(
                f"{huruf.upper()}. {teks}"
            )

        with cols[1]:
            p_key = f"soal_{id_soal}_P_{huruf}"

            restored_p_synced = _sync_restored_widget_state(
                f"{id_soal}_P_{huruf}",
                current_p == huruf,
                p_key,
            )

            p_checked = st.checkbox(
                label    = "",
                value    = False if restored_p_synced else (current_p == huruf),
                key      = p_key,
                disabled = locked,
            )

            if p_checked:
                new_p = huruf

        with cols[2]:
            k_key = f"soal_{id_soal}_K_{huruf}"

            restored_k_synced = _sync_restored_widget_state(
                f"{id_soal}_K_{huruf}",
                current_k == huruf,
                k_key,
            )

            k_checked = st.checkbox(
                label    = "",
                value    = False if restored_k_synced else (current_k == huruf),
                key      = k_key,
                disabled = locked,
            )

            if k_checked:
                new_k = huruf

    if new_p and new_k:
        if new_p == new_k:
            st.error(
                "❌ Pilihan P dan K tidak boleh sama!"
            )

        else:
            jawaban_baru = (
                f"P:{new_p}|K:{new_k}"
            )

            if not locked:
                st.session_state.jawaban[id_soal] = (
                    jawaban_baru
                )

            label_p = next(
                (
                    t
                    for h, t in pilihan_list
                    if h == new_p
                ),
                "",
            )

            label_k = next(
                (
                    t
                    for h, t in pilihan_list
                    if h == new_k
                ),
                "",
            )

            st.caption(
                f"✅ Paling: **{new_p.upper()}. {label_p}** "
                f"| Kurang: **{new_k.upper()}. {label_k}**"
            )

    elif new_p and not new_k:
        st.caption(
            f"Paling: **{new_p.upper()}** "
            f"— belum pilih Kurang"
        )

    elif new_k and not new_p:
        st.caption(
            f"Kurang: **{new_k.upper()}** "
            f"— belum pilih Paling"
        )


def _render_upload_gambar(
    id_soal,
    locked,
    label_soal,
):
    jawaban_ada = st.session_state.jawaban.get(
        id_soal,
        "",
    )

    if locked:
        if jawaban_ada:
            st.markdown(
                f"📎 [Lihat gambar yang sudah diupload]"
                f"({jawaban_ada})"
            )
        else:
            st.caption(
                "Tidak ada gambar yang diupload."
            )

        return

    if jawaban_ada:
        st.success(
            "✅ Gambar sudah diupload."
        )

        st.markdown(
            f"📎 [Lihat gambar tersimpan]"
            f"({jawaban_ada})"
        )

        if st.button(
            "🔄 Ganti gambar",
            key=f"soal_{id_soal}_ganti",
        ):
            st.session_state.jawaban[id_soal] = ""

            st.rerun()

        return

    uploaded_file = st.file_uploader(
        label       = "Pilih file melalui tombol \"⬆️ Upload\" di bawah",
        type        = ["jpg", "jpeg", "png"],
        key         = f"soal_{id_soal}_uploader",
        help        = "Hanya menerima format JPG dan PNG",
    )

    st.caption(
        "📌 Setelah file terpilih, klik tombol "
        "**\"⬆️ Upload gambar ini\"** untuk menyimpannya."
    )

    if uploaded_file is not None:
        st.image(
            uploaded_file,
            caption="Pratinjau",
            width=300,
        )

        col_button, col_instruction = st.columns([1, 2])
        
        with col_button:
            upload_clicked = st.button(
                "⬆️ Upload gambar ini",
                key=f"soal_{id_soal}_upload_btn",
            )
        
        with col_instruction:
            st.caption(
                "Pastikan klik tombol **\"⬆️ Upload gambar ini\"** sebelum klik submit untuk upload gambar."
            )
        
        if upload_clicked:
            with st.spinner(
                "Mengupload..."
            ):
                try:
                    nama_unik = (
                        f"{st.session_state.id_peserta}_"
                        f"attempt{st.session_state.attempt_ke}_"
                        f"{id_soal}_{uploaded_file.name}"
                    )

                    link = upload_image_to_drive(
                        uploaded_file,
                        nama_unik,
                    )

                    st.session_state.jawaban[id_soal] = (
                        link
                    )

                    st.success(
                        "✅ Berhasil diupload!"
                    )

                    st.rerun()

                except Exception as e:
                    st.error(
                        f"❌ Upload gagal: {e}"
                    )
