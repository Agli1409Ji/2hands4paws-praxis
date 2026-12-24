import streamlit as st
import pandas as pd
import io

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Datenbank", layout="wide")

# Nährstoff-Matrix (Alle 40+ Parameter)
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 2. MASSIVE VORBEFÜLLUNG (VOREINGESTELLTE DATEN) ---
def get_initial_data():
    return [
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Protein": 21.0, "Fett": 3.0, "Energie (kcal)": 115},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Protein": 17.0, "Fett": 20.0, "Energie (kcal)": 240},
        {"Name": "Rinderleber", "Kat": "Innereien", "Protein": 19.0, "Fett": 3.5, "Vit A": 50000, "Kupfer": 10.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 110},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Protein": 21.0, "Fett": 2.5, "Energie (kcal)": 108},
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod": 60.0, "Rohasche": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium": 37.0},
        {"Name": "Lachsöl", "Kat": "Zusatz", "Fett": 99.0, "EPA": 18.0, "DHA": 12.0},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Protein": 25.0, "Fett": 13.0, "Energie (kcal)": 370},
        {"Name": "Vet-Concept Low Fat", "Kat": "Diätfutter", "Protein": 22.0, "Fett": 5.0, "Energie (kcal)": 310}
    ]

# Datenbank im Session State initialisieren
if 'futter_archiv' not in st.session_state:
    df = pd.DataFrame(get_initial_data())
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

# --- 3. UI STRUKTUR ---
st.title("🗄️ Futtermittel-Zentralarchiv")
st.info("Hier verwalten Sie Ihren Praxis-Bestand. Änderungen müssen am Ende mit 'Bestätigen' gespeichert werden.")

tab_edit, tab_import, tab_backup = st.tabs(["📝 Archiv verwalten", "📥 CSV/Excel Import", "💾 Sicherung & Export"])

# --- TAB 1: ARCHIV VERWALTEN (CRUD) ---
with tab_edit:
    st.subheader("Praxis-Datenbestand bearbeiten")
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        key="main_editor_v2"
    )
    
    if st.button("💾 Änderungen für diese Session bestätigen"):
        st.session_state.futter_archiv = edited_df
        st.success("Änderungen wurden übernommen!")

# --- TAB 2: IMPORT VON EXTERNEN DATEIEN (z.B. Open Pet Food Facts) ---
with tab_import:
    st.subheader("Daten aus CSV-Dateien importieren")
    st.write("Laden Sie hier eine Liste hoch, um sie massenweise in Ihr Archiv zu übernehmen.")
    uploaded_file = st.file_uploader("CSV-Datei wählen", type="csv")
    
    if uploaded_file is not None:
        try:
            imported_df = pd.read_csv(uploaded_file)
            if st.button("📥 Importierte Daten an Archiv anhängen"):
                st.session_state.futter_archiv = pd.concat([st.session_state.futter_archiv, imported_df], ignore_index=True)
                st.success("Daten erfolgreich importiert!")
        except Exception as e:
            st.error(f"Fehler beim Lesen der Datei: {e}")

# --- TAB 3: SICHERUNG & EXPORT ---
with tab_backup:
    st.subheader("Datenbank dauerhaft sichern")
    st.write("Da Online-Apps Daten beim Schließen vergessen können, laden Sie Ihre Datenbank hier als Backup herunter.")
    
    csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Gesamte Datenbank als CSV herunterladen",
        data=csv,
        file_name="2Hands4Paws_Futtermittel.csv",
        mime="text/csv",
    )
    st.write("---")
    st.warning("Tipp: Laden Sie die Datei vor dem Schließen herunter und beim nächsten Start im Tab 'Import' wieder hoch.")

# ENDE DES CODES
