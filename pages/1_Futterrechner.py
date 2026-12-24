import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futterrechner", layout="wide")

# API Keys & Endpunkte
USDA_API_KEY = "MmdkncJwdfrgkzBtT6WTcRpp9zGBHtKqw7pdkzPd"

# --- ÜBERSETZUNGS-HELFER FÜR USDA (DE -> EN) ---
TRANSLATOR = {
    "rind": "beef", "huhn": "chicken", "pute": "turkey", "lamm": "lamb", "pferd": "horse",
    "leber": "liver", "herz": "heart", "niere": "kidney", "pansen": "tripe",
    "möhre": "carrot", "karotte": "carrot", "reis": "rice", "kartoffel": "potato",
    "ei": "egg", "lachs": "salmon", "muschel": "mussel", "apfel": "apple", "hüttenkäse": "cottage cheese"
}

# --- NÄHRSTOFF-MATRIX ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin"],
    "Fettsäuren": ["Linolsäure", "Omega-3 (EPA/DHA)"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- DATENBANK INITIALISIERUNG ---
if 'futter_db' not in st.session_state:
    initial_data = [
        {"Name": "Reisbrot", "Kategorie": "Brot/Beilagen", "Energie (kcal)": 250, "Protein": 4.5, "Fett": 1.2, "Calcium": 0.02, "Phosphor": 0.08},
        {"Name": "gebratenes Hühnerei", "Kategorie": "Eier", "Energie (kcal)": 180, "Protein": 12.5, "Fett": 14.0, "Calcium": 0.05, "Phosphor": 0.18, "Vit A": 300},
        {"Name": "Royal Canin Dog Obesity Management", "Kategorie": "Fertigfutter", "Energie (kcal)": 285, "Protein": 34.0, "Fett": 10.0, "Rohfaser": 12.0},
        {"Name": "Vet-Concept Gastro Intestinal (Nass)", "Kategorie": "Fertigfutter", "Energie (kcal)": 105, "Protein": 7.0, "Fett": 3.5, "Natrium": 0.15},
        {"Name": "Hühnerbrust (roh)", "Kategorie": "Fleisch", "Energie (kcal)": 110, "Protein": 23.0, "Fett": 1.2, "Phosphor": 0.2},
    ]
    st.session_state.futter_db = pd.DataFrame(initial_data)

# --- API FUNKTIONEN ---
def search_usda(query):
    query_en = TRANSLATOR.get(query.lower(), query)
    url = f"https://api.nal.usda.gov/fdc/v1/foods/search?api_key={USDA_API_KEY}&query={query_en}"
    try:
        r = requests.get(url)
        data = r.json()
        if data.get('foods'):
            food = data['foods'][0]
            res = {"Name": f"{query.capitalize()} ({food['description']})", "Kategorie": "USDA Import"}
            for n in food['foodNutrients']:
                nm = n['nutrientName'].lower()
                val = n['value']
                if "protein" in nm: res["Protein"] = val
                elif "fat" in nm: res["Fett"] = val
                elif "energy" in nm and n['unitName'] == "KCAL": res["Energie (kcal)"] = val
                elif "calcium" in nm: res["Calcium"] = val/1000
                elif "phosphorus" in nm: res["Phosphor"] = val/1000
            return res
    except: return None

def search_opff(name):
    url = f"https://world-de.openpetfoodfacts.org/cgi/search.pl?search_terms={name}&json=1"
    try:
        r = requests.get(url)
        data = r.json()
        if data.get('products'):
            p = data['products'][0]
            nut = p.get('nutriments', {})
            return {
                "Name": p.get('product_name', name),
                "Kategorie": "OPFF Import",
                "Protein": nut.get('proteins_100g', 0),
                "Fett": nut.get('fat_100g', 0),
                "Rohfaser": nut.get('fiber_100g', 0),
                "Energie (kcal)": nut.get('energy-kcal_100g', 0)
            }
    except: return None

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.select_slider("Aktivität", ["Niedrig", "Normal", "Aktiv", "Sport"])
    
    st.divider()
    st.subheader("🏥 Pathologien")
    krankheiten = st.multiselect("Analyse anpassen für:", 
        ["IGOR / Reflux", "Gastritis", "Bauchspeicheldrüse (EPI)", "Herzerkrankung", "Niere (CNE)", "Leber", "Pankreatitis (Akut)"])

# --- HAUPTBEREICH ---
st.title("🍖 High-End Futterrechner")

t1, t2, t3 = st.tabs(["🔍 Suche & Datenbank", "🥣 Ration erstellen", "📊 Krankheits-Analyse"])

with t1:
    st.subheader("Futtermittel suchen & hinzufügen")
    c1, c2 = st.columns(2)
    with c1:
        q_usda = st.text_input("Rohstoffe suchen (z.B. Rind, Huhn, Möhre)")
        if st.button("In USDA suchen"):
            res = search_usda(q_usda)
            if res:
                st.success(f"Gefunden: {res['Name']}")
                if st.button("In DB speichern", key="save_usda"):
                    st.session_state.futter_db = pd.concat([st.session_state.futter_db, pd.DataFrame([res])], ignore_index=True)
    with c2:
        q_opff = st.text_input("Fertigfutter suchen (z.B. Royal Canin, Vet-Concept)")
        if st.button("In OpenPetFoodFacts suchen"):
            res = search_opff(q_opff)
            if res:
                st.success(f"Gefunden: {res['Name']}")
                if st.button("In DB speichern", key="save_opff"):
                    st.session_state.futter_db = pd.concat([st.session_state.futter_db, pd.DataFrame([res])], ignore_index=True)
    
    st.divider()
    st.write("**Aktuelle Datenbank:**")
    st.dataframe(st.session_state.futter_db[["Name", "Kategorie", "Protein", "Fett", "Energie (kcal)"]], use_container_width=True)

with t2:
    st.subheader(f"Ration für {p_name} zusammenstellen")
    if not st.session_state.futter_db.empty:
        selected_foods = st.multiselect("Komponenten wählen", st.session_state.futter_db["Name"].tolist())
        ration = []
        for food in selected_foods:
            row = st.session_state.futter_db[st.session_state.futter_db["Name"] == food].iloc[0]
            menge = st.number_input(f"Menge für {food} (in g)", 0, 2000, 100)
            ration.append({"Name": food, "Menge": menge, "Data": row})
        
        if ration:
            total_nutrients = {n: 0.0 for n in ALL_NUTRIENTS}
            for item in ration:
                for n in ALL_NUTRIENTS:
                    val = item["Data"].get(n, 0)
                    if pd.isna(val): val = 0
                    total_nutrients[n] += (val * item["Menge"] / 100)
            
            st.metric("Gesamtenergie der Ration", f"{total_nutrients['Energie (kcal)']:.1f} kcal")
            st.session_state.current_ration = total_nutrients

with t3:
    if 'current_ration' in st.session_state:
        nut = st.session_state.current_ration
        st.subheader("🩺 Klinische Nährstoff-Analyse")
        
        # Basis-Analyse
        col1, col2, col3 = st.columns(3)
        col1.metric("Protein gesamt", f"{nut['Protein']:.1f} g")
        col2.metric("Fett gesamt", f"{nut['Fett']:.1f} g")
        col3.metric("Calcium/Phosphor", f"{nut['Calcium']/(nut['Phosphor'] if nut['Phosphor']>0 else 1):.2f}")

        # KRANKHEITS-CHECKS
        st.divider()
        st.write("### ⚠️ Krankheits-spezifische Warnungen")
        
        fett_prozent = (nut['Fett'] * 9 / nut['Energie (kcal)'] * 100) if nut['Energie (kcal)'] > 0 else 0
        
        if "IGOR / Reflux" in krankheiten or "Gastritis" in krankheiten:
            if fett_prozent > 25:
                st.error("❗ ZU FETTREICH für IGOR/Gastritis: Hoher Fettgehalt verzögert die Magenentleerung und fördert Reflux.")
            else:
                st.success("✅ Fettgehalt für Magenpatienten im moderaten Bereich.")
        
        if "Bauchspeicheldrüse (EPI)" in krankheiten:
            if fett_prozent > 15:
                st.error("❗ EPI-ALARM: Fettgehalt zu hoch für unzureichende Enzymleistung. Ziel < 15% der Energie.")
        
        if "Herzerkrankung" in krankheiten:
            if nut.get('Natrium', 0) > 0.5: # Beispielwert pro Ration
                st.warning("⚠️ NATRIUM-CHECK: Bei Herzpatienten sollte Natrium moderat eingeschränkt sein.")
            if nut.get('Taurin', 0) < 0.1:
                st.info("ℹ️ TAURIN-HINWEIS: Achten Sie bei Herzerkrankungen auf eine ausreichende Taurin-Zufuhr.")

        if "Niere (CNE)" in krankheiten:
            if nut['Phosphor'] > 0.4: # Beispielwert
                st.error("❗ PHOSPHOR ZU HOCH: CNE-Patienten benötigen eine strikte Phosphor-Reduktion.")
