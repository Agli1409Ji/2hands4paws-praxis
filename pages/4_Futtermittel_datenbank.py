import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Archiv", layout="wide")

# API Keys
USDA_KEY = "MmdkncJwdfrgkzBtT6WTcRpp9zGBHtKqw7pdkzPd"

# Nährstoff-Definition (40+ Parameter)
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- INITIALISIERUNG DES ERWEITERTEN ARCHIVS ---
if 'futter_archiv' not in st.session_state:
    init_data = [
        # Fleisch & Innereien
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Protein": 21.0, "Fett": 3.5, "Energie (kcal)": 115, "Zink": 4.2, "Eisen": 2.1},
        {"Name": "Rinder-Muskelfleisch (fett)", "Kat": "Fleisch", "Protein": 17.0, "Fett": 19.5, "Energie (kcal)": 245},
        {"Name": "Rinderleber", "Kat": "Innereien", "Protein": 19.5, "Fett": 3.5, "Vit A": 52000, "Kupfer": 10.2},
        {"Name": "Rinderherz", "Kat": "Innereien", "Protein": 16.5, "Fett": 5.0, "Taurin": 0.16},
        {"Name": "Pferdefleisch", "Kat": "Fleisch", "Protein": 21.5, "Fett": 2.5, "Energie (kcal)": 110},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 110},
        {"Name": "Lammfleisch (mager)", "Kat": "Fleisch", "Protein": 19.0, "Fett": 12.0},
        
        # Kohlenhydrate & Gemüse
        {"Name": "Reis (gekocht)", "Kat": "Kohlenhydrate", "Energie (kcal)": 125, "NfE": 28.0},
        {"Name": "Kartoffel (gekocht)", "Kat": "Kohlenhydrate", "Energie (kcal)": 75, "NfE": 15.5},
        {"Name": "Möhren (püriert)", "Kat": "Gemüse", "Rohfaser": 2.9, "Vit A": 850},
        {"Name": "Zucchini (roh)", "Kat": "Gemüse", "Rohfaser": 1.1},
        
        # Zusätze
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod": 60.0, "Rohasche": 21.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium": 37.5},
        {"Name": "Knochenmehl (Rind)", "Kat": "Zusatz", "Calcium": 24.0, "Phosphor": 12.0},
        {"Name": "Lachsöl", "Kat": "Zusatz", "Fett": 99.0, "EPA": 18.0, "DHA": 12.0},
        
        # Diätfutter
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Fertigfutter", "Energie (kcal)": 370, "Protein": 25.0, "Fett": 13.0, "Rohfaser": 1.9},
        {"Name": "Vet-Concept Low Fat", "Kat": "Fertigfutter", "Energie (kcal)": 315, "Protein": 22.0, "Fett": 5.2}
    ]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

# --- UI STRUKTUR ---
st.title("🗄️ Futtermittel-Management & Import")

tab_archiv, tab_usda, tab_off = st.tabs(["📊 Archiv-Verwaltung", "🌐 USDA Suche (Rohstoffe)", "🛒 Open Food Facts (Marken)"])

# --- TAB 1: ARCHIV VERWALTEN (CRUD) ---
with tab_archiv:
    st.subheader("Praxis-Bestand editieren")
    edited_df = st.data_editor(
        st.session_state.futter_archiv,
        num_rows="dynamic",
        use_container_width=True,
        key="arch_edit_final"
    )
    if st.button("💾 Änderungen im Archiv speichern"):
        st.session_state.futter_archiv = edited_df
        st.success("Archiv erfolgreich gespeichert!")

# --- TAB 2: USDA SUCHE ---
with tab_usda:
    st.subheader("Suche in der wissenschaftlichen USDA Datenbank")
    u_query = st.text_input("Gegenstand (Englisch, z.B. 'Beef liver')")
    if st.button("USDA Abfrage"):
        url = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_KEY}&query={u_query}"
        try:
            res = requests.get(url).json()
            if res.get('foods'):
                food = res['foods'][0]
                st.write(f"**Gefunden:** {food['description']}")
                st.info("Daten können über die Archiv-Tabelle (Tab 1) manuell übernommen werden.")
            else: st.warning("Kein Treffer.")
        except: st.error("API-Verbindung fehlgeschlagen.")

# --- TAB 3: OPEN FOOD FACTS SUCHE ---
with tab_off:
    st.subheader("Suche nach Markenprodukten (Alleinfutter)")
    o_query = st.text_input("Marke oder Produktname (z.B. 'Royal Canin')")
    if st.button("OFF Abfrage"):
        url = f"https://de.openfoodfacts.org/cgi/search.pl?search_terms={o_query}&search_simple=1&action=process&json=1"
        try:
            res = requests.get(url).json()
            if res.get('products'):
                p = res['products'][0]
                st.write(f"**Gefunden:** {p.get('product_name')}")
                st.info("Nährwerte für Proteine/Fette/Fasern sind oft verfügbar.")
            else: st.warning("Kein Treffer.")
        except: st.error("Server nicht erreichbar.")
