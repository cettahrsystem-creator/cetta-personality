# 🎯 Cetta Quiz Form App

A dynamic, configurable online quiz application built with Streamlit. Designed for HR assessments, personality tests, and general knowledge quizzes — with easy duplication for multiple quiz instances.

---

## ✨ Features

- 🔐 **Login validation** — email & ID must match registered participants
- 🔁 **Attempt limit** — configurable maximum attempts per participant
- 📂 **Multi-section quiz** — questions organized by section, answered sequentially
- ⏱️ **Smart timer** — countdown timer that only counts the duration of **remaining (not-yet-submitted) sections**, auto-lock when time runs out
- 📝 **4 question types:**
  - Multiple choice (`pilihan_ganda`)
  - Scale / Likert (`skala`)
  - Free text (`free_text`)
  - Most-Least (P/K) (`pilihan_pk`) — e.g. for DISC assessments
- 🖼️ **Image support** — questions and answer choices can include images from Google Drive
- 🖼️ **Optional logo** — display a logo next to the app title on the login page
- ✅ **Required questions** — configurable per question
- 📊 **Auto-save results** — answers saved to Google Sheets upon completion
- 📈 **Optional score summary** — toggleable bar chart (score obtained vs. max score per section) on the result page
- 🔄 **Easy duplication** — deploy multiple quiz instances from one codebase by changing Streamlit Secrets

---

## 📁 File Structure

```
cetta-quizform-app/
├── app.py                 # Main entry point & router
├── config.py              # Configuration (reads from Streamlit Secrets)
├── sheets_helper.py       # Google Sheets connection & helpers
├── helpers.py             # Image loader & timer formatter
├── auth.py                # Login validation
├── quiz_logic.py          # Quiz logic, score recap, answer saving
├── pages.py               # Page router
├── page_login.py          # Login page (logo, quiz summary, form)
├── page_quiz.py           # Quiz page (tabs, timer, submit)
├── page_quiz_render.py    # Question renderer per type
├── page_quiz_timer.py     # Floating JS timer
├── page_hasil.py          # Result page (closing message + optional score chart)
└── requirements.txt       # Python dependencies
```

---

## 🗂️ Google Sheets Structure

The app requires **1 Google Spreadsheet** with **4 tabs**:

| Tab | Description |
|---|---|
| `Peserta` | Registered participants whitelist |
| `Soal` | Question bank |
| `Hasil_Detail` | Detailed answers per question |
| `Section` | Section descriptions & closing messages |

### Tab: Peserta
| email | id_peserta | nama |

### Tab: Soal
| id_section | nama_section | id_soal | pertanyaan | gambar_soal | jenis_soal | skala_min | skala_max | pilihan_a ... pilihan_f | gambar_pilihan_a ... gambar_pilihan_f | jawaban_benar | skor | waktu_menit | required |

### Tab: Hasil_Detail
| timestamp | email | id_peserta | attempt_ke | id_section | nama_section | id_soal | jenis_soal | pertanyaan | jawaban_peserta | jawaban_benar | benar | skor_didapat |

### Tab: Section
| id_section | nama_section | deskripsi | pesan_penutup |

> Row with `id_section = 0` and `nama_section = quiz` is for the overall quiz description and closing message.

> ⚠️ **Note:** the Spreadsheet ID and every tab's GID are unique per spreadsheet. If you duplicate this app for a new quiz using a **new** spreadsheet, you must re-fetch all GIDs from that new spreadsheet — GIDs from the old spreadsheet will not work.

---

## ⚙️ Question Types

| Type | `jenis_soal` value | Description |
|---|---|---|
| Multiple Choice | `pilihan_ganda` | Choose one from options a–f |
| Scale | `skala` | Slider between `skala_min` and `skala_max` |
| Free Text | `free_text` | Open text answer |
| Most-Least (P/K) | `pilihan_pk` | Select Most (P) and Least (K) from options |

> Only `pilihan_ganda` questions have an automatic, definite score (used for the score chart on the result page). Other types are saved but not auto-scored.

---

## ⏱️ How the Timer Works

- The timer duration shown on the quiz page is calculated as the **sum of `waktu_menit` for sections that have not been submitted yet** — not the total of all sections.
- Every time a participant enters the quiz page (first login or re-login), the timer is recalculated fresh based on their current progress (sections already submitted are excluded).
- This means: if a participant logs out mid-quiz and logs back in, they get a fresh timer covering only their remaining sections — already-submitted sections are locked and not replayed, but the time budget for the remaining work restarts. This is a deliberate, simple design choice (not tamper-proof); if you need a hard deadline that survives logout/login, the start time would need to be persisted server-side (e.g. in Google Sheets) instead of only in `st.session_state`.

---

## 📊 Score Summary Toggle

