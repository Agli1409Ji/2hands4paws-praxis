import streamlit as st
import pandas as pd
import io

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Datenbank", layout="wide")

# Definition der Spalten mit Einheiten (Basis immer 100g)
COLUMNS_WITH_UNITS = {
    "Name": "Name",
    "Kat": "Kategorie",
    "Alleinfutter?": "Bedarfsgerecht (Ja/Nein)",
    "Energie (kcal)": "kcal/100g",
    "Protein": "g/100g (%)",
    "Fett": "g/100g (%)",
    "Rohfaser": "g/100g (%)",
    "Rohasche": "g/100g (%)",
    "Feuchtigkeit": "g/100g (%)",
    "Calcium": "mg/100g",
    "Phosphor": "mg/100g",
    "Magnesium": "mg/100g",
    "Natrium": "mg/100g",
    "Kalium": "mg/100g",
    "Eisen": "mg/100g",
    "Kupfer": "mg/100g",
    "Zink": "mg/100g",
    "Mangan": "mg/100g",
    "Jod": "µg/100g",
    "Selen": "µg/100g",
    "Vit A": "IE/100g",
    "Vit D": "IE/100g",
    "Vit E": "mg/100g",
    "Vit B1": "mg/100g",
    "Vit B12": "µg/100g",
    "Taurin": "mg/100g",
    "Linolsäure": "g/100g",
    "EPA+DHA": "mg/100g"
}

# --- 2. INITIALISIERUNG MIT PRAXISDATEN ---
def get_initial_data():
    # Beispielhaft vorbefüllte Daten
    data = [
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Alleinfutter?": False, "Energie (kcal)": 115, "Protein": 21.0, "Fett": 3.0, "Calcium": 5.0, "Phosphor": 190.0},
        {"Name": "Rinderleber", "Kat": "Innereien", "Alleinfutter?": False, "Protein": 19.0, "Vit A": 50000, "Kupfer": 10.0},
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Alleinfutter?": False, "Jod": 60000.0, "Rohasche": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Alleinfutter?": False, "Calcium": 37000.0},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Alleinfutter?": True, "Energie (kcal)": 370, "Protein": 25.0, "Fett": 13.0, "Calcium": 1100, "Phosphor": 900}
    ]
    df = pd.DataFrame(data)
    # Alle definierten Spalten sicherstellen
    for col in COLUMNS_WITH_UNITS.keys():
        if col not in df.columns:
            df[col] = 0.0 if col != "Alleinfutter?" else False
    return df[list(COLUMNS_WITH_UNITS.keys())]

if 'futter_archiv' not in st.session_state:
    st.session_state.futter_archiv = get_initial_data()

# --- 3. UI STRUKTUR ---
st.title("🗄️ Futtermittel-Zentralarchiv")
st.warning("ℹ️ Alle Nährwerte müssen pro **100g Frischsubstanz** eingegeben werden. Achten Sie auf mg, µg und IE laut Spaltenkopf.")

tab_edit, tab_backup = st.tabs(["📝 Archiv verwalten", "💾 Sicherung & Import"])

# --- TAB 1: ARCHIV VERWALTEN ---
with tab_edit:
    st.subheader("Praxis-Datenbestand bearbeiten")
    
    # Konfiguration der Spalten für den Editor
    column_config = {
        "Alleinfutter?": st.column_config.CheckboxColumn("Alleinfutter?", help="Markieren, wenn dieses Futter bedarfsdeckend ist"),
        "Kat": st.column_config.SelectboxColumn("Kategorie", options=["Fleisch", "Innereien", "Gemüse", "KH", "Zusatz", "Diätfutter", "Öl"])
    }
    
    # Der Editor
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        column_config=column_config,
        key="main_editor_v3"
    )
    
    if st.button("💾 Änderungen für diese Sitzung übernehmen"):
        st.session_state.futter_archiv = edited_df
        st.success("Daten wurden im Programmspeicher aktualisiert!")

# --- TAB 2: BACKUP & IMPORT ---
with tab_backup:
    st.subheader("Dauerhafte Datensicherung")
    st.info("Da Web-Apps beim Schließen den Speicher leeren können, laden Sie Ihre Datenbank regelmäßig als CSV herunter.")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.write("### 📤 Backup erstellen")
        csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Datenbank als CSV herunterladen",
            data=csv,
            file_name="2hands4paws_datenbank.csv",
            mime="text/csv",
        )
    
    with c2:
        st.write("### 📥 Backup einspielen")
        uploaded_file = st.file_uploader("Laden Sie Ihre zuvor gespeicherte CSV-Datei hoch", type="csv")
        if uploaded_file is not None:
            try:
                new_df = pd.read_csv(uploaded_file)
                if st.button("Daten jetzt importieren"):
                    st.session_state.futter_archiv = new_df
                    st.success("Daten erfolgreich aus Datei geladen!")
                    st.rerun()
            except Exception as e:
                st.error(f"Fehler beim Laden: {e}")
