import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Experten Rechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; min-height: 100px; border: 2px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; }
    .mangel { background-color: #f1c40f; }
    .ueberschuss { background-color: #e67e22; }
    .kritisch { background-color: #e74c3c; color: white !important; }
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

# --- 2. NÄHRSTOFF-MATRIX & REFERENZWERTE ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit B1", "Vit B12"],
    "Zusätze": ["Taurin"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

if 'ref_multipliers' not in st.session_state:
    st.session_state.ref_multipliers = {
        "Protein": 5.0, "Calcium": 80.0, "Phosphor": 60.0, "Magnesium": 12.0,
        "Natrium": 25.0, "Kalium": 100.0, "Eisen": 1.2, "Kupfer": 0.15,
        "Zink": 2.0, "Jod": 0.03, "Vit A": 100.0, "Vit D": 0.3, "Taurin": 0.05
    }

# --- 3. LOGIK ---
def get_expert_advice(n_name, ratio):
    if ratio < 0.9:
        tips = {
            "Calcium": "Eierschalenpulver oder Knochenmehl ergänzen.",
            "Vit A": "Leberanteil (Rind/Huhn) leicht erhöhen.",
            "Jod": "Seealgenmehl präziser dosieren.",
            "Zink": "Mehr Muskelfleisch oder Zink-Zusatz prüfen.",
            "Energie (kcal)": "Fettanteil oder Gesamtfuttermenge erhöhen."
        }
        return tips.get(n_name, "Nährstoffquelle im Archiv prüfen.")
    elif ratio > 1.5:
        return f"Wert für {n_name} ist sehr hoch. Menge der entsprechenden Komponente reduzieren."
    return "Wert liegt im optimalen Zielbereich."

# --- 4. UI ---
st.title("⚖️ Experten-Rationsrechner & Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Datenbank leer! Bitte in 'Futtermittel Datenbank' Daten laden.")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Check", "⚙️ Referenzwerte"])

with tab_ref:
    st.subheader("Wissenschaftliche Referenzwerte (pro kg^0.75)")
    st.info("Diese Werte basieren auf NRC/FEDIAF Standards und können hier angepasst werden.")
    for k, v in st.session_state.ref_multipliers.items():
        st.session_state.ref_multipliers[k] = st.number_input(f"{k} Faktor", value=float(v), format="%.4f")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"])
        p_aktiv = st.slider("Aktivität", 0.7, 2.0, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE", "EPI", "Gastritis", "Herz", "Allergie"])

    with c2:
        st.subheader("🥣 Komponenten")
        sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for s in sel:
            m = st.number_input(f"{s} (g)", 0, 5000, 100, key=f"m_{s}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            akt_ration.append({"Name": s, "Menge": m, "data": f_data})

# --- ANALYSE BERECHNUNG ---
stoff_gew = p_gew**0.75
k_fak = 0.9 if p_kastriert == "Ja" else 1.0
bed_en = (95 if p_art == "Hund" else 75) * stoff_gew * p_aktiv * k_fak

total_nut = {n: 0.0 for n in ALL_NUTRIENTS}
for item in akt_ration:
    for n in ALL_NUTRIENTS:
        val = item["data"].get(n, 0.0)
        total_nut[n] += (val * item["Menge"] / 100.0)

with tab_ampel:
    st.subheader(f"Nährstoff-Check für {p_name}")
    
    cols = st.columns(3)
    idx = 0
    for group, nutrients in NUTRIENT_GROUPS.items():
        for n in nutrients:
            ist = total_nut.get(n, 0.0)
            soll = st.session_state.ref_multipliers.get(n, 0.0) * stoff_gew
            if n == "Energie (kcal)": soll = bed_en
            
            ratio = ist / soll if soll > 0 else 0
            
            # Status & Farbe
            if soll == 0: color_class, status = "card", "Kein Richtwert"
            elif ratio < 0.8: color_class, status = "card mangel", "Mangel"
            elif ratio > 1.5: color_class, status = "card ueberschuss", "Überschuss"
            else: color_class, status = "card optimal", "Optimal"
            
            with cols[idx % 3]:
                st.markdown(f"""
                <div class="{color_class}">
                    {n}<br>
                    <span style="font-size: 0.8rem;">Ist: {round(ist, 2)} / Soll: {round(soll, 2)}</span><br>
                    Status: {status} ({int(ratio*100)}%)
                </div>
                <div class="advice-box">
                    💡 {get_expert_advice(n, ratio)}
                </div>
                """, unsafe_allow_html=True)
                st.write("")
            idx += 1
