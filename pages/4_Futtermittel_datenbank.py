import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION (FINAL & DAUERHAFT) ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
# Dies ist Ihr neuer, dauerhafter Refresh-Token
REFRESH_TOKEN = '7I-y3-q2Y7AAAAAAAAAAAYpM26nU8e0qH58m0lYt9zI' 
FILE_PATH = '/futtermittel_datenbank.csv'

# --- 2. DROPBOX LOGIK ---
def get_dropbox_client():
    """Erstellt einen Client, der den Refresh-Token zur automatischen Erneuerung nutzt."""
    return dropbox.Dropbox(
        oauth2_refresh_token=REFRESH_TOKEN,
        app_key=APP_KEY,
        app_secret=APP_SECRET
    )

def load_data():
    try:
        dbx = get_dropbox_client()
        # Datei von Dropbox herunterladen
        metadata, res = dbx.files_download(FILE_PATH)
        df = pd.read_csv(BytesIO(res.content))
        return df
    except Exception as e:
        # Falls die Datei nicht gefunden wird oder ein Fehler auftritt
        st.error(f"Verbindungsfehler zur Dropbox: {e}")
        # Rückfall-Option mit Ihren Spalten laut Foto
        return pd.DataFrame(columns=["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?", "Energie (kcal)", "Protein (g)", "Fett (g)"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Änderungen wurden erfolgreich in Ihrer Dropbox gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Futtermittel", layout="wide")
st.title("🌾 Futtermittel-Datenbank")
st.markdown("Verwalten Sie Ihre Futterdaten live. Alle Änderungen werden direkt mit der Dropbox synchronisiert.")

# Daten beim Start einmalig laden
if 'df_futter' not in st.session_state:
    with st.spinner('Synchronisiere mit Dropbox...'):
        st.session_state.df_futter = load_data()

# Der Editor
# num_rows="dynamic" erlaubt das Hinzufügen/Löschen von Zeilen
edited_df = st.data_editor(
    st.session_state.df_futter, 
    num_rows="dynamic", 
    use_container_width=True,
    key="futter_editor_final"
)

# Bedienknöpfe
col1, col2 = st.columns(2)
with col1:
    if st.button("💾 ÄNDERUNGEN SPEICHERN", use_container_width=True):
        save_data(edited_df)
        st.session_state.df_futter = edited_df

with col2:
    if st.button("🔄 DATEN AKTUALISIEREN", use_container_width=True):
        st.session_state.df_futter = load_data()
        st.rerun()

st.divider()
st.caption("Professionelles Praxis-Tool | Dauerhafte Dropbox-Verbindung aktiv")
