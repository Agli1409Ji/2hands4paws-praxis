import streamlit as st
import pandas as pd
import io
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Zentraldatenbank", layout="wide")

# Umfassende Konfiguration der Einheiten (Basis 100g Frischsubstanz)
COLUMNS_CONFIG = {
    "Name": "Name",
    "Kat": "Kategorie",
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
    "Chlorid (mg)": "Chlorid (mg)",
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
    "Cholin (mg)": "Cholin (mg)",
    "Taurin (mg)": "Taurin (mg)",
    "Arginin (g)": "Arginin (g)",
    "Lysin (g)": "Lysin (g)",
    "Linolsäure (g)": "Linolsäure (g)",
    "Arachidonsäure (g)": "Arachidon (g)",
    "EPA+DHA (mg)": "EPA+DHA (mg)"
}

# --- 2. INITIALISIERUNG MIT MAXIMALEM DATENBESTAND ---
def get_full_initial_data():
    data = [
        # Fleisch & Innereien
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Energie (kcal)": 115, "Protein (g)": 21.0, "Fett (g)": 3.0, "Eisen (mg)": 2.5, "Zink (mg)": 4.0},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Energie (kcal)": 240, "Protein (g)": 17.0, "Fett (g)": 20.0},
        {"Name": "Rinderherz", "Kat": "Innereien", "Energie (kcal)": 110, "Protein (g)": 16.0, "Fett (g)": 5.0, "Taurin (mg)": 150},
        {"Name": "Rinderleber", "Kat": "Innereien", "Energie (kcal)": 135, "Protein (g)": 19.0, "Fett (g)": 4.0, "Vit A (IE)": 50000, "Kupfer (mg)": 10.0, "Vit C (mg)": 25.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 23.0, "Fett (g)": 1.5, "Magnesium (mg)": 28},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 21.0, "Fett (g)": 2.5, "Eisen (mg)": 4.5},
        {"Name": "Lammfleisch", "Kat": "Fleisch", "Energie (kcal)": 200, "Protein (g)": 18.0, "Fett (g)": 14.0},
        {"Name": "Pansen (grün)", "Kat": "Fleisch", "Energie (kcal)": 105, "Protein (g)": 14.0, "Fett (g)": 5.0, "Calcium (mg)": 120, "Phosphor (mg)": 90},
        
        # Kohlenhydrate & Gemüse
        {"Name": "Reis (gekocht)", "Kat": "KH", "Energie (kcal)": 120, "Protein (g)": 2.5, "NfE (g)": 26.0},
        {"Name": "Kartoffel (gekocht)", "Kat": "KH", "Energie (kcal)": 75, "Protein (g)": 2.0, "NfE (g)": 15.0, "Vit C (mg)": 15.0},
        {"Name": "Karotten (püriert)", "Kat": "Gemüse", "Energie (kcal)": 30, "Rohfaser (g)": 3.0, "Vit A (IE)": 800, "Vit C (mg)": 5.0},
        {"Name": "Zucchini", "Kat": "Gemüse", "Energie (kcal)": 20, "Rohfaser (g)": 1.0},
        
        # Zusätze & Öle
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod (µg)": 60000, "Rohasche (g)": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium (mg)": 37000},
        {"Name": "Dicalciumphosphat", "Kat": "Zusatz", "Calcium (mg)": 24000, "Phosphor (mg)": 18000},
        {"Name": "Lachsöl", "Kat": "Öl", "Fett (g)": 99.0, "EPA+DHA (mg)": 30000, "Vit E (mg)": 20},
        {"Name": "Leinöl", "Kat": "Öl", "Fett (g)": 99.0, "Linolsäure (g)": 15.0},
        
        # Fertigfutter & Diäten
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 370, "Protein (g)": 25.0, "Fett (g)": 13.0, "Calcium (mg)": 1100, "Phosphor (mg)": 900},
        {"Name": "Vet-Concept Low Fat", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 315, "Protein (g)": 22.0, "Fett (g)": 5.2}
    ]
    df = pd.DataFrame(data)
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            df[col] = 0.0 if col != "Alleinfutter?" else False
    return df[list(COLUMNS_CONFIG.keys())]

if 'futter_archiv' not in st.session_state:
    st.session_state.futter_archiv = get_full_initial_data()

# --- 3. UI STRUKTUR ---
st.title("🗄️ Futtermittel-Archiv & Cloud-Sync")
st.info("Alle Nährwerte beziehen sich auf **100g Frischsubstanz**. Vitamin C (mg) wurde hinzugefügt.")

tab_manage, tab_sync = st.tabs(["📝 Archiv bearbeiten", "🔄 Cloud-Sync & Import"])

with tab_manage:
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Alleinfutter?": st.column_config.CheckboxColumn("Bedarfsgerecht?", help="Markieren, wenn das Futter bereits bedarfsdeckend ist"),
            "Kat": st.column_config.SelectboxColumn("Kategorie", options=["Fleisch", "Innereien", "Gemüse", "KH", "Zusatz", "Diätfutter", "Öl"])
        },
        key="main_editor_v4"
    )
    if st.button("💾 Änderungen für diese Sitzung übernehmen"):
        st.session_state.futter_archiv = edited_df
        st.success("Daten wurden im Programmspeicher aktualisiert!")

with tab_sync:
    st.subheader("📤 Backup & Datentransfer")
    csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Aktuelle Datenbank als CSV herunterladen", csv, "futter_datenbank.csv", "text/csv")
    
    st.divider()
    st.subheader("📥 Daten wiederherstellen / Cloud-Import")
    up_file = st.file_uploader("CSV-Datei hochladen", type="csv")
    if up_file:
        new_df = pd.read_csv(up_file)
        if st.button("Daten aus Datei übernehmen"):
            st.session_state.futter_archiv = new_df
            st.success("Datenbank erfolgreich überschrieben!")