Set `TAMPILKAN_SKOR` in Secrets to control the result page:
- `true` → shows a grouped bar chart (Score Obtained vs. Max Score) per section, a total score caption, and a detail table
- `false` → result page shows only the closing message, as before

---

## 🖼️ Optional Logo

Set `LOGO_URL` in Secrets to a **direct image link** (raw image URL — e.g. `raw.githubusercontent.com`, or a Google Drive link shared as "Anyone with the link") to show a logo next to the app title on the login page. Leave it empty (`""`) to show the title only.

- `LOGO_WIDTH` controls the logo's fixed pixel width (default `80`).
- If the URL is unreachable, invalid, or private, the app silently falls back to showing the title without a logo.

---

## 🚀 Deployment

### Prerequisites
- Google Cloud project with **Sheets API** and **Drive API** enabled
- Service Account with Editor access to the Spreadsheet and Drive folder
- Streamlit Community Cloud account

### Streamlit Secrets

Configuration is read via `st.secrets`. Fill this in under App Settings → Secrets:

```toml
# ===== Top-level keys MUST come BEFORE any [table] below =====
SPREADSHEET_ID        = "your_spreadsheet_id"
DRIVE_FOLDER_ID       = "your_drive_folder_id"
SHEET_ID_PESERTA      = "0"
SHEET_ID_SOAL         = "123456"
SHEET_ID_HASIL_DETAIL = "234567"
SHEET_ID_SECTION      = "345678"
APP_TITLE             = "Your Quiz Title"
APP_ICON              = "📝"
APP_SUBTITLE          = "Please login to start the quiz"
MAKS_ATTEMPT          = "2"
USE_TIMER             = "true"
TAMPILKAN_SKOR        = true
LOGO_URL              = ""
LOGO_WIDTH            = 80

# ===== Service account credentials, as a TOML table =====
# Copy each field directly from your downloaded credentials.json
[GOOGLE_CREDENTIALS]
type                        = "service_account"
project_id                  = "your-project-id"
private_key_id              = "your-private-key-id"
private_key                 = "-----BEGIN PRIVATE KEY-----\nYOUR_KEY_HERE\n-----END PRIVATE KEY-----\n"
client_email                = "your-service-account@your-project-id.iam.gserviceaccount.com"
client_id                   = "your-client-id"
auth_uri                    = "https://accounts.google.com/o/oauth2/auth"
token_uri                   = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url        = "your-cert-url"
universe_domain             = "googleapis.com"
```

> ⚠️ **Important TOML rule:** once a `[TABLE]` header (like `[GOOGLE_CREDENTIALS]`) appears, every line below it belongs to that table — not to the top level. Always put `[GOOGLE_CREDENTIALS]` **last** in the file, after all your plain top-level keys.

> 💡 `private_key` must stay on a single line with literal `\n` sequences (not real line breaks) for the TOML to parse correctly.

---

## 🛠️ Setup Guide

### Step 1: Setup Google Cloud & Service Account

