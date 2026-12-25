import streamlit as st
import pandas as pd
import io
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Zentraldatenbank", layout="wide")

CLOUD_URL = "https://www.dropbox.com/scl/fi/rtv2ehmjrzsu7w84tq0y9/2hands4paws_datenbank.csv?rlkey=s642f9ecetxprxynevl580tue&st=nzd7i2x3&dl=1"

COLUMNS_CONFIG = {
    "Name": "Name", "Kat": "Kategorie", "Proteinsorte": "Proteinsorte",
    "Zutatenliste": "Zutaten / Inhaltsstoffe", "Alleinfutter?": "Bedarfsgerecht?",
    "Energie (kcal)": "Energie (kcal)", "Protein (g)": "Protein (g)",
    "Fett (g)": "Fett (g)", "Kohlenhydrate (g)": "Kohlenhydrate (g)",
    "Rohfaser (g)": "Rohfaser (g)", "Rohasche (g)": "Rohasche (g)",
    "Feuchtigkeit (g)": "Feuchtigkeit (g)", "Calcium (mg)": "Calcium (mg)",
    "Phosphor (mg)": "Phosphor (mg)", "Magnesium (mg)": "Magnesium (mg)",
    "Natrium (mg)": "Natrium (mg)", "Kalium (mg)": "Kalium (mg)",
    "Eisen (mg)": "Eisen (mg)", "Kupfer (mg)": "Kupfer (mg)",
    "Zink (mg)": "Zink (mg)", "Mangan (mg)": "Mangan (mg)",
    "Jod (µg)": "Jod (µg)", "Selen (µg)": "Selen (µg)",
    "Vit A (IE)": "Vit A (IE)", "Vit D (IE)": "Vit D (IE)",
    "Vit E (mg)": "Vit E (mg)", "Vit K (mg)": "Vit K (mg)",
    "Vit C (mg)": "Vit C (mg)", "Vit B1 (mg)": "Vit B1 (mg)",
    "Vit B2 (mg)": "Vit B2 (mg)", "Vit B6 (mg)": "Vit B6 (mg)",
    "Vit B12 (µg)": "Vit B12 (µg)", "Biotin (µg)": "Biotin (µg)",
    "Folsäure (mg)": "Folsäure (mg)", "Niacin (mg)": "Niacin (mg)",
    "Pantothensäure (mg)": "Pantothen (mg)", "Taurin (mg)": "Taurin (mg)",
    "Linolsäure (g)": "Linolsäure (g)", "Arachidonsäure (g)": "Arachidon (g)",
    "EPA+DHA (mg)": "EPA+DHA (mg)"
}

def clean_dataframe(df):
    """Erzwingt korrekte Datentypen und Spalten"""
    # Fehlende Spalten ergänzen
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            df[col] = False if col == "Alleinfutter?" else (0.0 if col not in ["Name", "Kat", "Proteinsorte", "Zutatenliste"] else "")
    
    # Spalten sortieren
    df = df[list(COLUMNS_CONFIG.keys())]
    
    # Numerische Werte erzwingen (verhindert Crash im Editor)
    num_cols = [c for c in COLUMNS_CONFIG.keys() if c not in ["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?"]]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
    
    df["Alleinfutter?"] = df["Alleinfutter?"].astype(bool)
    return df

# Initialisierung
if 'futter_archiv' not in st.session_state:
    try:
        r = requests.get(CLOUD_URL, timeout=10)
        if r.status_code == 200:
            df = pd.read_csv(io.StringIO(r.text))
            st.session_state.futter_archiv = clean_dataframe(df)
            st.toast("✅ Datenbank synchronisiert")
        else:
            st.session_state.futter_archiv = clean_dataframe(pd.DataFrame(columns=COLUMNS_CONFIG.keys()))
    except:
        st.session_state.futter_archiv = clean_dataframe(pd.DataFrame(columns=COLUMNS_CONFIG.keys()))

st.title("🗄️ Zentraldatenbank (Struktur-Update)")

# Editor mit eindeutigem Key
try:
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        key="editor_safe_v7"
    )
    
    if st.button("💾 Änderungen in Sitzung übernehmen"):
        st.session_state.futter_archiv = clean_dataframe(edited_df)
        st.success("Daten wurden validiert und gespeichert.")
except Exception as e:
    st.error(f"Fehler beim Laden des Editors: {e}")
    if st.button("Datenbank zurücksetzen"):
        st.session_state.futter_archiv = clean_dataframe(pd.DataFrame(columns=COLUMNS_CONFIG.keys()))
        st.rerun()

st.divider()
csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
st.download_button("📥 Als CSV für Dropbox herunterladen", data=csv, file_name="2hands4paws_datenbank.csv", mime="text/csv")
