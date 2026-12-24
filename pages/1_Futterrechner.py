import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futterrechner", layout="wide")

# API Keys
USDA_KEY = "MmdkncJwdfrgkzBtT6WTcRpp9zGBHtKqw7pdkzPd"

# --- NÄHRSTOFF-MATRIX (VOLLSTÄNDIG NACH FUTTERMEDICUS) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "Omega-3 (EPA/DHA)"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- ÜBERSETZUNGSTABELLE FÜR INTERNET-SUCHE ---
GER_EN = {"rind": "beef", "huhn": "chicken", "lamm": "lamb", "pferd": "horse", "leber": "liver", "herz": "heart", "reis": "rice", "möhre": "carrot", "lachs": "salmon"}

# --- INITIALISIERUNG DER PROFI-DATENBANK (ERWEITERT) ---
if 'futter_db' not in st.session_state:
    # Hier eine Auswahl gängiger Praxis-Futtermittel
    data = [
        {"Name": "Rindfleisch (muskel)", "Kategorie": "Fleisch", "Protein": 20.0, "Fett": 15.0, "Energie (kcal)": 215, "Zink": 4.5, "Eisen": 2.5},
        {"Name": "Hühnerbrust", "Kategorie": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 110, "Phosphor": 0.2},
        {"Name": "Rinderleber", "Kategorie": "Innereien", "Protein": 19.5, "Fett": 3.5, "Vit A": 50000, "Kupfer": 10.0},
        {"Name": "Royal Canin Gastro Intestinal", "Kategorie": "Diätfutter", "Energie (kcal)": 370, "Protein": 25.0, "Fett": 13.0, "Rohfaser": 1.9},
        {"Name": "Vet-Concept Low Fat", "Kategorie": "Diätfutter", "Energie (kcal)": 320, "Protein": 22.0, "Fett": 5.0},
        {"Name": "Seealgenmehl", "Kategorie": "Zusatz", "Jod": 50.0, "Rohasche": 20.0},
        {"Name": "Eierschalenpulver", "Kategorie": "Zusatz", "Calcium": 37.0},
        {"Name": "Lachsöl", "Kategorie": "Zusatz", "Fett": 99.0, "Omega-3 (EPA/DHA)": 30.0},
        {"Name": "Kartoffel (gekocht)", "Kategorie": "Kohlenhydrate", "Energie (kcal)": 75, "Protein": 2.0, "NfE": 15.0},
        {"Name": "Karotten (püriert)", "Kategorie": "Gemüse", "Energie (kcal)": 30, "Rohfaser": 2.5, "Vit A": 800}
    ]
    df = pd.DataFrame(data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_db = df

# --- FUNKTIONEN: INTERNET-SUCHE ---
def search_online(query):
    # 1. OpenPetFoodFacts Suche (Markenprodukte)
    url_opff = f"https://world-de.openpetfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"
    try:
        res = requests.get(url_opff).json()
        if res.get('products'):
            p = res['products'][0]
            st.info(f"OpenPetFoodFacts Treffer: {p.get('product_name')}")
            return {"Name": p.get('product_name'), "Protein": p.get('nutriments', {}).get('proteins_100g', 0)}
    except: pass

    # 2. USDA Suche (Rohstoffe)
    eng_query = GER_EN.get(query.lower(), query)
    url_usda = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_KEY}&query={eng_query}"
    try:
        res = requests.get(url_usda).json()
        if res.get('foods'):
            f = res['foods'][0]
            st.info(f"USDA Treffer: {f.get('description')}")
            return {"Name": f.get('description'), "Protein": 20} # Vereinfachtes Mapping
    except: pass
    return None

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patient")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.selectbox("Aktivität", ["Niedrig", "Normal", "Hoch"])
    p_krank = st.multiselect("Diagnosen", ["CNE (Niere)", "Pankreatitis", "IGOR", "EPI", "Diabetes", "Herz"])

# --- HAUPTBEREICH ---
st.title("🍖 High-End Futterrechner & Analyse")

tab1, tab2, tab3 = st.tabs(["🗄️ Datenbank & Suche", "🥣 Ration berechnen", "📊 Voll-Analyse"])

# --- TAB 1: DATENBANK & SUCHE ---
with tab1:
    st.subheader("Futtermittel-Management")
    
    with st.expander("🌐 Internet-Suche (Marken & Rohstoffe)"):
        q = st.text_input("Suche nach Name (z.B. 'Royal Canin Gastro' oder 'Rind')")
        if st.button("Suchen"):
            result = search_online(q)
            if result:
                st.write(result)
                if st.button("Übernehmen"): 
                    st.session_state.new_item = result # Platzhalter

    st.divider()
    st.write("**Aktuelle Datenbank:**")
    st.dataframe(st.session_state.futter_db[["Name", "Kategorie", "Protein", "Fett", "Energie (kcal)"]], hide_index=True)
    
    if st.button("Mittel löschen"):
        st.warning("Wählen Sie ein Mittel in der Bearbeitungs-Maske aus.")

# --- TAB 2: RATION ---
with tab2:
    st.subheader(f"Ration für {p_name}")
    selected_foods = st.multiselect("Futtermittel wählen", st.session_state.futter_db["Name"].tolist())
    
    ration_data = []
    total_nutrients = {n: 0.0 for n in ALL_NUTRIENTS}

    for food in selected_foods:
        amount = st.number_input(f"Menge für {food} (in g)", 0, 5000, 100, key=food)
        food_row = st.session_state.futter_db[st.session_state.futter_db["Name"] == food].iloc[0]
        for n in ALL_NUTRIENTS:
            total_nutrients[n] += (food_row[n] * amount / 100)

# --- TAB 3: VOLL-ANALYSE (ALLE 40 NÄHRSTOFFE) ---
with tab3:
    st.subheader("Detaillierte Nährstoff-Auswertung (Ampel)")
    
    # Beispielhafter Bedarf (vereinfacht für alle 40 Werte)
    # Ein echtes System würde hier die NRC/FEDIAF Tabellen nutzen
    needs = {"Protein": p_gew * 2.5, "Calcium": p_gew * 0.05, "Phosphor": p_gew * 0.04, "Zink": p_gew * 1.0}
    
    cols = st.columns(3)
    idx = 0
    for group_name, nutrients in NUTRIENT_GROUPS.items():
        with cols[idx % 3]:
            st.markdown(f"**{group_name}**")
            for n in nutrients:
                ist = total_nutrients.get(n, 0)
                soll = needs.get(n, 0)
                
                if soll > 0:
                    prozent = (ist / soll) * 100
                    color = "green" if 90 <= prozent <= 120 else "orange" if prozent > 60 else "red"
                    st.markdown(f"<span style='color:{color}'>●</span> {n}: {ist:.2f} (Ziel: {soll:.2f})", unsafe_allow_html=True)
                else:
                    st.text(f"○ {n}: {ist:.2f}")
        idx += 1

    st.info("Das Ampelsystem zeigt den Deckungsgrad basierend auf Standard-Bedarfswerten. Bei Krankheiten (siehe Sidebar) sollten Grenzwerte individuell angepasst werden.")
