
import io
import streamlit as st
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from config import (
    GCP_OAUTH_CLIENT_ID, GCP_OAUTH_CLIENT_SECRET,
    GCP_OAUTH_REFRESH_TOKEN, UPLOAD_FOLDER_ID,
)

SCOPES = ["https://www.googleapis.com/auth/drive.file"]

@st.cache_resource
def get_drive_upload_service():
    creds = Credentials(
        token=None,
        refresh_token=GCP_OAUTH_REFRESH_TOKEN,
        client_id=GCP_OAUTH_CLIENT_ID,
        client_secret=GCP_OAUTH_CLIENT_SECRET,
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("drive", "v3", credentials=creds)

def upload_image_to_drive(uploaded_file, nama_file):
    """
    uploaded_file: objek dari st.file_uploader
    nama_file    : nama unik untuk file di Drive (biar tidak bentrok antar peserta)
    Return       : webViewLink (URL) yang bisa dipakai load_image_from_drive()
    """
    service = get_drive_upload_service()
    file_metadata = {
        "name": nama_file,
        "parents": [UPLOAD_FOLDER_ID],
    }
    media = MediaIoBaseUpload(
        io.BytesIO(uploaded_file.getvalue()),
        mimetype=uploaded_file.type,
        resumable=True,
    )
    file = (
        service.files()
        .create(body=file_metadata, media_body=media, fields="id, webViewLink")
        .execute()
    )
    return file.get("webViewLink")
