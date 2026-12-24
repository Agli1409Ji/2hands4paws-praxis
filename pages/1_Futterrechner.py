import streamlit as st
import pandas as pd
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futter-Management", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
    .nutrient-card { background-color: #f8f9fa; padding: 10px; border-radius: 5px; border-left: 5px solid #16a085; margin-bottom: 5px; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-MATRIX (40+ PARAMETER) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA+DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 3. INITIALISIERUNG DER DATENBANKEN ---
# Futter-Archiv
if 'futter_archiv' not in st.session_state:
    init_data = [
        {"Name": "Rinder-Muskelfleisch", "Kat": "Fleisch", "Protein": 20.0, "Fett": 15.0, "Energie (kcal)": 215, "Calcium": 0.01, "Phosphor": 0.19},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Protein": 23.0, "Fett": 1.2, "Energie (kcal)": 115},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Fertigfutter", "Protein": 25.0, "Fett": 13.0, "Energie (kcal)": 370},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium": 38.0}
    ]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

# Bedarfs-Richtwerte (Standardwerte pro kg Stoffwechselgewicht/Tag für Hunde)
if 'bedarfs_werte' not in st.session_state:
    st.session_state.bedarfs_werte = {
        "Protein": 5.0, "Calcium": 0.09, "Phosphor": 0.07, "Zink": 0.001, "Vit A": 75.0, "Vit D": 0.25
    }

# --- 4. SIDEBAR & PATIENT ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.slider("Aktivitätsfaktor", 0.8, 2.0, 1.2)
    p_krank = st.multiselect("Diagnosen", ["CNE (Niere)", "EPI / Pankreas", "Gastritis / IGOR", "IBD", "Allergie", "Herzerkrankung", "Diabetes"])

# Energiebedarf berechnen (NRC)
stoffwechsel_gew = p_gew**0.75
ziel_energie = 95 * stoffwechsel_gew * p_aktiv

# --- 5. HAUPTBEREICH ---
st.markdown(f'<div class="main-header">2 HANDS 4 PAWS - Futter-Management</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["🗄️ Futter-Archiv", "🌐 Internet-Suche", "⚖️ Ration & Analyse", "⚙️ Bedarfs-Richtwerte"])

# --- TAB 1: ARCHIV VERWALTEN ---
with tab1:
    st.subheader("Futtermittel-Datenbank (CRUD)")
    edited_df = st.data_editor(st.session_state.futter_archiv, num_rows="dynamic", use_container_width=True, key="archive_edit")
    if st.button("💾 Änderungen im Archiv speichern"):
        st.session_state.futter_archiv = edited_df
        st.success("Archiv aktualisiert!")

# --- TAB 2: INTERNET SUCHE (OPEN FOOD FACTS) ---
with tab2:
    st.subheader("Import von Fertigfutter (Open Food Facts)")
    search_q = st.text_input("Marke oder Produktname suchen")
    if st.button("Suchen"):
        url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={search_q}&search_simple=1&action=process&json=1"
        try:
            res = requests.get(url).json()
            if res.get('products'):
                p = res['products'][0]
                st.success(f"Gefunden: {p.get('product_name')}")
                nut = p.get('nutriments', {})
                new_row = {"Name": p.get('product_name'), "Kat": "Import"}
                new_row["Protein"] = nut.get('proteins_100g', 0)
                new_row["Fett"] = nut.get('fat_100g', 0)
                new_row["Energie (kcal)"] = nut.get('energy-kcal_100g', 0)
                st.write("Nährwerte (pro 100g):", new_row)
                if st.button("Ins Archiv übernehmen"):
                    full_row = {n: 0.0 for n in ALL_NUTRIENTS}
                    full_row.update(new_row)
                    st.session_state.futter_archiv = pd.concat([st.session_state.futter_archiv, pd.DataFrame([full_row])], ignore_index=True)
            else: st.warning("Nichts gefunden.")
        except: st.error("Fehler bei der API-Abfrage.")

# --- TAB 3: RATION & AMPEL ---
with tab3:
    st.write(f"**Zielbedarf für {p_name}:** {round(ziel_energie)} kcal/Tag")
    selected = st.multiselect("Futtermittel wählen", st.session_state.futter_archiv["Name"].tolist())
    
    ration_data = []
    for s in selected:
        row = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
        menge = st.number_input(f"Menge {s} (in g)", 0, 2000, 100)
        ration_data.append(row * (menge/100))
    
    if ration_data:
        totals = pd.DataFrame(ration_data).sum()
        
        # Analyse & Ampel
        st.subheader("Nährstoff-Check (Ampelsystem)")
        cols = st.columns(3)
        for i, (n, target_per_kg) in enumerate(st.session_state.bedarfs_werte.items()):
            current = totals.get(n, 0)
            target = target_per_kg * stoffwechsel_gew
            diff = (current / target) * 100 if target > 0 else 0
            
            color = "green" if 90 <= diff <= 120 else "orange" if diff > 50 else "red"
            with cols[i % 3]:
                st.markdown(f"""
                <div class="nutrient-card">
                    <b>{n}</b>: {round(current, 2)} / {round(target, 2)} <br>
                    <span style="color:{color}; font-weight:bold;">{round(diff)}% Deckung</span>
                </div>
                """, unsafe_allow_html=True)

# --- TAB 4: BEDARFS-RICHTWERTE ANPASSEN ---
with tab4:
    st.subheader("Analyse-Richtwerte definieren")
    st.info("Diese Werte dienen als Basis für das Ampelsystem (pro kg Stoffwechselgewicht).")
    for k, v in st.session_state.bedarfs_werte.items():
        st.session_state.bedarfs_werte[k] = st.number_input(f"{k} (Zielwert)", value=float(v), format="%.4f")
