import streamlit as st
import pandas as pd
import requests

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futterrechner", layout="wide")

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

# --- 3. DATENBANK INITIALISIERUNG ---
if 'futter_archiv' not in st.session_state:
    init_data = [
        {"Name": "Rinder-Muskelfleisch (mager)", "Kat": "Fleisch", "Energie (kcal)": 115, "Protein": 21.0, "Fett": 3.0},
        {"Name": "Rinderleber", "Kat": "Innereien", "Energie (kcal)": 135, "Protein": 19.0, "Vit A": 50000, "Kupfer": 10.0},
        {"Name": "Hühnerbrust (roh)", "Kat": "Fleisch", "Energie (kcal)": 110, "Protein": 23.0},
        {"Name": "Reis (gekocht)", "Kat": "Kohlenhydrate", "Energie (kcal)": 120, "NfE": 26.0},
        {"Name": "Karotten (püriert)", "Kat": "Gemüse", "Energie (kcal)": 30, "Rohfaser": 3.0},
        {"Name": "Seealgenmehl", "Kat": "Zusatz", "Jod": 60.0},
        {"Name": "Eierschalenpulver", "Kat": "Zusatz", "Calcium": 37.0},
        {"Name": "Lachsöl", "Kat": "Öl", "Fett": 99.0, "EPA": 18.0, "DHA": 12.0},
        {"Name": "Royal Canin Gastro Intestinal", "Kat": "Diätfutter", "Energie (kcal)": 370, "Protein": 25.0, "Fett": 13.0}
    ]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

if 'bedarfs_werte' not in st.session_state:
    st.session_state.bedarfs_werte = {"Protein": 5.0, "Calcium": 0.09, "Phosphor": 0.07, "Taurin": 0.05}

# --- 4. SIDEBAR: ERWEITERTES PATIENTENPROFIL ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Tierhalter (Name)", "Fam. Mustermann")
    p_art = st.selectbox("Tierart", ["Hund", "Katze"])
    p_alter = st.number_input("Alter (Jahre)", 0, 25, 5)
    p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"])
    p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
    
    st.divider()
    p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2, help="Kastrierte Tiere oft 0.8-1.0")
    p_krank = st.multiselect("Pathologien", ["CNE (Niere)", "EPI / Pankreas", "Gastritis / IGOR", "IBD", "Allergie", "Herzerkrankung", "Diabetes"])

# Energiebedarf berechnen (NRC)
stoff_gew = p_gew**0.75
ziel_energie = 95 * stoff_gew * p_aktiv if p_art == "Hund" else 75 * stoff_gew * p_aktiv

# --- 5. HAUPTBEREICH ---
st.markdown(f'<div class="main-header">Experten-Futterrechner: {p_name} ({p_halter})</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["🗄️ Futter-Archiv", "🌐 Internet-Import", "⚖️ Ration & Analyse", "⚙️ Bedarfswerte"])

# --- TAB 1: ARCHIV (CRUD) ---
with tab1:
    st.subheader("Futtermittel-Datenbank")
    edited_df = st.data_editor(st.session_state.futter_archiv, num_rows="dynamic", use_container_width=True, key="arch_edit")
    if st.button("💾 Änderungen im Archiv speichern"):
        st.session_state.futter_archiv = edited_df
        st.success("Archiv aktualisiert!")

# --- TAB 2: INTERNET IMPORT (ROBUST) ---
with tab2:
    st.subheader("Import von Open Food Facts")
    search_q = st.text_input("Produktname oder Marke")
    if st.button("Suchen"):
        try:
            url = f"https://de.openfoodfacts.org/cgi/search.pl?search_terms={search_q}&search_simple=1&action=process&json=1"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                res = response.json()
                if res.get('products'):
                    p = res['products'][0]
                    st.success(f"Gefunden: {p.get('product_name')}")
                    st.info("Nährstoffe können im Archiv (Tab 1) nachgetragen werden.")
                else: st.warning("Kein Produkt gefunden.")
            else: st.error("Server antwortet nicht korrekt.")
        except Exception as e:
            st.error(f"Suche fehlgeschlagen: {e}")

# --- TAB 3: RATION & ANALYSE ---
with tab3:
    st.write(f"### Aktuelle Ration für {p_name}")
    selected = st.multiselect("Futtermittel aus Archiv wählen", st.session_state.futter_archiv["Name"].tolist())
    
    ration_list = []
    for food in selected:
        amount = st.number_input(f"Menge für {food} (in g)", 0, 5000, 100, key=f"amt_{food}")
        row = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == food].iloc[0]
        # Nur numerische Werte multiplizieren
        num_row = row[ALL_NUTRIENTS] * (amount / 100)
        ration_list.append(num_row)
    
    if ration_list:
        total_ration = pd.concat(ration_list, axis=1).sum(axis=1)
        st.divider()
        st.write("#### Gesamtanalyse der Ration")
        
        # Beispiel-Analyse (Ampel)
        c1, c2, c3 = st.columns(3)
        with c1:
            energy_val = total_ration["Energie (kcal)"]
            st.metric("Energie (kcal)", f"{round(energy_val)}", f"{round(energy_val - ziel_energie)} Abweichung")
        with c2:
            prot_val = total_ration["Protein"]
            ziel_prot = st.session_state.bedarfs_werte["Protein"] * stoff_gew
            status = "🟢" if prot_val >= ziel_prot else "🔴"
            st.write(f"{status} **Protein:** {round(prot_val,1)}g (Ziel: >{round(ziel_prot,1)}g)")
        with c3:
            ca_val = total_ration["Calcium"]
            ziel_ca = st.session_state.bedarfs_werte["Calcium"] * stoff_gew
            status = "🟢" if ca_val >= ziel_ca else "🔴"
            st.write(f"{status} **Calcium:** {round(ca_val,2)}g (Ziel: >{round(ziel_ca,2)}g)")

# --- TAB 4: BEDARFSWERTE (KONFIGURATION) ---
with tab4:
    st.subheader("⚙️ Richtwerte für die Bedarfsanalyse")
    st.write("Geben Sie hier die Zielwerte pro kg Stoffwechselgewicht ($kg^{0.75}$) ein.")
    for k, v in st.session_state.bedarfs_werte.items():
        st.session_state.bedarfs_werte[k] = st.number_input(f"{k} Bedarf", value=v, format="%.4f")
