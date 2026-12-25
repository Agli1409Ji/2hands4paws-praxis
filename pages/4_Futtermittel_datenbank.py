import streamlit as st
import pandas as pd
import io
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Zentraldatenbank", layout="wide")

# Ihr Dropbox Link mit ?dl=1 für den Direkt-Download
CLOUD_URL = "https://www.dropbox.com/scl/fi/rtv2ehmjrzsu7w84tq0y9/2hands4paws_datenbank.csv?rlkey=s642f9ecetxprxynevl580tue&st=nzd7i2x3&dl=1"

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

# --- 2. INITIALISIERUNG DER STANDARD-DATEN (BACKUP) ---
def get_full_initial_data():
    data = [
        # Fleisch & Innereien
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Energie (kcal)": 115, "Protein (g)": 21.0, "Fett (g)": 3.0, "Eisen (mg)": 2.5, "Zink (mg)": 4.0},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Energie (kcal)": 240, "Protein (g)": 17.0, "Fett (g)": 20.0},
        {"Name": "Rinderherz", "Kat": "Innereien", "Energie (kcal)": 110, "Protein (g)": 16.0, "Fett (g)": 5.0, "Taurin (mg)": 150},
        {"Name": "Rinderleber", "Kat": "Innereien", "Energie (kcal)": 135, "Protein (g)": 19.0, "Fett (g)": 4.0, "Vit A (IE)": 50000, "Kupfer (mg)": 10.0, "Vit C (mg)": 25.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 23.0, "Fett (g)": 1.5},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein (g)": 21.0, "Fett (g)": 2.5},
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod (µg)": 60000, "Rohasche (g)": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium (mg)": 37000},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 370, "Protein (g)": 25.0, "Fett (g)": 13.0, "Calcium (mg)": 1100, "Phosphor (mg)": 900}
    ]
    df = pd.DataFrame(data)
    for col in COLUMNS_CONFIG.keys():
        if col not in df.columns:
            df[col] = 0.0 if col != "Alleinfutter?" else False
    return df[list(COLUMNS_CONFIG.keys())]

# --- 3. AUTOMATISCHES LADEN AUS DER CLOUD BEIM START ---
if 'futter_archiv' not in st.session_state:
    try:
        response = requests.get(CLOUD_URL)
        if response.status_code == 200:
            csv_data = io.StringIO(response.text)
            st.session_state.futter_archiv = pd.read_csv(csv_data)
            st.toast("✅ Cloud-Datenbank erfolgreich geladen!", icon="☁️")
        else:
            st.session_state.futter_archiv = get_full_initial_data()
            st.toast("⚠️ Cloud nicht erreichbar. Standard-Daten geladen.", icon="📡")
    except Exception as e:
        st.session_state.futter_archiv = get_full_initial_data()
        st.toast(f"❌ Fehler beim Cloud-Sync: {e}", icon="🚫")

# --- 4. UI STRUKTUR ---
st.title("🗄️ Zentraldatenbank & Cloud-Synchronisation")
st.markdown("---")

tab_manage, tab_sync = st.tabs(["📝 Archiv bearbeiten", "🔄 Sicherung & Manueller Import"])

with tab_manage:
    st.subheader("Praxis-Datenbestand")
    st.info("Alle Nährstoffangaben beziehen sich auf **100g Frischsubstanz**. Änderungen werden für die aktuelle Sitzung übernommen.")
    
    # Der Editor
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Alleinfutter?": st.column_config.CheckboxColumn("Alleinfutter?", help="Markieren, wenn das Futter bedarfsdeckend ist"),
            "Kat": st.column_config.SelectboxColumn("Kategorie", options=["Fleisch", "Innereien", "Gemüse", "KH", "Zusatz", "Diätfutter", "Öl"])
        },
        key="main_editor_final"
    )
    
    if st.button("💾 Änderungen für Sitzung bestätigen"):
        st.session_state.futter_archiv = edited_df
        st.success("Die Daten wurden im Programmspeicher aktualisiert!")

with tab_sync:
    st.subheader("Datensicherung")
    st.write("Um Ihre Änderungen dauerhaft in der Cloud zu speichern:")
    st.markdown("""
    1. Klicken Sie unten auf **Download Archiv als CSV**.
    2. Laden Sie diese Datei in Ihre **Dropbox** hoch (die alte Datei überschreiben).
    3. Beim nächsten Start der App sind Ihre neuen Daten automatisch überall verfügbar.
    """)
    
    csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Archiv als CSV",
        data=csv,
        file_name="2hands4paws_datenbank.csv",
        mime="text/csv",
    )
    
    st.divider()
    st.subheader("Manueller CSV-Upload")
    uploaded_file = st.file_uploader("Falls Sie eine CSV-Datei lokal vorliegen haben:", type="csv")
    if uploaded_file:
        new_df = pd.read_csv(uploaded_file)
        if st.button("Daten aus Datei übernehmen"):
            st.session_state.futter_archiv = new_df
            st.success("Daten aus lokaler Datei geladen!")
