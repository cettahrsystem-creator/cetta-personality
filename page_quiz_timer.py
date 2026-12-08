import streamlit as st
import streamlit.components.v1 as components

def render_timer(sisa_detik):
    # Inject CSS + JS ke parent window supaya posisi fixed beneran
    st.markdown(f"""
        <style>
        #quiz-floating-timer {{
            position: fixed;
            bottom: 2rem;
            left: 1.5rem;
            background-color: #1e1e1e;
            border: 1px solid #333;
            border-radius: 12px;
            padding: 8px 14px;
            z-index: 999999;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.4);
            font-family: sans-serif;
        }}
        #quiz-timer-label {{
            font-size: 0.65rem;
            color: #aaa;
            margin: 0;
            padding: 0;
        }}
        #quiz-timer-value {{
            font-size: 1.1rem;
            font-weight: 700;
            margin: 0;
            padding: 0;
            color: #00C851;
        }}
        </style>

        <div id="quiz-floating-timer">
            <p id="quiz-timer-label">⏱ Sisa Waktu</p>
            <p id="quiz-timer-value">{int(sisa_detik // 60):02d}:{int(sisa_detik % 60):02d}</p>
        </div>

        <script>
        var sisaDetik = {int(sisa_detik)};

        function pad(n) {{
            return n < 10 ? "0" + n : "" + n;
        }}

        function updateWarna(sisa) {{
            var el = document.getElementById("quiz-timer-value");
            if (!el) return;
            if (sisa > 60) {{
                el.style.color = "#00C851";
            }} else if (sisa > 30) {{
                el.style.color = "#FF8800";
            }} else {{
                el.style.color = "#FF4444";
            }}
        }}

        function triggerTimerHabis() {{
            var btns = window.parent.document.querySelectorAll("button");
            for (var i = 0; i < btns.length; i++) {{
                if (btns[i].innerText.trim() === "__TIMER_HABIS__") {{
                    btns[i].click();
                    break;
                }}
            }}
        }}

        function countdown() {{
            var el = document.getElementById("quiz-timer-value");
            if (!el) return;

            if (sisaDetik <= 0) {{
                el.innerText = "00:00";
                el.style.color = "#FF4444";
                triggerTimerHabis();
                return;
            }}

            var m = Math.floor(sisaDetik / 60);
            var s = sisaDetik % 60;
            el.innerText = pad(m) + ":" + pad(s);
            updateWarna(sisaDetik);
            sisaDetik--;
            setTimeout(countdown, 1000);
        }}

        // Delay sedikit supaya DOM siap
        setTimeout(countdown, 100);
        </script>
    """, unsafe_allow_html=True)
