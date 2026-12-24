import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Experten Rechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; min-height: 110px; border: 2px solid #bdc3c7; }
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
        line-height: 1.2;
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

# Initialisierung der NRC/FEDIAF Referenzfaktoren (pro kg^0.75)
if 'ref_multipliers' not in st.session_state:
    st.session_state.ref_multipliers = {
        "Protein": 5.0, "Calcium": 85.0, "Phosphor": 65.0, "Magnesium": 12.0,
        "Natrium": 25.0, "Kalium": 100.0, "Eisen": 1.2, "Kupfer": 0.15,
        "Zink": 2.2, "Jod": 0.035, "Selen": 0.005, "Vit A": 110.0, 
        "Vit D": 0.35, "Vit E": 1.5, "Taurin": 15.0
    }

# --- 3. BERECHNUNGSLOGIK ---
def get_expert_advice(n_name, ratio):
    if ratio < 0.9:
        tips = {
            "Calcium": "Eierschalenpulver, Algenkalk oder Knochenmehl ergänzen.",
            "Vit A": "Leberanteil (Rind/Huhn) leicht erhöhen.",
            "Jod": "Seealgenmehl präziser dosieren.",
            "Zink": "Mehr Muskelfleisch oder spezifischen Zink-Zusatz wählen.",
            "Energie (kcal)": "Fettanteil oder Gesamtfuttermenge erhöhen.",
            "Protein": "Anteil an hochwertigem Muskelfleisch steigern."
        }
        return tips.get(n_name, "Nährstoffquelle im Archiv prüfen oder Supplementierung erwägen.")
    elif ratio > 1.5:
        return f"Wert für {n_name} ist zu hoch. Menge der entsprechenden Komponente im Plan reduzieren."
    return "Wert liegt im optimalen Zielbereich."

# --- 4. UI ---
st.title("⚖️ Experten-Rationsrechner & Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Keine Daten im Archiv! Bitte zuerst Modul 4 (Datenbank) nutzen.")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Check & Beratung", "⚙️ Referenzwerte"])

with tab_ref:
    st.subheader("Wissenschaftliche Referenzwerte (NRC/FEDIAF)")
    st.info("Diese Faktoren (Einheit pro kg^0.75 Stoffwechselgewicht) bilden die Basis der Analyse.")
    for k, v in st.session_state.ref_multipliers.items():
        st.session_state.ref_multipliers[k] = st.number_input(f"{k} Faktor", value=float(v), format="%.4f")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name des Tieres", "Balu")
        p_halter = st.text_input("Tierhalter", "Fam. Müller")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"])
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE", "EPI", "Gastritis", "Herz", "IBD", "Allergie"])

    with c2:
        st.subheader("🥣 Komponenten der Ration")
        sel = st.multiselect("Zutaten auswählen", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for s in sel:
            m = st.number_input(f"{s} (g)", 0, 5000, 100, key=f"m_{s}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            akt_ration.append({"Name": s, "Menge": m, "data": f_data})

# --- BERECHNUNG DER WERTE ---
stoff_gew = p_gew**0.75
k_fak = 0.85 if p_kastriert == "Ja" else 1.0
bed_en = (95 if p_art == "Hund" else 75) * stoff_gew * p_aktiv * k_fak

# Gesamt-Nährstoffe der Ration berechnen
total_nut = {n: 0.0 for n in ALL_NUTRIENTS}
for item in akt_ration:
    for n in ALL_NUTRIENTS:
        val = item["data"].get(n, 0.0)
        if pd.isna(val): val = 0.0
        total_nut[n] += (val * item["Menge"] / 100)

# Bedarfe berechnen
bedarfe = {"Energie (kcal)": bed_en}
for k, v in st.session_state.ref_multipliers.items():
    bedarfe[k] = v * stoff_gew

# --- TAB: ANALYSE ---
with tab_ampel:
    st.markdown(f"### Nährstoff-Check für {p_name}")
    
    for group_name, nutrients in NUTRIENT_GROUPS.items():
        st.write(f"#### {group_name}")
        cols = st.columns(3)
        for i, n in enumerate(nutrients):
            ist = total_nut.get(n, 0.0)
            soll = bedarfe.get(n, 0.0)
            
            # Fehlervermeidung: Division durch Null
            ratio = ist / soll if soll > 0 else (1.0 if ist > 0 else 0.0)
            
            # Status & Farbe bestimmen
            if soll == 0:
                status, color_class = "Kein Bedarf hinterlegt", "card"
            elif ratio < 0.8:
                status, color_class = "Mangel", "kritisch"
            elif ratio < 0.95:
                status, color_class = "Leichter Mangel", "mangel"
            elif ratio <= 1.2:
                status, color_class = "Optimal", "optimal"
            elif ratio <= 1.5:
                status, color_class = "Leichter Überschuss", "ueberschuss"
            else:
                status, color_class = "Kritischer Überschuss", "kritisch"
            
            with cols[i % 3]:
                percentage = int(min(ratio * 100, 999)) # Deckelung für Anzeige
                st.markdown(f"""
                <div class="card {color_class}">
                    {n}<br>
                    <span style="font-size: 0.8rem;">Ist: {round(ist, 2)} / Soll: {round(soll, 2)}</span><br>
                    Status: {status} ({percentage}%)
                </div>
                <div class="advice-box">
                    💡 {get_expert_advice(n, ratio)}
                </div>
                """, unsafe_allow_html=True)
        st.divider()
