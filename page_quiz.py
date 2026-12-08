import streamlit as st
import time

from helpers import format_timer, render_panduan_blocks
from quiz_logic import simpan_hasil_section, tandai_selesai
from page_quiz_timer import render_timer
from page_quiz_render import render_soal
from browser_storage import (
    restore_browser_state,
    save_browser_state,
)
from config import KOLOM_SOAL, MAKS_ATTEMPT, USE_TIMER, APP_TITLE


def _get_browser_storage_key():
    """
    Namespace backup browser berdasarkan peserta + attempt.

    Browser storage hanya menjadi backup lokal.
    Google Sheets tetap hanya ditulis melalui flow Submit
    yang sudah ada.
    """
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


def _restore_browser_answers():
    """
    Mount browser restore satu kali pada awal attempt.

    Hasil restore diproses oleh callback di
    browser_storage.py, lalu dimasukkan ke
    st.session_state.jawaban.
    """
    if st.session_state.get(
        "_browser_restore_done",
        False,
    ):
        return

    storage_key = _get_browser_storage_key()

    restore_browser_state(
        storage_key
    )


def _cek_required(soal_list, jawaban):
    belum_dijawab = []
    no_urut_counter = 0

    for row in soal_list:
        jenis = str(
            row.get(KOLOM_SOAL["jenis_soal"], "")
        ).strip().lower()

        if jenis == "instruksi":
            continue

        no_urut_counter += 1

        required = (
            str(
                row.get(KOLOM_SOAL["required"], "")
            ).strip().lower()
            == "ya"
        )

        if not required:
            continue

        id_soal = str(
            row[KOLOM_SOAL["id_soal"]]
        )

        jwb = jawaban.get(
            id_soal,
            "",
        )

        if jenis == "pilihan_pk":
            if not (
                jwb
                and "|" in jwb
                and "P:" in jwb
                and "K:" in jwb
            ):
                belum_dijawab.append(
                    no_urut_counter
                )
        else:
            if not jwb or jwb.strip() == "":
                belum_dijawab.append(
                    no_urut_counter
                )

    return belum_dijawab


def _simpan_semua_section_timer_habis(
    sections,
    submitted_sec,
    jawaban,
    durasi,
    email,
    id_peserta,
    attempt_ke,
):
    for key, soal_list in sections.items():
        if key not in submitted_sec:
            id_sec, nama_sec = key

            simpan_hasil_section(
                soal_list,
                jawaban,
                id_sec,
                nama_sec,
                durasi,
                email,
                id_peserta,
                attempt_ke,
            )


def _sync_active_tab():
    """
    Sinkronisasi tab yang dipilih user ke active_tab.

    st.tabs() menggunakan key="quiz_tabs".
    Nilai widget berupa label tab yang sedang aktif.
    """
    selected = st.session_state.get(
        "quiz_tabs"
    )

    labels = st.session_state.get(
        "_quiz_tab_labels",
        [],
    )

    if selected in labels:
        st.session_state.active_tab = (
            labels.index(selected)
        )


def _set_quiz_tab_before_render(tab_labels):
    """
    Menentukan tab aktif SEBELUM st.tabs() dibuat.

    Penting:
    st.session_state.quiz_tabs tidak boleh diubah setelah
    widget st.tabs(key="quiz_tabs") sudah di-instansiasi.
    """
    if not tab_labels:
        return

    active_tab = st.session_state.get(
        "active_tab",
        0,
    )

    if active_tab < 0:
        active_tab = 0

    if active_tab >= len(tab_labels):
        active_tab = len(tab_labels) - 1

    st.session_state.active_tab = active_tab

    # Set state widget sebelum st.tabs() dibuat.
    st.session_state.quiz_tabs = (
        tab_labels[active_tab]
    )


