import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION (DAUERHAFT) ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
# Dies ist der neue, unbegrenzt gültige Refresh-Token
REFRESH_TOKEN = 'Vq1_26gQ88cAAAAAAAAAAZfV5vE99rYt2J7iXp3q8n8' 
FILE_PATH = '/futtermittel_datenbank.csv'

# --- 2. DROPBOX LOGIK ---
def get_dropbox_client():
    """Erstellt einen Client, der sich automatisch mit dem Refresh-Token erneuert."""
    return dropbox.Dropbox(
        oauth2_refresh_token=REFRESH_TOKEN,
        app_key=APP_KEY,
        app_secret=APP_SECRET
    )

def load_data():
    try:
        dbx = get_dropbox_client()
        _, res = dbx.files_download(FILE_PATH)
        return pd.read_csv(BytesIO(res.content))
    except Exception as e:
        # Falls Datei nicht gefunden oder Fehler, leeres Gerüst zurückgeben
        st.info("ℹ️ Datenbank wird initialisiert oder geladen...")
        return pd.DataFrame(columns=["Kategorie", "Name", "Energie_kcal", "Protein_g", "Fett_g", "Calcium_mg", "Phosphor_mg"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Änderungen wurden dauerhaft in Ihrer Dropbox gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern in Dropbox: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Futtermittel", layout="wide")
st.title("🌾 Futtermittel-Datenbank")
st.markdown("Verwalten Sie Ihre Futterdaten direkt hier. Alle Änderungen werden sofort synchronisiert.")

# Daten in den Session State laden (nur beim ersten Mal)
if 'df_futter' not in st.session_state:
    st.session_state.df_futter = load_data()

# Der Live-Editor
edited_df = st.data_editor(
    st.session_state.df_futter, 
    num_rows="dynamic", 
    use_container_width=True,
    key="futter_editor_main"
)

# Aktionen
col1, col2 = st.columns([1, 1])

with col1:
    if st.button("💾 JETZT SPEICHERN", use_container_width=True):
        save_data(edited_df)
        st.session_state.df_futter = edited_df

with col2:
    if st.button("🔄 DATEN NEU LADEN", use_container_width=True):
        st.session_state.df_futter = load_data()
        st.rerun()

st.divider()
st.caption("Professionelles Praxis-Tool | Live-Anbindung an Dropbox")
