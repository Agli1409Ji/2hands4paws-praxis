import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'Vq1_26gQ88cAAAAAAAAAAZfV5vE99rYt2J7iXp3q8n8'

# WICHTIG: Laut Foto 2 heißt die Datei exakt so (Groß-/Kleinschreibung beachten)
FILE_PATH = '/futtermittel_datenbank.csv'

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
        # Wir versuchen die Datei zu laden
        metadata, res = dbx.files_download(FILE_PATH)
        df = pd.read_csv(BytesIO(res.content))
        return df
    except Exception as e:
        st.error(f"Verbindungsfehler: {e}")
        # Falls es nicht klappt, geben wir eine leere Tabelle mit Ihren Spalten aus Foto 2 zurück
        return pd.DataFrame(columns=["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?", "Energie (kcal)", "Protein (g)", "Fett (g)"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Daten erfolgreich in Dropbox gespeichert!")
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Futtermittel", layout="wide")
st.title("🌾 Futtermittel-Datenbank")

# Daten beim Start laden
if 'df_futter' not in st.session_state:
    with st.spinner('Lade Daten aus Dropbox...'):
        st.session_state.df_futter = load_data()

# Editor anzeigen
# Wir nutzen die Spalten aus Ihrer Originaldatei
edited_df = st.data_editor(
    st.session_state.df_futter, 
    num_rows="dynamic", 
    use_container_width=True,
    key="futter_editor_fixed"
)

col1, col2 = st.columns(2)
with col1:
    if st.button("💾 JETZT SPEICHERN", use_container_width=True):
        save_data(edited_df)
        st.session_state.df_futter = edited_df

with col2:
    if st.button("🔄 DATEN NEU LADEN", use_container_width=True):
        st.session_state.df_futter = load_data()
        st.rerun()

st.divider()
st.info("💡 Tipp: Wenn die Tabelle leer erscheint, prüfen Sie in Dropbox, ob die Datei exakt 'futtermittel_datenbank.csv' heißt.")
