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
    .label-red { color: #e74c3c; font-weight: bold; }
    .label-green { color: #27ae60; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-MATRIX (40+ PARAMETER) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 3. INITIALISIERUNG DER DATENBANKEN ---
if 'futter_archiv' not in st.session_state:
    init_data = [
        {"Name": "Rinder-Muskelfleisch", "Kat": "Fleisch", "Energie (kcal)": 215, "Protein": 20.0, "Fett": 15.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Energie (kcal)": 115, "Protein": 23.0, "Fett": 1.2},
        {"Name": "Karotten (püriert)", "Kat": "Gemüse", "Energie (kcal)": 30, "Protein": 1.0, "Rohfaser": 3.0}
    ]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

# Bedarfs-Richtwerte (Standardwerte nach NRC pro kg Stoffwechselgewicht/Tag)
if 'bedarfs_werte' not in st.session_state:
    st.session_state.bedarfs_werte = {
        "Protein": 5.0, "Calcium": 0.10, "Phosphor": 0.08, "Magnesium": 0.01, 
        "Natrium": 0.03, "Zink": 0.001, "Vit A": 75.0, "Vit D": 0.25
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
stoff_gew = p_gew**0.75
ziel_energie = 95 * stoff_gew * p_aktiv

# --- 5. HAUPTBEREICH ---
st.markdown(f'<div class="main-header">2 HANDS 4 PAWS - Futter-Experte</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["🗄️ Futter-Archiv", "🌐 Internet-Suche", "⚖️ Ration & Analyse", "⚙️ Bedarfswerte"])

# --- TAB 1: ARCHIV (CRUD) ---
with tab1:
    st.subheader("Futtermittel-Datenbank")
    edited_df = st.data_editor(st.session_state.futter_archiv, num_rows="dynamic", use_container_width=True, key="arch_edit")
    if st.button("💾 Änderungen speichern"):
        st.session_state.futter_archiv = edited_df
        st.success("Archiv aktualisiert!")

# --- TAB 2: INTERNET SUCHE ---
with tab2:
    st.subheader("Import von Open Food Facts")
    search_q = st.text_input("Produktname oder Marke")
    if st.button("Suchen"):
        url = f"https://de.openfoodfacts.org/cgi/search.pl?search_terms={search_q}&search_simple=1&action=process&json=1"
        res = requests.get(url).json()
        if res.get('products'):
            p = res['products'][0]
            st.success(f"Gefunden: {p.get('product_name')}")
            # Hier Mapping der Nährstoffe einfügen
        else:
            st.error("Nichts gefunden.")

# --- TAB 3: RATION & ANALYSE ---
with tab3:
    st.write(f"### Ration für {p_name}")
    selected = st.multiselect("Futtermittel wählen", st.session_state.futter_archiv["Name"].tolist())
    
    ration_data = []
    total_energy = 0
    
    for f in selected:
        menge = st.number_input(f"Menge {f} (g)", 0, 2000, 100)
        row = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == f].iloc[0]
        
        # WICHTIG: Nur numerische Nährstoffspalten multiplizieren, um TypeError zu vermeiden!
        calc_row = row[ALL_NUTRIENTS].astype(float) * (menge / 100)
        ration_data.append(calc_row)
        total_energy += calc_row["Energie (kcal)"]

    if ration_data:
        res_df = pd.concat(ration_data, axis=1).sum(axis=1)
        
        # Anzeige Analyse
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Energie (kcal)", f"{round(total_energy)}", f"{round(total_energy - ziel_energie)}")
            
        with col2:
            st.write("**Nährstoff-Check (Ampelsystem)**")
            for n, ziel_val in st.session_state.bedarfs_werte.items():
                ist_val = res_df.get(n, 0)
                bedarf_tier = ziel_val * stoff_gew
                
                if ist_val < bedarf_tier * 0.9:
                    st.markdown(f"🔴 {n}: {round(ist_val, 2)} / {round(bedarf_tier, 2)} (Zu niedrig)")
                elif ist_val > bedarf_tier * 1.2:
                    st.markdown(f"🟡 {n}: {round(ist_val, 2)} / {round(bedarf_tier, 2)} (Zu hoch)")
                else:
                    st.markdown(f"🟢 {n}: {round(ist_val, 2)} / {round(bedarf_tier, 2)} (Optimal)")

# --- TAB 4: BEDARFSWERTE ANPASSEN ---
with tab4:
    st.subheader("Individuelle Bedarfs-Richtwerte")
    st.write("Passen Sie hier die Zielwerte (pro kg Stoffwechselgewicht) an.")
    for n, val in st.session_state.bedarfs_werte.items():
        st.session_state.bedarfs_werte[n] = st.number_input(f"{n} Bedarf", value=float(val), format="%.4f")
