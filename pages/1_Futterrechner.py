import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futterrechner", layout="wide")

# API Konfiguration
USDA_KEY = "MmdkncJwdfrgkzBtT6WTcRpp9zGBHtKqw7pdkzPd"

# --- NÄHRSTOFF-MATRIX (40+ PARAMETER) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "Omega-3 (EPA/DHA)"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- KRANKHEITS-GRENZWERTE ---
DISEASES = {
    "CNE (Niere)": {"Phosphor": "Niedrig", "Protein": "Moderat", "Natrium": "Niedrig"},
    "EPI (Pankreas-Insuffizienz)": {"Fett": "Moderat", "Rohfaser": "Sehr Niedrig"},
    "Pankreatitis": {"Fett": "Niedrig", "Rohfaser": "Niedrig"},
    "IGOR / Gastritis": {"Fett": "Niedrig", "Protein": "Leicht verdaulich"},
    "Herzerkrankung": {"Natrium": "Niedrig", "Taurin": "Hoch"},
    "Lebererkrankung": {"Kupfer": "Niedrig", "Protein": "Angepasst"},
    "Diabetes": {"NfE": "Niedrig", "Rohfaser": "Hoch"}
}

# --- INITIALISIERUNG DATENBANK ---
if 'futter_db' not in st.session_state:
    # Start-Daten (Beispiele)
    init_df = pd.DataFrame([
        {"Name": "Hühnerbrust (roh)", "Kategorie": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 110, "Calcium": 0.01, "Phosphor": 0.2},
        {"Name": "Royal Canin Gastro Intestinal", "Kategorie": "Fertigfutter", "Energie (kcal)": 370, "Fett": 13.0, "Protein": 25.0, "Rohfaser": 1.9},
        {"Name": "Reiskleie", "Kategorie": "Zusatz", "Energie (kcal)": 310, "Protein": 13.0, "Fett": 15.0, "Rohfaser": 15.0}
    ])
    # Alle 40+ Spalten sicherstellen
    for n in ALL_NUTRIENTS:
        if n not in init_df.columns: init_df[n] = 0.0
    st.session_state.futter_db = init_df

# --- SIDEBAR: PATIENT ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.selectbox("Aktivität", ["Niedrig", "Normal", "Aktiv", "Hochleistung"])
    p_krank = st.multiselect("Diagnosen", list(DISEASES.keys()))

# --- HAUPTTEIL ---
st.title("🍖 Profi-Futterrechner & Nährstoff-Analyse")

tab1, tab2, tab3 = st.tabs(["🗄️ Datenbank & Suche", "🥣 Ration berechnen", "📊 Analyse & Krankheitscheck"])

# --- TAB 1: DATENBANK MANAGEMENT ---
with tab1:
    st.subheader("Futtermittel suchen & verwalten")
    
    # 1. Suche in Internet-Datenbanken (USDA)
    with st.expander("🌐 Internet-Suche (USDA / OpenPetFood)"):
        search_q = st.text_input("Suchen (z.B. 'Beef liver' oder Barcode)")
        if st.button("Suchen"):
            url = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_KEY}&query={search_q}"
            res = requests.get(url).json()
            if res.get('foods'):
                food = res['foods'][0]
                st.success(f"Gefunden: {food['description']}")
                # Kurzes Mapping (Beispiel)
                st.write("Bitte die Werte unten kontrollieren und 'Neu anlegen' klicken.")
            else: st.warning("Nichts gefunden.")

    # 2. Datenbank bearbeiten (Neu/Ändern/Löschen)
    st.divider()
    col_db1, col_db2 = st.columns([2, 1])
    
    with col_db2:
        st.write("**Löschen**")
        del_name = st.selectbox("Mittel zum Löschen", st.session_state.futter_db["Name"].tolist())
        if st.button("❌ Aus Datenbank entfernen"):
            st.session_state.futter_db = st.session_state.futter_db[st.session_state.futter_db["Name"] != del_name]
            st.rerun()

    with col_db1:
        st.write("**Neu anlegen / Ändern**")
        with st.form("edit_form"):
            f_name = st.text_input("Bezeichnung des Futters")
            f_kat = st.selectbox("Kategorie", ["Fleisch", "Gemüse", "Innereien", "Zusatz", "Fertigfutter"])
            
            # Dynamische Eingabe für alle 40 Nährstoffe
            st.write("Werte pro 100g (bzw. 1000g für Vitamine)")
            f_vals = {}
            cols = st.columns(4)
            for i, n in enumerate(ALL_NUTRIENTS):
                with cols[i % 4]:
                    f_vals[n] = st.number_input(n, format="%.4f")
            
            if st.form_submit_button("💾 In Datenbank speichern"):
                new_row = {"Name": f_name, "Kategorie": f_kat, **f_vals}
                # Falls Name existiert, überschreiben, sonst neu
                st.session_state.futter_db = st.session_state.futter_db[st.session_state.futter_db["Name"] != f_name]
                st.session_state.futter_db = pd.concat([st.session_state.futter_db, pd.DataFrame([new_row])], ignore_index=True)
                st.success("Gespeichert!")

