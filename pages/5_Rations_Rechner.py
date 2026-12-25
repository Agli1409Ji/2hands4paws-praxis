import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse Profi", layout="wide")

st.markdown("""
<style>
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; border: 2px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; border-color: #27ae60; }
    .mangel { background-color: #f1c40f; border-color: #d4ac0d; }
    .ueberschuss { background-color: #e67e22; border-color: #d35400; }
    .essentiell-header { color: #16a085; border-bottom: 2px solid #16a085; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #ffffff !important; color: #2c3e50 !important; border: 2px solid #34495e; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. DYNAMISCHE REFERENZWERTE ---
if 'life_stage' not in st.session_state:
    st.session_state.life_stage = "Adult"

# Standard-Faktoren nach FEDIAF (Bedarf pro MJ metabolisierbarer Energie)
BASE_FACTORS = {
    "Adult": {"Protein (g)": 5.0, "Calcium (mg)": 85, "Phosphor (mg)": 65, "Zink (mg)": 2.0, "Vit A (IE)": 100},
    "Welpe (Wachstum)": {"Protein (g)": 8.5, "Calcium (mg)": 200, "Phosphor (mg)": 150, "Zink (mg)": 3.0, "Vit A (IE)": 150},
    "Trächtigkeit": {"Protein (g)": 7.0, "Calcium (mg)": 150, "Phosphor (mg)": 110, "Zink (mg)": 2.5, "Vit A (IE)": 120}
}

# --- 3. HILFSFUNKTIONEN ---
def calculate_mj(kcal):
    return kcal * 0.004184

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Bitte zuerst Modul 4 (Datenbank) laden.")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration erstellen", "📊 Experten-Analyse", "⚙️ Bedarfs-Parameter"])

with tab_ref:
    st.subheader("⚙️ Anpassung der Bedarfsfaktoren")
    st.session_state.life_stage = st.selectbox("Lebensphase des Tieres", list(BASE_FACTORS.keys()))
    st.info(f"Die Werte wurden auf '{st.session_state.life_stage}' optimiert, können aber unten manuell feinjustiert werden.")
    
    current_factors = BASE_FACTORS[st.session_state.life_stage]
    col1, col2 = st.columns(2)
    custom_factors = {}
    for i, (k, v) in enumerate(current_factors.items()):
        with (col1 if i % 2 == 0 else col2):
            custom_factors[k] = st.number_input(f"{k} pro MJ", value=float(v), format="%.2f")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Patienten-Daten")
        p_name = st.text_input("Name", "Balu")
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_aktiv = st.slider("Aktivitätsfaktor (PAL)", 0.8, 2.0, 1.1)
        
    with c2:
        st.subheader("🥣 Ration")
        sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for s in sel:
            col_in1, col_in2 = st.columns([2, 1])
            with col_in1:
                unit = st.selectbox(f"Einheit für {s}", ["g", "ml", "Tropfen", "Tabletten"], key=f"u_{s}")
            with col_in2:
                m = st.number_input(f"Menge", 0.0, 5000.0, 100.0, key=f"m_{s}")
            
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            akt_ration.append({"Name": s, "Menge": m, "Unit": unit, "data": f_data})

# --- BERECHNUNG ---
mj_bedarf = calculate_mj(95 * (p_gew**0.75) * p_aktiv)
total_nut = {col: 0.0 for col in st.session_state.futter_archiv.columns if "(" in col}

for item in akt_ration:
    faktor = item["Menge"] / 100.0 # Standardbasis 100
    if item["Unit"] == "Tropfen": faktor = item["Menge"] * 0.05 / 100.0 # Annahme 20 Tr = 1ml
    
    for col in total_nut.keys():
        val = pd.to_numeric(item["data"].get(col, 0.0), errors='coerce')
        if not np.isnan(val):
            total_nut[col] += val * faktor

# --- ANZEIGE ANALYSE ---
with tab_ampel:
    st.subheader(f"Nährstoff-Check für {p_name}")
    mj_ist = calculate_mj(total_nut.get("Energie (kcal)", 0))
    
    st.write(f"**Energ

![image](https://storage.googleapis.com/ai-resource-bucket/AI_Mavl/target_file/1798212648.1647065-ab131c3bc677236e81eedc4c3b744d99.jpg)
