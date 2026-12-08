import streamlit as st
from datetime import datetime
from pages import halaman_login, halaman_quiz, halaman_hasil
from config import APP_TITLE, APP_ICON

st.set_page_config(
    page_title = APP_TITLE,
    page_icon  = APP_ICON,
    layout     = "centered"
)

def init_session():
    defaults = {
        "logged_in"          : False,
        "email"              : None,
        "id_peserta"         : None,
        "nama"               : None,
        "attempt_ke"         : None,
        "soal_data"          : None,
        "jawaban"            : {},
        "timer_start"        : None,
        "timer_durasi"       : None,
        "quiz_locked"        : False,
        "submitted"          : False,
        "submitted_sections" : set(),
        "section_selesai"    : set(),
        "deskripsi"          : {},
        "active_tab"         : 0,
        "halaman"            : "login",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session()

if st.session_state.halaman == "login":
    halaman_login()
elif st.session_state.halaman == "quiz":
    halaman_quiz()
elif st.session_state.halaman == "hasil":
    halaman_hasil()

st.markdown(f"""
    <style>
    .footer {{
        position: fixed;
        bottom: 0; left: 0; right: 0;
        background-color: #f8f8f8;
        border-top: 1px solid #e0e0e0;
        padding: 8px 0;
        text-align: center;
        font-size: 0.75rem;
        color: #888888;
        z-index: 99998;
    }}
    </style>
    <div class="footer">
        {datetime.now().year} CETTA Online Class.
    </div>
""", unsafe_allow_html=True)