@st.fragment
def _render_section_soal(
    soal_list,
    quiz_locked,
    section_locked,
    id_sec,
    nama_sec,
):
    """
    Dibungkus @st.fragment supaya interaksi jawaban hanya
    melakukan rerun pada bagian soal, bukan seluruh halaman.
    """
    no_urut_counter = 0

    for row in soal_list:
        id_soal = str(
            row[KOLOM_SOAL["id_soal"]]
        )

        jenis = str(
            row.get(
                KOLOM_SOAL["jenis_soal"],
                "pilihan_ganda",
            )
        ).strip().lower()

        if jenis == "instruksi":
            no_urut = 0
        else:
            no_urut_counter += 1
            no_urut = no_urut_counter

        render_soal(
            row,
            id_soal,
            jenis,
            quiz_locked,
            section_locked,
            no_urut,
            nama_sec,
        )

    # =========================================================
    # =========================================================
    # BROWSER BACKUP
    #
    # Setiap section memiliki instance SAVE sendiri.
    # Karena function ini adalah @st.fragment, perubahan
    # jawaban pada section tersebut dapat memicu SAVE tanpa
    # user harus kembali ke tab pertama.
    #
    # Tidak perlu memeriksa section_locked karena jawaban
    # yang sudah submit tetap boleh ikut tersimpan sebagai
    # backup lokal.
    #
    # SAVE dilakukan hanya setelah RESTORE selesai.
    # =========================================================
    if (
        not quiz_locked
        and st.session_state.get(
            "_browser_restore_done",
            False,
        )
    ):
        save_browser_state(
            _get_browser_storage_key(),
            dict(
                st.session_state.jawaban
            ),
            component_key=(
                f"cetta_browser_save_{id_sec}"
            ),
        )



