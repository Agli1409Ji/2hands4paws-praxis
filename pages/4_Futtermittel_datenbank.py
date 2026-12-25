import streamlit as st
import pandas as pd
import io

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Datenbank", layout="wide")

# Umfassende Liste mit Einheiten (Basis: 100g Frischsubstanz)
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

# --- 2. INITIALISIERUNG MIT ALLEN DATEN ---
def get_full_initial_data():
    data = [
        # Fleisch & Innereien
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Energie (kcal)": 115, "Protein (g)": 21.0, "Fett (g)": 3.0, "Eisen (mg)": 2.5, "Zink (mg)": 4.0},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Energie (kcal)": 240, "Protein (g)": 17.0, "Fett (g)": 20.0},
        {"Name": "Rinderherz", "Kat": "Innereien", "Energie (kcal)": 110, "Protein (g)": 16.0, "Fett (g)": 5.0, "Taurin (mg)": 150},
        {"Name": "Rinderleber", "Kat": "Innereien", "Energie (kcal)": 135, "Protein (g)": 19.0, "Fett (g)": 4.0, "Vit A (IE)": 50000, "Kupfer (mg)": 10.0, "Folsäure (mg)": 0.6},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 23.0, "Fett (g)": 1.5},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 21.0, "Fett (g)": 2.5},
        {"Name": "Lammfleisch", "Kat": "Fleisch", "Energie (kcal)": 200, "Protein (g)": 18.0, "Fett (g)": 14.0},
        
        # Kohlenhydrate & Gemüse
        {"Name": "Reis (gekocht)", "Kat": "KH", "Energie (kcal)": 120, "Protein (g)": 2.5, "NfE (g)": 26.0},
        {"Name": "Kartoffel (gekocht)", "Kat": "KH", "Energie (kcal)": 75, "Protein (g)": 2.0, "NfE (g)": 15.0},
        {"Name": "Karotten (püriert)", "Kat": "Gemüse", "Energie (kcal)": 30, "Rohfaser (g)": 3.0, "Vit A (IE)": 800},
        {"Name": "Zucchini", "Kat": "Gemüse", "Energie (kcal)": 20, "Rohfaser (g)": 1.0},
        
        # Zusätze
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod (µg)": 60000, "Rohasche (g)": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium (mg)": 37000},
        {"Name": "Dicalciumphosphat", "Kat": "Zusatz", "Calcium (mg)": 24000, "Phosphor (mg)": 18000},
        {"Name": "Lachsöl", "Kat": "Öl", "Fett (g)": 99.0, "EPA+DHA (mg)": 30000},
        
        # Fertigfutter & Diäten
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 370, "Protein (g)": 25.0, "Fett (g)": 13.0, "Calcium (mg)": 1100, "Phosphor (mg)": 900},
        {"Name": "Vet-Concept Low Fat", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 310, "Protein (g)": 22.0, "Fett (g)": 5.0}
    ]
    df = pd.DataFrame(data)
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            df[col] = 0.0 if col != "Alleinfutter?" else False
    return df[list(COLUMNS_CONFIG.keys())]

if 'futter_archiv' not in st.session_state:
    st.session_state.futter_archiv = get_full_initial_data()

# --- 3. UI ---
st.title("🗄️ Futtermittel-Zentralarchiv")
st.info("💡 Alle Eingaben beziehen sich auf **100g Frischsubstanz**. Bitte beachten Sie die Einheiten (mg, µg, IE) in den Spalten.")

tab_edit, tab_backup = st.tabs(["📝 Archiv verwalten", "💾 Sicherung & Import"])

with tab_edit:
    column_config = {
        "Alleinfutter?": st.column_config.CheckboxColumn("Alleinfutter?", help="Markieren, wenn das Futter bedarfsdeckend ist"),
        "Kat": st.column_config.SelectboxColumn("Kategorie", options=["Fleisch", "Innereien", "Gemüse", "KH", "Zusatz", "Diätfutter", "Öl"])
    }
    
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        column_config=column_config,
        key="editor_v4"
    )
    
    if st.button("💾 Änderungen für diese Session übernehmen"):
        st.session_state.futter_archiv = edited_df
        st.success("Datenbank im Speicher aktualisiert!")

with tab_backup:
    st.subheader("Dauerhafte Sicherung")
    csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Datenbank als CSV herunterladen", csv, "futtermittel_backup.csv", "text/csv")
    
    st.divider()
    uploaded_file = st.file_uploader("📤 Backup oder externe CSV hochladen", type="csv")
    if uploaded_file:
        st.session_state.futter_archiv = pd.read_csv(uploaded_file)
        st.success("Daten erfolgreich geladen!")
