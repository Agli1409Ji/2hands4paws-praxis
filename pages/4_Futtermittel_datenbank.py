import streamlit as st
import pandas as pd
import io
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Zentraldatenbank", layout="wide")

# Ihr Dropbox Link bleibt implementiert
CLOUD_URL = "https://www.dropbox.com/scl/fi/rtv2ehmjrzsu7w84tq0y9/2hands4paws_datenbank.csv?rlkey=s642f9ecetxprxynevl580tue&st=nzd7i2x3&dl=1"

# Definierte Spaltenstruktur (Basis 100g)
COLUMNS_CONFIG = {
    "Name": "Name",
    "Kat": "Kategorie",
    "Proteinsorte": "Proteinsorte",
    "Zutatenliste": "Zutaten / Inhaltsstoffe",
    "Alleinfutter?": "Bedarfsgerecht?",
    "Energie (kcal)": "Energie (kcal)",
    "Protein (g)": "Protein (g)",
    "Fett (g)": "Fett (g)",
    "Rohfaser (g)": "Rohfaser (g)",
    "Rohasche (g)": "Rohasche (g)",
    "Feuchtigkeit (g)": "Feuchtigkeit (g)",
    "NfE (g)": "NfE (g)",
    "Calcium (mg)": "Calcium (mg)",
    "Phosphor (mg)": "Phosphor (mg)",
    "Magnesium (mg)": "Magnesium (mg)",
    "Natrium (mg)": "Natrium (mg)",
    "Kalium (mg)": "Kalium (mg)",
    "Eisen (mg)": "Eisen (mg)",
    "Kupfer (mg)": "Kupfer (mg)",
    "Zink (mg)": "Zink (mg)",
    "Mangan (mg)": "Mangan (mg)",
    "Jod (µg)": "Jod (µg)",
    "Selen (µg)": "Selen (µg)",
    "Vit A (IE)": "Vit A (IE)",
    "Vit D (IE)": "Vit D (IE)",
    "Vit E (mg)": "Vit E (mg)",
    "Vit K (mg)": "Vit K (mg)",
    "Vit C (mg)": "Vit C (mg)",
    "Vit B1 (mg)": "Vit B1 (mg)",
    "Vit B2 (mg)": "Vit B2 (mg)",
    "Vit B6 (mg)": "Vit B6 (mg)",
    "Vit B12 (µg)": "Vit B12 (µg)",
    "Biotin (µg)": "Biotin (µg)",
    "Folsäure (mg)": "Folsäure (mg)",
    "Niacin (mg)": "Niacin (mg)",
    "Pantothensäure (mg)": "Pantothen (mg)",
    "Taurin (mg)": "Taurin (mg)",
    "Linolsäure (g)": "Linolsäure (g)",
    "Arachidonsäure (g)": "Arachidon (g)",
    "EPA+DHA (mg)": "EPA+DHA (mg)"
}

# --- 2. HILFSFUNKTION: STRUKTUR SICHERSTELLEN ---
def ensure_structure(df):
    """Stellt sicher, dass alle definierten Spalten existieren (auch Proteinsorte & Zutaten)"""
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            if col == "Alleinfutter?":
                df[col] = False
            elif col in ["Name", "Kat", "Proteinsorte", "Zutatenliste"]:
                df[col] = ""
            else:
                df[col] = 0.0
    return df[list(COLUMNS_CONFIG.keys())]

# --- 3. INITIALISIERUNG MIT CLOUD-SYNC ---
if 'futter_archiv' not in st.session_state:
    try:
        response = requests.get(CLOUD_URL)
        if response.status_code == 200:
            csv_data = io.StringIO(response.text)
            df_cloud = pd.read_csv(csv_data)
            st.session_state.futter_archiv = ensure_structure(df_cloud)
            st.toast("✅ Cloud-Daten geladen & Struktur aktualisiert!", icon="☁️")
        else:
            st.error("Cloud-Verbindung fehlgeschlagen.")
            st.session_state.futter_archiv = pd.DataFrame(columns=COLUMNS_CONFIG.keys())
    except:
        st.session_state.futter_archiv = pd.DataFrame(columns=COLUMNS_CONFIG.keys())

# --- 4. UI ---
st.title("🗄️ Zentraldatenbank (Struktur-Fix)")
st.info("Falls Proteinsorte/Zutatenliste fehlten, wurden sie jetzt automatisch hinzugefügt.")

# Konfiguration des Editors
column_config = {
    "Proteinsorte": st.column_config.SelectboxColumn("Proteinsorte", options=["Rind", "Huhn", "Pferd", "Ziege", "Lamm", "Wild", "Ente", "Insekt", "Fisch", "Hydrolysiert", "Vegetarisch"]),
    "Alleinfutter?": st.column_config.CheckboxColumn("Bedarfsgerecht?"),
    "Zutatenliste": st.column_config.TextColumn("Inhaltsstoffe / Zutaten", width="large")
}

edited_df = st.data_editor(
    st.session_state.futter_archiv,
    num_rows="dynamic",
    use_container_width=True,
    column_config=column_config,
    key="editor_fix_v4"
)

if st.button("💾 Änderungen bestätigen"):
    st.session_state.futter_archiv = edited_df
    st.success("Die neuen Daten (inkl. Allergie-Felder) wurden übernommen!")

# DOWNLOAD-BEREICH (Um die Cloud-Datei zu aktualisieren)
st.divider()
csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Aktuellen Stand als CSV herunterladen (Für Cloud-Update)",
    data=csv,
    file_name="2hands4paws_datenbank_NEU.csv",
    mime="text/csv"
)