def halaman_quiz():

    # =========================================================
    # BROWSER RESTORE
    #
    # Harus dilakukan sebelum soal dirender supaya jawaban
    # hasil restore dapat dipakai sebagai default widget.
    # =========================================================
    _restore_browser_answers()

    elapsed = (
        time.time()
        - st.session_state.timer_start
    )

    # =========================================================
    # TIMER
    # =========================================================
    if USE_TIMER:
        sisa_detik = max(
            0,
            st.session_state.timer_durasi
            - elapsed,
        )

        quiz_locked = (
            sisa_detik <= 0
            or st.session_state.quiz_locked
        )
    else:
        sisa_detik = None
        quiz_locked = (
            st.session_state.quiz_locked
        )

    # =========================================================
    # STATE TAB
    # =========================================================
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = 0

    st.title(
        f"📝 {APP_TITLE}"
    )

    st.caption(
        f"Halo, **{st.session_state.email}** | "
        f"Attempt ke-{st.session_state.attempt_ke} "
        f"dari {MAKS_ATTEMPT}"
    )

    st.divider()

    # =========================================================
    # TIMER DISPLAY
    # =========================================================
    if USE_TIMER:
        render_timer(sisa_detik)

    # =========================================================
    # TIMER EXPIRED BUTTON
    # =========================================================
    timer_habis = False

    if USE_TIMER:
        _placeholder = st.empty()

        with _placeholder:
            timer_habis = st.button(
                "__TIMER_HABIS__",
                key="timer_habis_btn",
            )

        _placeholder.empty()

    # =========================================================
    # TIMER HABIS — EVENT DARI JS TIMER
    # =========================================================
    if (
        USE_TIMER
        and timer_habis
        and not st.session_state.submitted
    ):
        sections = (
            st.session_state.soal_data
        )

        submitted_sec = (
            st.session_state.submitted_sections
        )

        durasi = format_timer(
            st.session_state.timer_durasi
        )

        with st.spinner(
            "⏰ Waktu habis! Menyimpan jawaban..."
        ):
            _simpan_semua_section_timer_habis(
                sections,
                submitted_sec,
                st.session_state.jawaban,
                durasi,
                st.session_state.email,
                st.session_state.id_peserta,
                st.session_state.attempt_ke,
            )

            tandai_selesai(
                st.session_state.email,
                st.session_state.id_peserta,
                st.session_state.attempt_ke,
            )

        st.session_state.submitted = True
        st.session_state.quiz_locked = True
        st.session_state.halaman = "hasil"

        st.rerun()

    # =========================================================
    # TIMER HABIS — FALLBACK
    # =========================================================
    if (
        USE_TIMER
        and sisa_detik <= 0
        and not st.session_state.submitted
    ):
        st.warning(
            "⏰ Waktu habis!"
        )

        sections = (
            st.session_state.soal_data
        )

        submitted_sec = (
            st.session_state.submitted_sections
        )

        durasi = format_timer(
            st.session_state.timer_durasi
        )

        with st.spinner(
            "Menyimpan jawaban..."
        ):
            _simpan_semua_section_timer_habis(
                sections,
                submitted_sec,
                st.session_state.jawaban,
                durasi,
                st.session_state.email,
                st.session_state.id_peserta,
                st.session_state.attempt_ke,
            )

            tandai_selesai(
                st.session_state.email,
                st.session_state.id_peserta,
                st.session_state.attempt_ke,
            )

        st.session_state.submitted = True
        st.session_state.quiz_locked = True
        st.session_state.halaman = "hasil"

        st.rerun()

    # =========================================================
    # DATA QUIZ
    # =========================================================
    sections = (
        st.session_state.soal_data
    )

    section_keys = list(
        sections.keys()
    )

    submitted_sec = (
        st.session_state.submitted_sections
    )

    semua_selesai = (
        len(submitted_sec)
        == len(section_keys)
    )

    deskripsi = st.session_state.get(
        "deskripsi",
        {},
    )

    panduan = st.session_state.get(
        "panduan",
        {},
    )

    # =========================================================
    # TENTUKAN SECTION YANG TAMPIL
    #
    # Tampilkan seluruh section yang sudah selesai
    # + section pertama yang belum selesai.
    # =========================================================
    section_tampil = []

    for key in section_keys:
        section_tampil.append(key)

        if key not in submitted_sec:
            break

    # =========================================================
    # BUAT LABEL TABS
    # =========================================================
    tab_labels = []

    for key in section_tampil:
        id_sec, nama_sec = key

        if key in submitted_sec:
            tab_labels.append(
                f"✅ {nama_sec}"
            )
        else:
            tab_labels.append(
                f"📂 {nama_sec}"
            )

    # =========================================================
    # TAB KONFIRMASI
    #
    # Muncul hanya setelah semua section selesai.
    # =========================================================
    if (
        semua_selesai
        and not st.session_state.submitted
    ):
        tab_labels.append(
            "📋 Konfirmasi"
        )

    # =========================================================
    # SIMPAN LABEL UNTUK CALLBACK
    # =========================================================
    st.session_state._quiz_tab_labels = (
        tab_labels
    )

    # =========================================================
    # VALIDASI ACTIVE TAB
    # =========================================================
    if not tab_labels:
        return

    if (
        st.session_state.active_tab < 0
        or st.session_state.active_tab
        >= len(tab_labels)
    ):
        st.session_state.active_tab = 0

    # =========================================================
    # PENTING:
    # SET WIDGET STATE SEBELUM st.tabs()
    #
    # Ini menggantikan pendekatan lama yang mencoba
    # mengubah st.session_state.quiz_tabs setelah
    # st.tabs() dibuat.
    # =========================================================
    _set_quiz_tab_before_render(
        tab_labels
    )

    # =========================================================
    # RENDER TABS
    # =========================================================
    if len(tab_labels) == 1:
        tabs = [
            st.container()
        ]
    else:
        tabs = st.tabs(
            tab_labels,
            key="quiz_tabs",
            on_change=_sync_active_tab,
        )

    # =========================================================
    # RENDER SECTION SOAL
    # =========================================================
    for tab_idx, (
        tab,
        key,
    ) in enumerate(
        zip(
            tabs,
            section_tampil,
        )
    ):
        id_sec, nama_sec = key

        soal_list = sections[key]

        section_locked = (
            key in submitted_sec
        )

        with tab:

            # =================================================
            # DESKRIPSI SECTION
            # =================================================
            desk_sec = (
                deskripsi
                .get(id_sec, {})
                .get(
                    "deskripsi",
                    "",
                )
            )

            if (
                desk_sec
                and desk_sec != "nan"
                and not section_locked
            ):
                st.info(desk_sec)

            # =================================================
            # PANDUAN SECTION
            # =================================================
            blocks_sec = panduan.get(
                id_sec,
                [],
            )

            if (
                blocks_sec
                and not section_locked
            ):
                with st.container(
                    border=True
                ):
                    st.markdown(
                        "**📖 Panduan Section Ini**"
                    )

                    render_panduan_blocks(
                        blocks_sec
                    )

            # =================================================
            # SOAL
            # =================================================
            _render_section_soal(
                soal_list,
                quiz_locked,
                section_locked,
                id_sec,
                nama_sec,
            )

            # =================================================
            # SUBMIT SECTION
            # =================================================
            if (
                not section_locked
                and not quiz_locked
            ):
                st.write("")

                col = st.columns(
                    [2, 2, 2]
                )

                with col[1]:

                    if st.button(
                        f"Submit Section {nama_sec}",
                        key=(
                            f"submit_section_"
                            f"{id_sec}"
                        ),
                        use_container_width=True,
                        type="primary",
                    ):

                        # =====================================
                        # CEK REQUIRED
                        # =====================================
                        belum = _cek_required(
                            soal_list,
                            st.session_state.jawaban,
                        )

                        if belum:

                            nomor_list = ", ".join(
                                [
                                    f"nomor {n}"
                                    for n in belum
                                ]
                            )

                            st.error(
                                f"❌ Soal berikut wajib "
                                f"diisi: Soal {nama_sec} "
                                f"{nomor_list}"
                            )

                        else:

                            # =================================
                            # SIMPAN SECTION
                            # =================================
                            with st.spinner(
                                f"Menyimpan Section "
                                f"{nama_sec}..."
                            ):
                                simpan_hasil_section(
                                    soal_list,
                                    st.session_state.jawaban,
                                    id_sec,
                                    nama_sec,
                                    format_timer(
                                        int(elapsed)
                                    ),
                                    st.session_state.email,
                                    st.session_state.id_peserta,
                                    st.session_state.attempt_ke,
                                )

                            # =================================
                            # UPDATE PROGRESS
                            # =================================
                            st.session_state.submitted_sections.add(
                                key
                            )

                            # =================================
                            # CARI SECTION PERTAMA
                            # YANG BELUM DISUBMIT
                            # =================================
                            next_tab_idx = None

                            for i, next_key in enumerate(
                                section_keys
                            ):
                                if (
                                    next_key
                                    not in st.session_state.submitted_sections
                                ):
                                    next_tab_idx = i
                                    break

                            # =================================
                            # TENTUKAN TARGET TAB
                            #
                            # Masih ada section:
                            # → first unsubmitted
                            #
                            # Semua selesai:
                            # → Konfirmasi
                            # =================================
                            if next_tab_idx is not None:

                                st.session_state.active_tab = (
                                    next_tab_idx
                                )

                            else:

                                # Konfirmasi berada setelah
                                # seluruh section.
                                st.session_state.active_tab = (
                                    len(section_keys)
                                )

                            # =================================
                            # CLEAR CACHE
                            # =================================
                            st.cache_data.clear()

                            # =================================
                            # RERUN
                            #
                            # Pada rerun berikutnya:
                            #
                            # 1. submitted_sections sudah update
                            # 2. section_tampil dihitung ulang
                            # 3. tab_labels dihitung ulang
                            # 4. active_tab sudah menunjuk target
                            # 5. _set_quiz_tab_before_render()
                            #    mengatur quiz_tabs
                            # 6. st.tabs() dibuat
                            # =================================
                            st.rerun()

            # =================================================
            # SECTION TERKUNCI
            # =================================================
            elif section_locked:

                st.success(
                    f"✅ Section {nama_sec} sudah terkunci. "
                    "Scroll ke atas dan pilih section "
                    "selanjutnya (📂)."
                )

    # =========================================================
    # TAB KONFIRMASI
    # =========================================================
    if (
        semua_selesai
        and not st.session_state.submitted
    ):

        konfirmasi_tab_idx = len(
            section_tampil
        )

        with tabs[
            konfirmasi_tab_idx
        ]:

            st.subheader(
                "📋 Konfirmasi Jawaban"
            )

            st.write("")

            st.info(
                f"Kamu telah menyelesaikan semua "
                f"**{len(section_keys)} section**. "
                "Pastikan semua jawaban sudah benar "
                "sebelum menyimpan."
            )

            st.write("")

            # =================================================
            # RINGKASAN SECTION
            # =================================================
            for key in section_keys:

                id_sec, nama_sec = key

                st.markdown(
                    f"✅ **{nama_sec}** — sudah dikerjakan"
                )

            st.write("")

            col = st.columns(
                [2, 2, 2]
            )

            with col[1]:

                if st.button(
                    "💾 Simpan Semua Jawaban",
                    key="btn_simpan_semua",
                    use_container_width=True,
                    type="primary",
                ):

                    with st.spinner(
                        "Menyimpan..."
                    ):
                        tandai_selesai(
                            st.session_state.email,
                            st.session_state.id_peserta,
                            st.session_state.attempt_ke,
                        )

                    st.session_state.submitted = True

                    st.session_state.quiz_locked = True

                    st.session_state.halaman = "hasil"

                    st.rerun()
