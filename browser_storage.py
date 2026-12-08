import json
import streamlit as st


# =========================================================
# CETTA Browser Storage
# Streamlit Component V2 + browser localStorage
# =========================================================
#
# RESTORE:
# Browser membaca localStorage lalu mengirim hasilnya
# sebagai STATE "restore" ke Python.
#
# SAVE:
# Python mengirim payload ke browser dan JavaScript
# menyimpannya ke localStorage.
#
# Tidak ada SAVE ke Google Sheets di file ini.
# =========================================================


_BROWSER_STORAGE = st.components.v2.component(
    "cetta_browser_storage",
    html="<div></div>",
    js=r"""
export default function(component) {
    const {
        data,
        setStateValue,
    } = component;

    if (!data || !data.storage_key) {
        return;
    }

    const storageKey = data.storage_key;

    // =====================================================
    // RESTORE
    // =====================================================
    if (data.action === "restore") {

        const restoreFlag =
            "__cetta_browser_restore__:" + storageKey;

        // Jangan membaca localStorage berulang-ulang
        // selama lifecycle browser ini.
        if (window[restoreFlag]) {
            return;
        }

        window[restoreFlag] = true;

        let found = false;
        let payload = null;

        try {
            const raw =
                window.localStorage.getItem(storageKey);

            if (raw !== null) {
                payload = JSON.parse(raw);
                found = true;
            }
        } catch (error) {
            console.warn(
                "CETTA browser storage restore failed:",
                error
            );
        }

        // DEBUG sementara
        console.log(
            "CETTA browser storage restoring:",
            storageKey,
            payload
        );

        // RESTORE menggunakan STATE, bukan trigger.
        setStateValue("restore", {
            found: found,
            payload: payload,
        });

        return;
    }

    // =====================================================
    // SAVE
    // =====================================================
    if (data.action === "save") {
        try {
            const payload =
                data.payload === null ||
                data.payload === undefined
                    ? {}
                    : data.payload;

            window.localStorage.setItem(
                storageKey,
                JSON.stringify(payload)
            );

            // DEBUG sementara
            console.log(
                "CETTA browser storage saved:",
                storageKey,
                payload
            );

        } catch (error) {
            console.error(
                "CETTA browser storage save failed:",
                error
            );
        }

        // SAVE tidak mengirim state/trigger ke Python.
        return;
    }
}
""",
)


def restore_browser_state(storage_key):
    """
    Mount component untuk membaca backup dari localStorage.

    Hasil restore disimpan sebagai component STATE sehingga
    tetap tersedia pada rerun berikutnya.
    """

    def _handle_restore():
        component_state = st.session_state.get(
            "cetta_browser_restore"
        )

        restore_event = getattr(
            component_state,
            "restore",
            None,
        )

        if not isinstance(restore_event, dict):
            return

        payload = restore_event.get(
            "payload"
        )

        if (
            restore_event.get("found")
            and isinstance(payload, dict)
        ):
            st.session_state.jawaban.update(
                payload
            )

        # Restore sudah diproses.
        # Setelah ini SAVE boleh berjalan.
        st.session_state._browser_restore_done = True

    return _BROWSER_STORAGE(
        data={
            "action": "restore",
            "storage_key": storage_key,
        },
        default={
            "restore": None,
        },
        key="cetta_browser_restore",
        on_restore_change=_handle_restore,
    )


def save_browser_state(
    storage_key,
    payload,
    component_key="cetta_browser_save",
):
    """
    Mount component untuk menyimpan payload ke localStorage.

    `revision` memastikan data component berubah ketika
    isi jawaban berubah.

    SAVE tidak mengirim event kembali ke Python.
    """

    payload_copy = dict(payload)

    revision = json.dumps(
        payload_copy,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return _BROWSER_STORAGE(
        data={
            "action": "save",
            "storage_key": storage_key,
            "payload": payload_copy,
            "revision": revision,
        },
        key=component_key,
    )