# --- TAB 2: RATION ERSTELLEN ---
with tab2:
    st.subheader(f"Ration für {p_name}")
    if 'ration' not in st.session_state: st.session_state.ration = []
    
    c1, c2 = st.columns([2, 1])
    with c1:
        f_pick = st.selectbox("Futtermittel wählen", ["-- Bitte wählen --"] + st.session_state.futter_db["Name"].tolist())
        amount = st.number_input("Menge in Gramm", 1, 5000, 100)
        if st.button("➕ Zur Ration hinzufügen"):
            if f_pick != "-- Bitte wählen --":
                st.session_state.ration.append({"Name": f_pick, "Menge": amount})
    
    with c2:
        if st.button("🗑️ Ration leeren"):
            st.session_state.ration = []
            st.rerun()

    # Tabelle der aktuellen Ration
    if st.session_state.ration:
        df_rat = pd.DataFrame(st.session_state.ration)
        st.table(df_rat)

# --- TAB 3: ANALYSE & KRANKHEITSCHECK ---
with tab3:
    if not st.session_state.ration:
        st.info("Bitte fügen Sie in Tab 2 Futtermittel zur Ration hinzu.")
    else:
        # Nährstoff-Summierung
        totals = {n: 0.0 for n in ALL_NUTRIENTS}
        for item in st.session_state.ration:
            f_data = st.session_state.futter_db[st.session_state.futter_db["Name"] == item["Name"]].iloc[0]
            for n in ALL_NUTRIENTS:
                totals[n] += (f_data[n] * item["Menge"] / 100)

        # Bedarfswerte (vereinfacht nach Meyer/Zentek Grundformeln)
        # 0.52 MJ ME * kg^0.75 für Hund normal
        mer = 0.52 * (p_gew**0.7) * 239 # kcal/Tag
        if p_aktiv == "Niedrig": mer *= 0.8
        elif p_aktiv == "Aktiv": mer *= 1.2
        elif p_aktiv == "Hochleistung": mer *= 1.6

        st.metric("Energie-Bedarf", f"{int(mer)} kcal", f"{int(totals['Energie (kcal)'])} kcal Ist-Wert")
        
        # Krankheits-Check & Ampelsystem
        st.subheader("Stoffwechsel-Check")
        cols = st.columns(3)
        
        # Beispielhafter Check für 3 Hauptwerte
        checks = [
            ("Protein", totals["Protein"], p_gew * 2.5), # Annahme 2.5g/kg
            ("Calcium", totals["Calcium"], p_gew * 0.05), # Annahme 50mg/kg
            ("Phosphor", totals["Phosphor"], p_gew * 0.04)
        ]
        
        for i, (name, ist, soll) in enumerate(checks):
            with cols[i % 3]:
                diff = (ist / soll) * 100 if soll > 0 else 0
                color = "green" if 90 <= diff <= 120 else "orange" if 70 <= diff <= 150 else "red"
                st.markdown(f"**{name}**")
                st.markdown(f"<div style='color:{color}; font-size: 20px; font-weight: bold;'>{diff:.1f} % des Bedarfs</div>", unsafe_allow_html=True)

        # Krankheits-Warnungen
        for k in p_krank:
            st.warning(f"⚠️ Fokus {k}: {DISEASES[k]}")
