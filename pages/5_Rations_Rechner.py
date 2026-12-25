import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsrechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; min-height: 100px; border: 2px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; border-color: #27ae60; }
    .mangel { background-color: #f1c40f; border-color: #d4ac0d; }
    .ueberschuss { background-color: #e67e22; border-color: #d35400; }
    .kritisch { background-color: #e74c3c; border-color: #c0392b; color: white !important; }
    .advice-box { 
        background-color: #ffffff !important; 
        color: #2c3e50 !important; 
        border: 2px solid #34495e; 
        padding: 10px; 
        border-radius: 5px; 
        font-size: 0.9rem; 
        margin-top: 5px;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. REFERENZWERTE INITIALISIERUNG ---
if 'ref_multipliers' not in st.session_state:
    st.session_state.ref_multipliers = {
        "Protein (g)": 5.0, "Calcium (mg)": 85.0, "Phosphor (mg)": 65.0, "Magnesium (mg)": 12.0,
        "Natrium (mg)": 25.0, "Kalium (mg)": 100.0, "Eisen (mg)": 1.2, "Kupfer (mg)": 0.15,
        "Zink (mg)": 2.2, "Jod (µg)": 0.035, "Vit A (IE)": 110.0, "Vit D (IE)": 0.35, "Vit E (mg)": 1.5
    }

# --- 3. EXPERTEN-TIPPS LOGIK ---
def get_expert_advice(n_name, ratio):
    if ratio < 0.9:
        tips = {
            "Calcium (mg)": "⚠️ Calcium-Mangel: Eierschalenpulver oder Knochenmehl ergänzen.",
            "Vit A (IE)": "⚠️ Vit A-Mangel: Leberanteil (Rind/Huhn) leicht erhöhen.",
            "Jod (µg)": "⚠️ Jod-Mangel: Seealgenmehl präziser dosieren.",
            "Zink (mg)": "⚠️ Zink-Mangel: Mehr Muskelfleisch oder Zink-Zusatz prüfen.",
            "Energie (kcal)": "⚠️ Energie-Mangel: Fettanteil oder Gesamtfuttermenge erhöhen."
        }
        return tips.get(n_name, "Nährstoffquelle im Archiv prüfen oder Supplementierung erwägen.")
    elif ratio > 1.8:
        return f"❗ Der Wert für {n_name} ist sehr hoch. Bitte Menge der Hauptquelle reduzieren."
    return "✅ Der Nährstoff liegt im optimalen Zielbereich."

# --- 4. HAUPTBEREICH ---
st.title("⚖️ Experten-Rationscheck & Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Keine Daten vorhanden! Bitte zuerst Modul 'Futtermittel Datenbank' nutzen, um Daten aus der Cloud oder manuell zu laden.")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Check & Beratung", "⚙️ Referenzwerte"])

with tab_ref:
    st.subheader("Wissenschaftliche Referenzwerte (pro kg^0.75)")
    for k, v in st.session_state.ref_multipliers.items():
        st.session_state.ref_multipliers[k] = st.number_input(f"{k} Faktor", value=float(v), format="%.4f")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name des Tieres", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE", "EPI", "Gastritis", "Herz", "Allergie"])

    with c2:
        st.subheader("🥣 Komponenten der Ration")
        sel = st.multiselect("Zutaten auswählen", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        is_alleinfutter_present = False
        
        for s in sel:
            m = st.number_input(f"{s} (g)", 0, 5000, 100, key=f"m_{s}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            if f_data.get('Alleinfutter?', False): is_alleinfutter_present = True
            akt_ration.append({"Name": s, "Menge": m, "data": f_data})

# --- BERECHNUNG DER SUMMEN ---
stoff_gew = p_gew**0.75
k_fak = 0.9 if p_kastriert == "Ja" else 1.0
ziel_energie = (95 if p_art == "Hund" else 75) * stoff_gew * p_aktiv * k_fak

total_nutrients = {}
for item in akt_ration:
    m_fak = item["Menge"] / 100.0
    for col in item["data"].index:
        if any(x in col for x in ["(g)", "(mg)", "(µg)", "(IE)", "kcal"]):
            val = pd.to_numeric(item["data"][col], errors='coerce')
            if not pd.isna(val):
                total_nutrients[col] = total_nutrients.get(col, 0.0) + (val * m_fak)

# --- TAB ANZEIGE ANALYSE ---
with tab_ampel:
    if not akt_ration:
        st.info("Bitte stellen Sie im ersten Tab eine Ration zusammen.")
    else:
        if is_alleinfutter_present:
            st.success("✅ Hinweis: Diese Ration enthält ein bedarfsgerechtes Alleinfutter/Diätfutter.")
        
        st.subheader(f"Nährstoff-Check für {p_name}")
        cols = st.columns(3)
        
        # Wichtige Nährstoffe für die Ampel-Anzeige
        display_nutrients = ["Energie (kcal)"] + list(st.session_state.ref_multipliers.keys())
        
        for i, n in enumerate(display_nutrients):
            curr_col = cols[i % 3]
            actual = total_nutrients.get(n, 0.0)
            
            # Zielwert-Logik
            if n == "Energie (kcal)":
                target = ziel_energie
            else:
                target = st.session_state.ref_multipliers.get(n, 0.0) * stoff_gew
            
            # Status & Farbe berechnen
            ratio = actual / target if target > 0 else 0
            
            if ratio < 0.85: 
                status, color_class = "Mangel", "mangel"
            elif ratio > 1.5: 
                status, color_class = "Überschuss", "ueberschuss"
            elif ratio > 2.5:
                status, color_class = "Kritisch", "kritisch"
            else: 
                status, color_class = "Optimal", "optimal"
            
            with curr_col:
                st.markdown(f"""
                <div class="card {color_class}">
                    {n}<br>
                    {round(actual, 2)} / {round(target, 2)}<br>
                    Status: {status} ({int(ratio*100)}%)
                </div>
                <div class="advice-box">
                    {get_expert_advice(n, ratio)}
                </div>
                """, unsafe_allow_html=True)

st.divider()
st.write("© 2 HANDS 4 PAWS - Fachpraxis für Tierernährung")
