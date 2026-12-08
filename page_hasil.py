
import streamlit as st
import pandas as pd
import altair as alt
from config import TAMPILKAN_SKOR
from quiz_logic import rekap_skor

def halaman_hasil():
    st.title("✅ Tes Selesai!")
    st.divider()

    deskripsi = st.session_state.get("deskripsi", {})
    pesan     = deskripsi.get("0", {}).get("pesan_penutup", "")

    if pesan and pesan not in ["", "nan"]:
        st.markdown(pesan)
    else:
        st.success(
            f"Terima kasih, **{st.session_state.nama}**! "
            "Jawabanmu telah tersimpan. Hasil akan diinformasikan lebih lanjut."
        )

    if not TAMPILKAN_SKOR:
        return

    st.divider()
    st.subheader("📊 Ringkasan Skor per Section")

    data_skor = rekap_skor(
        st.session_state.email,
        st.session_state.id_peserta,
        st.session_state.attempt_ke,
    )

    if not data_skor:
        st.info("Belum ada data skor pilihan ganda untuk ditampilkan.")
        return

    df_skor = pd.DataFrame(data_skor)
    df_skor["persentase"] = (
        df_skor["skor"] / df_skor["skor_maks"].replace(0, pd.NA) * 100
    ).fillna(0).round(1)

    df_long = df_skor.melt(
        id_vars="section",
        value_vars=["skor", "skor_maks"],
        var_name="tipe",
        value_name="nilai",
    )
    df_long["tipe"] = df_long["tipe"].map({
        "skor"      : "Skor Didapat",
        "skor_maks" : "Skor Maksimal",
    })

    chart = (
        alt.Chart(df_long)
        .mark_bar()
        .encode(
            x=alt.X("section:N", title="Section", sort=None),
            y=alt.Y("nilai:Q", title="Skor"),
            xOffset=alt.XOffset("tipe:N"),
            color=alt.Color(
                "tipe:N",
                title="",
                scale=alt.Scale(
                    domain=["Skor Didapat", "Skor Maksimal"],
                    range=["#2E86DE", "#D6DBDF"],
                ),
            ),
            tooltip=[
                alt.Tooltip("section:N", title="Section"),
                alt.Tooltip("tipe:N", title="Tipe"),
                alt.Tooltip("nilai:Q", title="Nilai"),
            ],
        )
        .properties(height=350)
    )
    st.altair_chart(chart, use_container_width=True)

    total_skor = df_skor["skor"].sum()
    total_maks = df_skor["skor_maks"].sum()
    pct_total  = round(total_skor / total_maks * 100, 1) if total_maks else 0
    st.caption(f"**Total Skor: {total_skor:g} / {total_maks:g} ({pct_total}%)**")

    with st.expander("Lihat detail angka"):
        st.dataframe(
            df_skor.rename(columns={
                "section"    : "Section",
                "skor"       : "Skor",
                "skor_maks"  : "Skor Maks",
                "persentase" : "Persentase (%)",
            }),
            use_container_width=True,
            hide_index=True,
        )
