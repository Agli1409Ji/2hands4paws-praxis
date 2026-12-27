import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION (JETZT ENDGÜLTIG) ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
# Ihr neuer, unbegrenzt gültiger Refresh-Token
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M' 
FILE_PATH = '/futtermittel_datenbank.csv'

# --- 2. DROPBOX LOGIK ---
def get_dropbox_client():
    """Erstellt einen Client, der den Refresh-Token nutzt, um sich immer neue Schlüssel zu holen."""
    return dropbox.Dropbox(
        oauth2_refresh_token=REFRESH_TOKEN,
        app_key=APP_KEY,
        app_secret=APP_SECRET
    )

def load_data():
    try:
        dbx = get_dropbox_client()
        metadata, res = dbx.files_download(FILE_PATH)
        df = pd.read_csv(BytesIO(res.content))
        return df
    except Exception as e:
        # Falls die Datei nicht gefunden wird, erstellen wir die Struktur basierend auf Ihrem Foto
        return pd.DataFrame(columns=["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?", "Energie (kcal)", "Protein (g)", "Fett (g)"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Änderungen wurden dauerhaft in Ihrer Dropbox gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Futtermittel", layout="wide")
st.title("🌾 Futtermittel-Datenbank")
st.markdown("Verwalten Sie Ihre Futterdaten live. Alle Änderungen werden direkt synchronisiert.")

# Daten beim Start laden
if 'df_futter' not in st.session_state:
    with st.spinner('Verbindung zur Dropbox wird hergestellt...'):
        st.session_state.df_futter = load_data()

# Editor
edited_df = st.data_editor(
    st.session_state.df_futter, 
    num_rows="dynamic", 
    use_container_width=True,
    key="futter_editor_vFinal"
)

# Bedienung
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
