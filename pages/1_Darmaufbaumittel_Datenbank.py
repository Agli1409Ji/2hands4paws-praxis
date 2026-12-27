import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M' 

# Korrigierter Dateiname laut Ihrem Foto:
FILE_PATH_DARM = '/darmsanierung_datenbank.csv' 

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
        return df
    except Exception as e:
        # Falls die Datei nicht gefunden wird, erstellen wir die Struktur aus Ihrem Foto
        return pd.DataFrame(columns=["Kategorie", "Hersteller", "Produktname", "Inhaltsstoffe", "Standarddosierung", "Anmerkungen"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH_DARM, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Darmsanierung-Datenbank wurde erfolgreich gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Darmsanierung", layout="wide")
st.title("🦠 Darmsanierung-Datenbank")
st.markdown("Verwalten Sie hier Ihre Präparate für den Darmflora-Aufbau.")

# Daten laden
if 'df_darm' not in st.session_state:
    with st.spinner('Lade Daten aus Dropbox...'):
        st.session_state.df_darm = load_data()

# Editor
edited_df = st.data_editor(
    st.session_state.df_darm, 
    num_rows="dynamic", 
    use_container_width=True,
    key="darm_editor_v2"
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
st.caption(f"Verbunden mit Datei: {FILE_PATH_DARM}")