#### 1. Create a New Project
- Go to [console.cloud.google.com](https://console.cloud.google.com)
- Login with your Google account
- Click the project dropdown in the top left → **"New Project"**
- Fill in **Project Name** → e.g. `quiz-app`
- Click **Create** → wait a few seconds

#### 2. Enable Google Sheets API
- Make sure your new project is selected
- In the top search bar, type **"Google Sheets API"** → click the result
- Click **"Enable"** → wait until active

#### 3. Enable Google Drive API
- In the top search bar, type **"Google Drive API"** → click the result
- Click **"Enable"** → wait until active

> ⚠️ Skipping this step is a common cause of `SpreadsheetNotFound` errors on a freshly created project.

#### 4. Create a Service Account
- In the left menu → **"APIs & Services"** → **"Credentials"**
- Click **"+ Create Credentials"** → select **"Service Account"**
- Fill in:
  - **Service account name:** `quiz-service`
  - **Service account ID:** auto-filled
- Click **"Create and Continue"** → **"Done"** (skip role & user access)

#### 5. Download credentials.json
- In the Credentials page, click the service account you just created
- Select the **"Keys"** tab
- Click **"Add Key"** → **"Create new key"**
- Select **JSON** format → click **Create**
- File `credentials.json` will be downloaded automatically

#### 6. Note the Service Account Email
- In the Credentials page, note the service account email in this format:
```
quiz-service@quiz-app.iam.gserviceaccount.com
```
- This will be used in Step 2 to share Google Sheets & Drive.

---

### Step 2: Setup Google Sheets & Google Drive

#### 1. Copy the Template Drive Folder
- Open this link and make a copy to your Google Drive:
  👉 [Quiz App Template Folder](https://drive.google.com/drive/folders/1LF4c7MSaMLctLIW2TYBFz13qTuzPJpLJ?usp=sharing)
- The folder contains:
```
  📁 Quiz App/
  ├── 📁 Quiz Asset/       ← for question images
  ├── 📁 Quiz Upload/      ← for participant uploads
  └── 📊 Quiz App - Configuration  ← Google Sheets
```

#### 2. Share the Folder & Spreadsheet to Service Account
- Right-click the copied **Quiz App** folder → **"Share"**
- Paste the service account email (copy it exactly — do not retype manually):
```
  quiz-service@quiz-app.iam.gserviceaccount.com
```
- Set role → **"Editor"**
- Click **"Send"**
- Repeat the same for the **"Quiz App - Configuration"** spreadsheet

#### 3. Note the Spreadsheet ID & Sheet GIDs
- Open **Quiz App - Configuration**
- From the URL, note the **Spreadsheet ID** (the ID only — not the full URL):
```
  https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
```
- For each tab, click the tab → note the **GID** from the URL:
```
  https://docs.google.com/spreadsheets/d/.../edit#gid=GID
```

#### 4. Note the Drive Folder ID
- Open the **Quiz Asset** folder
- Note the **Folder ID** from the URL:
```
  https://drive.google.com/drive/folders/FOLDER_ID
```

---

### Step 3: Deploy to Streamlit Cloud

#### 1. Fork or Clone this Repository
- Go to this GitHub repo
- Click **"Fork"** (or clone and push to your own repo)
- Make sure **all files** listed in [File Structure](#-file-structure) are present in the repo root — a missing file (e.g. `page_quiz_render.py`) will cause an `ImportError` on startup.

#### 2. Connect to Streamlit Community Cloud
- Go to [share.streamlit.io](https://share.streamlit.io)
- Login with your GitHub account
- Click **"New app"**
- Fill in:
  - **Repository:** `your-username/cetta-quizform-app`
  - **Branch:** `main`
  - **Main file path:** `app.py`

#### 3. Fill in Streamlit Secrets
- Click **"Advanced settings"** → **"Secrets"** tab
- Paste and fill in the template shown in [Streamlit Secrets](#streamlit-secrets) above

#### 4. Deploy
- Click **"Deploy"** → wait a few minutes
- Your app will be live at `your-app-name.streamlit.app` 🎉

---

### How to Duplicate for a New Quiz
1. Create a **new app** in Streamlit Cloud from the **same repository** (code stays untouched)
2. Set **main file path** → still `app.py`
3. Create a **new Google Sheet** (copy of the template) and, if needed, a **new Service Account** for isolation
4. Fill in **new Secrets**: new `SPREADSHEET_ID`, new GIDs (re-fetched from the new sheet — see warning above), new `GOOGLE_CREDENTIALS`, new title/subtitle, etc.
5. Share the new sheet & Drive folder with the (possibly new) service account email
6. Done! Each app is fully independent ✅

---

## 🐞 Troubleshooting

| Error | Likely Cause | Fix |
|---|---|---|
| `ImportError: cannot import name 'X' from 'Y'` | Wrong file content was pushed (e.g. one `.py` file's content accidentally overwrote another) | Open the file on GitHub and check its content matches what it's supposed to be |
| `gspread.exceptions.SpreadsheetNotFound` | `SPREADSHEET_ID` is a full URL instead of just the ID, OR the sheet hasn't been shared with the service account email, OR Sheets/Drive API not enabled on the GCP project | Check `SPREADSHEET_ID` is the ID only; re-share the sheet to the exact `client_email`; confirm both APIs are enabled |
| `ValueError: Sheet dengan GID ... tidak ditemukan` | GID in Secrets doesn't match any tab in the target spreadsheet (often left over from an old spreadsheet), or type mismatch (GID as string vs. integer) | Re-fetch the correct GID per tab from the current spreadsheet's URL; `config.py` converts these to `int` automatically via `_secret_int()` |
| Secrets values seem to "disappear" / always return default | A `[TABLE]` header in `secrets.toml` (like `[GOOGLE_CREDENTIALS]`) placed too early swallows all keys below it into that table | Move all top-level keys **above** any `[TABLE]` header |
| Logo doesn't appear, no error shown | `LOGO_URL` unreachable (404), private (Drive not shared, or a GitHub blob link instead of raw), or wrong content-type | Use a direct/raw image URL and verify by opening it directly in a browser tab |

For any error, always check the **full traceback** via Streamlit Cloud → **Manage app → Logs** — the error shown on the app page itself is intentionally redacted.

---

## 📦 Dependencies

```
streamlit
gspread
google-auth
google-api-python-client
pandas
Pillow
requests
```

> `altair` (used for the score chart on the result page) ships bundled with `streamlit`, so no separate installation is needed.

---

## 🏢 Built for
**CETTA Online Class**
© 2026 CETTA Online Class. All rights reserved.
