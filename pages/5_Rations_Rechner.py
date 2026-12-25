import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; border: 2px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; border-color: #27ae60; }
    .mangel { background-color: #f1c40f; border-color: #d4ac0d; }
    .ueberschuss { background-color: #e67e22; border-color: #d35400; }
    .kritisch { background-color: #e74c3c; border-color: #c0392b; color: white !important; }
    .essentiell-header { color: #16a085; border-bottom: 2px solid #16a085; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #ffffff !important; color: #2c3e50 !important; border: 2px solid #34495e; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. REFERENZWERTE & LOGIK ---
if 'life_stage' not in st.session_state:
    st.session_state.life_stage = "Adult"

# Bedarfsfaktoren pro MJ metabolisierbarer Energie (FEDIAF/NRC)
STANDARDS = {
    "Adult": {"Protein (g)": 5.0, "Calcium (mg)": 85, "Phosphor (mg)": 65, "Zink (mg)": 2.1, "Kupfer (mg)": 0.2, "Jod (µg)": 35, "Vit A (IE)": 110, "Vit D (IE)": 0.3},
    "Wachstum (Welpe)": {"Protein (g)": 8.0, "Calcium (mg)": 190, "Phosphor (mg)": 140, "Zink (mg)": 3.0, "Kupfer (mg)": 0.3, "Jod (µg)": 45, "Vit A (IE)": 150, "Vit D (IE)": 0.5},
    "Trächtigkeit": {"Protein (g)": 7.0, "Calcium (mg)": 150, "Phosphor (mg)": 110, "Zink (mg)": 2.5, "Kupfer (mg)": 0.25, "Jod (µg)": 40, "Vit A (IE)": 130, "Vit D (IE)": 0.4}
}

def get_advice(n_name, ratio):
    if ratio < 0.9:
        tips = {"Calcium (mg)": "Algenkalk oder Eierschale ergänzen.", "Vit A (IE)": "Mehr Leber einplanen.", "Jod (µg)": "Seealgenmehl prüfen.", "Zink (mg)": "Muskelfleisch erhöhen."}
        return tips.get(n_name, "Nährstoffquelle im Archiv prüfen.")
    return "Wert optimal."

# --- 3. UI ---
st.title("⚖️ Klinische Rationsanalyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Bitte zuerst Modul 4 (Datenbank) laden.")
    st.stop()

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Ration erstellen", "📊 Experten-Analyse", "⚙️ Bedarfs-Parameter"])

with tab_ref:
    st.session_state.life_stage = st.selectbox("Lebensphase wählen", list(STANDARDS.keys()))
    st.info(f"Bedarfswerte wurden auf '{st.session_state.life_stage}' gesetzt (Anzeige pro MJ Energie).")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name", "Balu")
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_aktiv = st.slider("Aktivität", 0.7, 2.0, 1.2)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)

    with c2:
        st.subheader("🥣 Komponenten")
        selected = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for s in selected:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            col1, col2 = st.columns([2, 1])
            with col1:
                menge = st.number_input(f"{s}", 0.0, 5000.0, 100.0, key=f"m_{s}")
            with col2:
                einheit = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tabletten"], key=f"e_{s}")
            akt_ration.append({"data": f_data, "Menge": menge})

# --- BERECHNUNG ---
stoff_gew = p_gew**0.75
en_faktor = 95 if p_kastriert == "Nein" else 80
ziel_kcal = en_faktor * stoff_gew * p_aktiv
ziel_mj = ziel_kcal * 0.004184

total_nut = {}
is_alleinfutter = False
for item in akt_ration:
    # Umrechnung: 100 Tropfen ca 5g / 1 Tablette ca 1g (vereinfacht für Checkboxtools)
    faktor = item["Menge"] / 100.0
    if item["data"].get("Alleinfutter?", False): is_alleinfutter = True
    for col in item["data"].index:
        if any(u in col for u in ["(g)", "(mg)", "(µg)", "(IE)", "kcal"]):
            val = pd.to_numeric(item["data"][col], errors='coerce')
            if not pd.isna(val):
                total_nut[col] = total_nut.get(col, 0.0) + (val * faktor)

# --- ANALYSE ANZEIGE ---
with tab_analyse:
    st.subheader(f"Ergebnis für {p_name}")
    if is_alleinfutter: st.success("✅ Diese Ration enthält ein bedarfsgerechtes Alleinfutter.")
    
    cols = st.columns(3)
    idx = 0
    ref = STANDARDS[st.session_state.life_stage]
    
    for n_name, bed_mj in ref.items():
        if n_name in total_nut:
            ist_wert = total_nut[n_name]
            soll_wert = bed_mj * ziel_mj
            ratio = ist_wert / soll_wert if soll_wert > 0 else 0
            
            color_class = "optimal" if 0.9 <= ratio <= 1.2 else "mangel" if ratio < 0.9 else "ueberschuss"
            with cols[idx % 3]:
                st.markdown(f"""
                <div class="card {color_class}">
                    {n_name}<br>
                    {round(ist_wert, 2)} / {round(soll_wert, 2)}<br>
                    Status: {round(ratio*100)}%
                </div>
                <div class="advice-box">💡 {get_advice(n_name, ratio)}</div>
                """, unsafe_allow_html=True)
            idx += 1
