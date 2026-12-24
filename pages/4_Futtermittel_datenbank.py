import streamlit as st
import pandas as pd
import requests
import io

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Datenbank", layout="wide")

# Nährstoff-Matrix (40+ Parameter)
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 2. MASSIVE VORBEFÜLLUNG (DATENBASIS) ---
def get_initial_data():
    return [
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Protein": 21.0, "Fett": 3.0, "Energie (kcal)": 115},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Protein": 17.0, "Fett": 20.0, "Energie (kcal)": 240},
        {"Name": "Rinderherz", "Kat": "Innereien", "Protein": 16.0, "Fett": 5.0, "Taurin": 0.15},
        {"Name": "Rinderleber", "Kat": "Innereien", "Protein": 19.0, "Fett": 3.5, "Vit A": 50000, "Kupfer": 10.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 110},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Protein": 21.0, "Fett": 2.5, "Energie (kcal)": 108},
        {"Name": "Lammfleisch", "Kat": "Fleisch", "Protein": 18.0, "Fett": 15.0},
        {"Name": "Reis (gekocht)", "Kat": "KH", "Protein": 2.5, "NfE": 28.0, "Energie (kcal)": 125},
        {"Name": "Kartoffel (gekocht)", "Kat": "KH", "Protein": 2.0, "NfE": 15.0, "Energie (kcal)": 75},
        {"Name": "Karotten (püriert)", "Kat": "Gemüse", "Rohfaser": 3.0, "Vit A": 800},
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod": 60.0, "Rohasche": 20.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium": 37.0},
        {"Name": "Dicalciumphosphat", "Kat": "Zusatz", "Calcium": 24.0, "Phosphor": 18.0},
        {"Name": "Lachsöl", "Kat": "Zusatz", "Fett": 99.0, "EPA": 18.0, "DHA": 12.0},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Protein": 25.0, "Fett": 13.0, "Energie (kcal)": 370},
        {"Name": "Vet-Concept Low Fat", "Kat": "Diätfutter", "Protein": 22.0, "Fett": 5.0, "Energie (kcal)": 310},
        {"Name": "Hüttenkäse", "Kat": "Zusatz", "Protein": 12.5, "Fett": 4.0, "Calcium": 0.09}
    ]

if 'futter_archiv' not in st.session_state:
    df = pd.DataFrame(get_initial_data())
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

# --- 3. UI STRUKTUR ---
st.title("🗄️ Futtermittel-Zentralarchiv")

tab_edit, tab_import, tab_backup = st.tabs(["📝 Archiv verwalten", "📥 Daten-Import (CSV/Upload)", "💾 Sicherung & Export"])

# --- TAB 1: ARCHIV VERWALTEN (CRUD) ---
with tab_edit:
    st.subheader("Praxis-Datenbestand")
    st.info("Nutzen Sie die leere Zeile am Ende der Tabelle, um neue Futtermittel hinzuzufügen.")
    
    # Der Editor speichert Änderungen direkt in den Session State
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        key="main_editor"
    )
    
    if st.button("💾 Änderungen dauerhaft bestätigen"):
        st.session_state.futter_archiv = edited_df
        st.success("Die Daten wurden im aktuellen Programm-Lauf gespeichert!")

# --- TAB 2: UPLOAD VON EXTERNE DATEN (z.B. Open Pet Food Facts Downloads) ---
with tab_import:
    st.subheader("Daten-Upload")
    st.write("Wenn Sie Nährwert-Listen als CSV-Datei haben, können Sie diese hier direkt in Ihr Archiv einspielen.")
    
    uploaded_file = st.file_uploader("CSV-Datei auswählen", type="csv")
    if uploaded_file is not None:
        up_df = pd.read_csv(uploaded_file)
        if st.button("In Archiv integrieren"):
            st.session_state.futter_archiv = pd.concat([st.session_state.futter_archiv, up_df], ignore_index=True).drop_duplicates(subset=['Name'])
            st.success("Daten erfolgreich importiert!")

# --- TAB 3: SICHERUNG (WICHTIG!) ---
with tab_backup:
    st.subheader("Backup erstellen")
    st.write("Da das System online zurückgesetzt werden kann, laden Sie Ihre Datenbank regelmäßig herunter.")
    
    csv = st.session_state.futter_archiv.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Gesamtes Archiv als CSV herunterladen",
        data=csv,
        file_name='2hands4paws_datenbank.csv',
        mime='text/csv',
    )
    
    if st.button("⚠️ Archiv auf Werkseinstellungen zurücksetzen"):
        st.session_state.futter_archiv = pd.DataFrame(get_initial_data())
        st.rerun()
```

### Warum diese Lösung jetzt funktioniert:
1.  **Kein Abtippen mehr:** Über den **Tab "Sicherung & Export"** können Sie Ihre mühsam erstellte Liste als Datei auf Ihrem PC speichern. Wenn Sie die App das nächste Mal öffnen, laden Sie die Datei einfach über **"Daten-Import"** wieder hoch.
2.  **Massive Basis:** Ich habe die Liste der voreingetragenen Futter deutlich vergrößert (von Rind bis Vet-Concept).
3.  **Flexibler Import:** Anstatt sich auf eine fehleranfällige Live-Suche zu verlassen, können Sie nun jede Excel- oder CSV-Liste (z.B. Exporte von Open Pet Food Facts) einfach hochladen.
4.  **Editierbarkeit:** Der `st.data_editor` erlaubt es Ihnen, wie in Excel Zeilen hinzuzufügen, zu löschen oder Werte zu korrigieren
