import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Klinische Analyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #fff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .kritisch { border-left: 10px solid #e74c3c; background-color: #fff2f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 20px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. WISSENSCHAFTLICHE REFERENZWERTE (Initial-Setup) ---
# Werte pro MJ metabolisierbarer Energie (FEDIAF Durchschnitt Adult)
DEFAULT_FACTORS = {
    "Protein (g)": 5.0, "Fett (g)": 3.0, "Calcium (mg)": 90.0, "Phosphor (mg)": 70.0,
    "Magnesium (mg)": 15.0, "Natrium (mg)": 25.0, "Kalium (mg)": 100.0, "Eisen (mg)": 2.5,
    "Kupfer (mg)": 0.2, "Zink (mg)": 2.2, "Mangan (mg)": 0.15, "Jod (µg)": 35.0, "Selen (µg)": 5.0,
    "Vit A (IE)": 110.0, "Vit D (IE)": 0.35, "Vit E (mg)": 1.5, "Vit B1 (mg)": 0.05
}

NUTRIENTS_ALL = [
    "Protein (g)", "Fett (g)", "Rohfaser (g)", "Rohasche (g)", "Feuchtigkeit (g)", "NfE (g)",
    "Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)",
    "Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)",
    "Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit K (mg)", "Vit C (mg)",
    "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)",
    "Folsäure (mg)", "Niacin (mg)", "Pantothensäure (mg)", "Taurin (mg)",
    "Linolsäure (g)", "Arachidonsäure (g)", "EPA+DHA (mg)"
]

# --- 3. SESSION STATE ---
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_FACTORS.get(n, 0.0), "active": (n in DEFAULT_FACTORS)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Diätetik")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Ration erstellen", "📊 Experten-Analyse", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.subheader("⚙️ Bedarfsfaktoren pro MJ metabolisierbarer Energie")
    st.info("Hier definieren Sie den Bedarf pro MJ. Die Faktoren 100.00 bei Fett/Fasern wurden korrigiert.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Faktor für {n}", value=float(st.session_state.nut_settings[n]["val"]), key=f"val_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"act_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 20.0)
        p_aktiv = st.slider("Aktivität", 0.7, 2.0, 1.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_krank = st.selectbox("Hauptdiagnose", ["Gesund", "Pankreatitis", "IGOR/Gastritis", "CNE (Niere)", "EPI", "Leber", "IBD"])
        
    with c2:
        st.subheader("🥣 Komponenten")
        if 'futter_archiv' in st.session_state:
            sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                col1, col2 = st.columns([2, 1])
                with col1: m = st.number_input(f"{s}", 0.0, 5000.0, 400.0, key=f"m_{s}")
                with col2: e = st.selectbox("Einheit", ["g", "ml", "Tropfen"], key=f"e_{s}")
                akt_ration.append({"data": f_data, "Menge": m})
        else:
            st.warning("Datenbank in Modul 4 laden!")

# --- BERECHNUNG ---
stoff_gew = p_gew**0.75
kcal_ziel = (95 if p_kastriert == "Nein" else 80) * stoff_gew * p_aktiv
mj_ziel = kcal_ziel * 0.004184

total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_nut["Energie (kcal)"] = 0.0

for item in akt_ration:
    faktor = item["Menge"] / 100.0
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0.0), errors='coerce')
        if not pd.isna(val): total_nut[n] += (val * faktor)
    en_val = pd.to_numeric(item["data"].get("Energie (kcal)", 0.0), errors='coerce')
    if not pd.isna(en_val): total_nut["Energie (kcal)"] += (en_val * faktor)

# --- ANALYSE ---
with tab_analyse:
    st.subheader(f"Ergebnis für {p_name}")
    st.write(f"**Ziel:** {int(kcal_ziel)} kcal ({round(mj_ziel, 2)} MJ) | **Ist:** {int(total_nut['Energie (kcal)'])} kcal")
    
    # Calcium-Phosphor Verhältnis
    ca = total_nut.get("Calcium (mg)", 0)
    ph = total_nut.get("Phosphor (mg)", 0)
    if ph > 0:
        st.metric("Ca:P Verhältnis", f"{round(ca/ph, 2)} : 1", delta="Ziel: 1.1-1.4", delta_color="normal")

    # Anzeige Karten
    for n in NUTRIENTS_ALL:
        if st.session_state.nut_settings[n]["active"]:
            ist = total_nut[n]
            soll = st.session_state.nut_settings[n]["val"] * mj_ziel
            
            if soll > 0:
                prozent = (ist / soll) * 100
                status_class = "optimal" if 90 <= prozent <= 120 else ("mangel" if prozent < 90 else "ueberschuss")
                
                st.markdown(f"""
                <div class="card {status_class}">
                    {n}<br>
                    {round(ist, 2)} / {round(soll, 2)}<br>
                    Status: {int(prozent)}%
                </div>
                """, unsafe_allow_html=True)
                if prozent < 90: st.info(f"💡 Tipp: Erhöhen Sie {n}.")
                elif prozent > 150: st.warning(f"⚠️ Warnung: {n} deutlich zu hoch.")
