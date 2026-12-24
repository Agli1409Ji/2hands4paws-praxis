import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Archiv & Import", layout="wide")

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

# --- ÜBERSETZUNGS-DICTIONARY (DE -> EN) ---
TRANSLATE_DICT = {
    "rind": "beef", "huhn": "chicken", "pute": "turkey", "lamm": "lamb", "pferd": "horse",
    "leber": "liver", "herz": "heart", "niere": "kidney", "lachs": "salmon", "ei": "egg",
    "reis": "rice", "kartoffel": "potato", "karotte": "carrot", "möhre": "carrot", "apfel": "apple",
    "milch": "milk", "käse": "cheese", "hüttenkäse": "cottage cheese", "pansen": "tripe"
}

# --- INITIALISIERUNG ---
if 'futter_archiv' not in st.session_state:
    init_data = [{"Name": "Rinder-Muskelfleisch", "Kat": "Fleisch", "Energie (kcal)": 210, "Protein": 20.0, "Fett": 14.5}]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

st.title("🗄️ Futtermittel-Management & Auto-Import")

tab_archiv, tab_usda, tab_off = st.tabs(["📊 Archiv-Verwaltung", "🌐 USDA Import (Rohstoffe)", "🛒 OFF Import (Marken)"])

# --- TAB 1: ARCHIV VERWALTEN ---
with tab_archiv:
    st.subheader("Praxis-Bestand editieren")
    edited_df = st.data_editor(st.session_state.futter_archiv, num_rows="dynamic", use_container_width=True, key="arch_edit_final")
    if st.button("💾 Änderungen speichern"):
        st.session_state.futter_archiv = edited_df
        st.success("Archiv erfolgreich gespeichert!")

# --- HILFSFUNKTION ZUM HINZUFÜGEN ---
def add_to_archive(name, kat, nutrients):
    new_row = {"Name": name, "Kat": kat}
    for n in ALL_NUTRIENTS:
        new_row[n] = nutrients.get(n, 0.0)
    new_df = pd.DataFrame([new_row])
    st.session_state.futter_archiv = pd.concat([st.session_state.futter_archiv, new_df], ignore_index=True)
    st.success(f"'{name}' wurde zum Archiv hinzugefügt!")

# --- TAB 2: USDA SUCHE MIT ÜBERSETZUNG & IMPORT ---
with tab_usda:
    st.subheader("Wissenschaftlicher Import (USDA)")
    query = st.text_input("Suche (Deutsch oder Englisch, z.B. 'Rinderleber')").lower()
    
    # Auto-Translate
    search_term = query
    for de, en in TRANSLATE_DICT.items():
        if de in query: search_term = query.replace(de, en)
    
    if st.button("USDA Abfrage"):
        url = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_KEY}&query={search_term}"
        res = requests.get(url).json()
        if res.get('foods'):
            food = res['foods'][0]
            st.write(f"**Gefunden:** {food['description']}")
            
            # Extraktion der Nährstoffe
            extracted = {}
            for n in food['foodNutrients']:
                n_name = n['nutrientName']
                val = n['value']
                if "Protein" in n_name: extracted["Protein"] = val
                if "Total lipid (fat)" in n_name: extracted["Fett"] = val
                if "Energy" in n_name: extracted["Energie (kcal)"] = val
                if "Calcium" in n_name: extracted["Calcium"] = val
                if "Phosphorus" in n_name: extracted["Phosphor"] = val
            
            if st.button("➡️ In Archiv übernehmen", key="usda_add"):
                add_to_archive(food['description'], "USDA Import", extracted)
        else: st.warning("Kein Treffer.")

# --- TAB 3: OPEN FOOD FACTS MIT AUTO-IMPORT ---
with tab_off:
    st.subheader("Markenprodukt Import (OFF)")
    off_query = st.text_input("Marke oder Produkt (z.B. 'Royal Canin')")
    if st.button("OFF Abfrage"):
        url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={off_query}&search_simple=1&action=process&json=1"
        try:
            res = requests.get(url).json()
            if res.get('products'):
                p = res['products'][0]
                name = p.get('product_name', 'Unbekannt')
                st.write(f"**Gefunden:** {name}")
                
                # Nährstoffe extrahieren
                nut = p.get('nutriments', {})
                extracted = {
                    "Protein": nut.get('proteins_100g', 0),
                    "Fett": nut.get('fat_100g', 0),
                    "Energie (kcal)": nut.get('energy-kcal_100g', 0),
                    "Rohfaser": nut.get('fiber_100g', 0),
                    "Calcium": nut.get('calcium_100g', 0),
                    "Phosphor": nut.get('phosphorus_100g', 0)
                }
                
                if st.button("➡️ In Archiv übernehmen", key="off_add"):
                    add_to_archive(name, "OFF Import", extracted)
            else: st.warning("Keine Produkte gefunden.")
        except: st.error("Verbindung zu Open Food Facts fehlgeschlagen. Bitte später versuchen.")
