import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials
from config import GOOGLE_CREDENTIALS, SPREADSHEET_ID

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def _sanitize(value):
    """
    Konversi tipe numpy/pandas (int64, float64, bool_, dll) ke tipe Python
    native, supaya selalu JSON-serializable saat dikirim ke Google Sheets API.
    Numpy scalar selalu punya method .item() yang balikin tipe Python asli.
    """
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    if pd.isna(value):
        return ""
    return value

@st.cache_resource
def get_client():
    creds = Credentials.from_service_account_info(dict(GOOGLE_CREDENTIALS), scopes=SCOPES)
    return gspread.authorize(creds)

def get_sheet_by_id(sheet_id):
    client      = get_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    for ws in spreadsheet.worksheets():
        if ws.id == sheet_id:
            return ws
    raise ValueError(f"Sheet dengan GID {sheet_id} tidak ditemukan.")

@st.cache_data(ttl=300)
def sheet_to_df(sheet_id):
    ws   = get_sheet_by_id(sheet_id)
    data = ws.get_all_records()
    return pd.DataFrame(data)

def append_row(sheet_id, row_dict):
    ws         = get_sheet_by_id(sheet_id)
    headers    = ws.row_values(1)
    row_values = [_sanitize(row_dict.get(h, "")) for h in headers]
    ws.append_row(row_values)

def append_rows_batch(sheet_id, list_of_dicts):
    """Tambah banyak baris sekaligus — 1 API call"""
    if not list_of_dicts:
        return
    ws      = get_sheet_by_id(sheet_id)
    headers = ws.row_values(1)
    rows    = [
        [_sanitize(row_dict.get(h, "")) for h in headers]
        for row_dict in list_of_dicts
    ]
    ws.append_rows(rows, value_input_option="USER_ENTERED")
