import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - High-End Futterrechner", layout="wide")

# API Keys & Endpunkte
USDA_API_KEY = "MmdkncJwdfrgkzBtT6WTcRpp9zGBHtKqw7pdkzPd"
OPFF_URL = "https://world-de.openpetfoodfacts.org/api/v0/product/" # OpenPetFoodFacts

# --- NÄHRSTOFF-DEFINITION (ÜBER 40 PARAMETER) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure (n6)", "Alpha-Linolensäure (n3)", "EPA+DHA (n3)"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- SESSION STATE INITIALISIERUNG ---
if 'futter_db' not in st.session_state:
    st.session_state.futter_db = pd.DataFrame(columns=["Name", "Quelle"] + ALL_NUTRIENTS)

# --- HILFSFUNKTIONEN FÜR APIS ---
def search_usda(query):
    url = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_API_KEY}&query={query}"
    try:
        r = requests.get(url)
        data = r.json()
        if data.get('foods'):
            food = data['foods'][0]
            # Mapping der USDA IDs auf unsere Liste (vereinfacht)
            extracted = {"Name": food['description'], "Quelle": "USDA"}
            for n in food['foodNutrients']:
                nm = n['nutrientName']
                val = n['value']
                if "Protein" in nm: extracted["Protein"] = val
                if "Fat" in nm: extracted["Fett"] = val
                if "Calcium" in nm: extracted["Calcium"] = val
                # ... weitere Mappings hier ergänzen
            return extracted
    except: return None

def get_openpetfood(barcode):
    url = f"{OPFF_URL}{barcode}.json"
    try:
        r = requests.get(url)
        data = r.json()
        if data.get('status') == 1:
            p = data['product']
            nut = p.get('nutriments', {})
            extracted = {"Name": p.get('product_name', 'Unbekannt'), "Quelle": "OpenPetFoodFacts"}
            extracted["Protein"] = nut.get('proteins_100g', 0)
            extracted["Fett"] = nut.get('fat_100g', 0)
            extracted["Rohfaser"] = nut.get('fiber_100g', 0)
            return extracted
    except: return None

# --- SIDEBAR: PATIENT & KRANKHEITEN ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.select_slider("Aktivität", ["Sehr niedrig", "Normal", "Aktiv", "Hochleistung"])
    
    st.divider()
    st.subheader("🏥 Pathologien")
    krankheiten = st.multiselect("Anforderungen anpassen für:", 
        ["CNE (Niere)", "Leber", "Pankreatitis", "Diabetes", "IBD/Allergie", "Gelenke"])
    
    # Datenbank Management
    st.divider()
    if st.button("Datenbank leeren"):
        st.session_state.futter_db = pd.DataFrame(columns=["Name", "Quelle"] + ALL_NUTRIENTS)
        st.rerun()

# --- HAUPTBEREICH ---
st.title("⚖️ High-End Nährstoff-Rechner")

tab1, tab2, tab3 = st.tabs(["🔍 Futter-Recherche", "🥣 Ration erstellen", "📊 Nährstoff-Analyse"])

with tab1:
    st.subheader("Futterbestandteile aus dem Internet laden")
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.write("**USDA (Rohstoffe/Fleisch/Gemüse)**")
        search_q = st.text_input("Suche (Englisch, z.B. 'Beef liver')")
        if st.button("USDA suchen"):
            res = search_usda(search_q)
            if res:
                st.success(f"Gefunden: {res['Name']}")
                if st.button("In Datenbank speichern"):
                    st.session_state.futter_db = pd.concat([st.session_state.futter_db, pd.DataFrame([res])], ignore_index=True)
            else: st.error("Nichts gefunden.")

    with col_b:
        st.write("**OpenPetFoodFacts (Fertigfutter)**")
        barcode = st.text_input("Barcode eingeben")
        if st.button("Produkt laden"):
            res = get_openpetfood(barcode)
            if res:
                st.success(f"Gefunden: {res['Name']}")
                if st.button("Speichern"):
                    st.session_state.futter_db = pd.concat([st.session_state.futter_db, pd.DataFrame([res])], ignore_index=True)

    st.divider()
    st.subheader("Eigene Datenbank / Korrekturen")
    edited_db = st.data_editor(st.session_state.futter_db, num_rows="dynamic", use_container_width=True)
    if st.button("Änderungen permanent speichern"):
        st.session_state.futter_db = edited_db

with tab2:
    st.subheader(f"Rations-Erstellung für {p_name}")
    if st.session_state.futter_db.empty:
        st.warning("Bitte erst Futtermittel in Tab 1 suchen oder eintragen.")
    else:
        ration_items = st.multiselect("Komponenten wählen", st.session_state.futter_db["Name"].tolist())
        
        total_ration = {n: 0.0 for n in ALL_NUTRIENTS}
        for item in ration_items:
            amount = st.number_input(f"Menge für {item} (in g)", 0, 5000, 0, key=item)
            if amount > 0:
                row = st.session_state.futter_db[st.session_state.futter_db["Name"] == item].iloc[0]
                for n in ALL_NUTRIENTS:
                    try:
                        val = float(row[n]) if pd.notnull(row[n]) else 0.0
                        total_ration[n] += (val * amount / 100)
                    except: pass
        
        st.session_state.current_total = total_ration
        st.success("Gesamtwerte der Ration berechnet.")

with tab3:
    st.subheader("Analyse gegen Bedarfswerte (NRC/FEDIAF)")
    if 'current_total' in st.session_state:
        # Bedarfswerte berechnen (Beispielhaftes Modell)
        bedarf = {}
        for n in ALL_NUTRIENTS: bedarf[n] = 100.0 # Platzhalter für echte NRC Formeln
        
        # Krankheits-Anpassungen
        if "CNE (Niere)" in krankheiten:
            st.info("⚠️ Niere: Phosphor-Limitierung aktiv.")
            bedarf["Phosphor"] *= 0.6
            
        # Vergleichs-Tabelle
        comparison = []
        for n in ALL_NUTRIENTS:
            ist = st.session_state.current_total[n]
            soll = bedarf[n]
            diff = ist - soll
            status = "✅ Deckend" if ist >= soll else "❌ Mangel"
            if n == "Phosphor" and "CNE (Niere)" in krankheiten and ist > soll: status = "🚨 ZU HOCH"
            
            comparison.append({"Nährstoff": n, "Ist": f"{ist:.2f}", "Soll": f"{soll:.2f}", "Status": status})
        
        st.table(pd.DataFrame(comparison))
        
        if st.button("Analyse als Bericht drucken"):
            st.write("Druckfunktion wird gestartet...")
            # Hier kann die PDF-Export-Logik rein
