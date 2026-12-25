import streamlit as st
import pandas as pd
import io
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Zentraldatenbank", layout="wide")

# Ihr Dropbox Link bleibt implementiert
CLOUD_URL = "https://www.dropbox.com/scl/fi/rtv2ehmjrzsu7w84tq0y9/2hands4paws_datenbank.csv?rlkey=s642f9ecetxprxynevl580tue&st=nzd7i2x3&dl=1"

# Strukturierte Spaltenkonfiguration (Basis 100g)
COLUMNS_CONFIG = {
    "Name": "Produktname",
    "Kat": "Kategorie",
    "Proteinsorte": "Proteinsorte",
    "Zutatenliste": "Inhaltsstoffe / Zutaten",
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

# --- 2. INITIALISIERUNG MIT EXPERTEN-DATEN ---
def get_full_initial_data():
    data = [
        {"Name": "Ziegen-Muskelfleisch", "Kat": "Fleisch", "Proteinsorte": "Ziege", "Zutatenliste": "100% Ziege", "Energie (kcal)": 110, "Protein (g)": 20.0, "Fett (g)": 4.0},
        {"Name": "Insekten-Protein (Hermetia)", "Kat": "Zusatz", "Proteinsorte": "Insekt", "Zutatenliste": "Hermetia illucens Larven", "Protein (g)": 45.0, "Fett (g)": 10.0},
        {"Name": "Pferdeleber", "Kat": "Innereien", "Proteinsorte": "Pferd", "Vit A (IE)": 45000, "Kupfer (mg)": 8.0},
        {"Name": "Royal Canin Hypoallergenic", "Kat": "Diätfutter", "Alleinfutter?": True, "Proteinsorte": "Hydrolysiert", "Energie (kcal)": 380, "Protein (g)": 21.0}
    ]
    df = pd.DataFrame(data)
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            df[col] = 0.0 if col not in ["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?"] else ""
            if col == "Alleinfutter?": df[col] = False
    return df[list(COLUMNS_CONFIG.keys())]

# --- 3. CLOUD-SYNC ---
if 'futter_archiv' not in st.session_state:
    try:
        response = requests.get(CLOUD_URL)
        if response.status_code == 200:
            csv_data = io.StringIO(response.text)
            st.session_state.futter_archiv = pd.read_csv(csv_data)
            st.toast("✅ Cloud-Datenbank geladen!", icon="☁️")
        else:
            st.session_state.futter_archiv = get_full_initial_data()
    except:
        st.session_state.futter_archiv = get_full_initial_data()

# --- 4. UI ---
st.title("🗄️ Zentraldatenbank (Allergie-Fokus)")
st.info("Nutzen Sie die Spalten 'Proteinsorte' und 'Zutatenliste' für Allergiker-Profile.")

# Konfiguration der Spalten für den Editor
column_config = {
    "Proteinsorte": st.column_config.SelectboxColumn("Proteinsorte", options=["Rind", "Huhn", "Pferd", "Ziege", "Lamm", "Wild", "Ente", "Insekt", "Fisch", "Hydrolysiert", "Vegetarisch"]),
    "Alleinfutter?": st.column_config.CheckboxColumn("Bedarfsgerecht?")
}

edited_df = st.data_editor(
    st.session_state.futter_archiv,
    num_rows="dynamic",
    use_container_width=True,
    column_config=column_config,
    key="editor_allergy_v1"
)

if st.button("💾 Änderungen für Sitzung speichern"):
    st.session_state.futter_archiv = edited_df
    st.success("Daten aktualisiert!")

csv = edited_df.to_csv(index=False).encode('utf-8')
st.download_button("📥 Datenbank als CSV sichern (für Dropbox-Upload)", csv, "2hands4paws_datenbank.csv", "text/csv")
