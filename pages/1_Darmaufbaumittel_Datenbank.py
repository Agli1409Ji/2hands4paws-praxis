import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M' 
FILE_PATH_DARM = '/darmaufbau_datenbank.csv' # Eigene Datei in der Dropbox

# --- 2. DROPBOX LOGIK ---
def get_dropbox_client():
    return dropbox.Dropbox(
        oauth2_refresh_token=REFRESH_TOKEN,
        app_key=APP_KEY,
        app_secret=APP_SECRET
    )

def load_data():
    try:
        dbx = get_dropbox_client()
        metadata, res = dbx.files_download(FILE_PATH_DARM)
        df = pd.read_csv(BytesIO(res.content))
        
        # Zahlenreinigung (falls Kommas statt Punkte genutzt wurden)
        for col in df.columns:
            if col not in ["Name", "Hersteller", "Indikation", "Zusammensetzung"]:
                df[col] = df[col].astype(str).str.replace(',', '.', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        return df
    except Exception:
        # Falls Datei noch nicht existiert, leere Struktur anlegen
        return pd.DataFrame(columns=["Name", "Hersteller", "Indikation", "Dosierung (pro kg)", "Einheit", "Zusammensetzung"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH_DARM, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Darmaufbau-Datenbank wurde gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Darmaufbau", layout="wide")
st.title("🦠 Darmaufbaumittel-Datenbank")
st.markdown("Verwalten Sie hier Probiotika, Präbiotika und Zusätze für die Darmsanierung.")

# Daten laden
if 'df_darm' not in st.session_state:
    st.session_state.df_darm = load_data()

# Editor
edited_df = st.data_editor(
    st.session_state.df_darm, 
    num_rows="dynamic", 
    use_container_width=True,
    key="darm_editor"
)

# Buttons
col1, col2 = st.columns(2)
with col1:
    if st.button("💾 DATENBANK SPEICHERN", use_container_width=True):
        save_data(edited_df)
        st.session_state.df_darm = edited_df

with col2:
    if st.button("🔄 AKTUALISIEREN", use_container_width=True):
        st.session_state.df_darm = load_data()
        st.rerun()

st.divider()
st.caption("Synchronisiert mit Dropbox | Pfad: " + FILE_PATH_DARM)
