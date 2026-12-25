import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 15px; font-weight: bold; }
    .diagnosis-info { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba; padding: 10px; border-radius: 5px; margin-bottom: 10px; font-size: 0.9rem; }
    .advice-box { background-color: #f8f9fa; color: #2c3e50; border: 1px solid #dee2e6; padding: 8px; border-radius: 5px; font-size: 0.85rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. KONSTANTEN & DIAGNOSEN ---
NUTRIENTS_ALL = [
    "Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)", "Rohasche (g)", "Feuchtigkeit (g)",
    "Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)",
    "Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)",
    "Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit K (mg)", "Vit C (mg)",
    "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)",
    "Folsäure (mg)", "Niacin (mg)", "Pantothensäure (mg)", "Taurin (mg)",
    "Linolsäure (g)", "Arachidonsäure (g)", "EPA+DHA (mg)"
]

DIAGNOSES = {
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten.",
    "Pankreatitis": "Stark fettreduziert (<12% i.Tr.), hochverdaulich.",
    "EPI": "Leicht verdaulich, Enzyme zugeben.",
    "CNE (Niere)": "Phosphorreduziert, hochwertiges Protein.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion prüfen.",
    "IBD / Allergie": "Monoprotein / Ausschlussdiät.",
    "Herz": "Natriumarm, Taurin prüfen.",
    "Struvit": "Harnansäuernd, Magnesium reduziert.",
    "Oxalat": "pH-neutral, Calcium/Oxalat-Management."
}

# Standard-Bedarfswerte pro kg Körpergewicht (Initialwerte Adult Hund)
DEFAULT_PER_KG = {
    "Protein (g)": 2.5, "Calcium (mg)": 60.0, "Phosphor (mg)": 45.0,
    "Magnesium (mg)": 10.0, "Zink (mg)": 1.0, "Jod (µg)": 15.0,
    "Vit A (IE)": 100.0, "Vit D (IE)": 10.0
}

if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_PER_KG.get(n, 0.0), "active": (n in DEFAULT_PER_KG)} for n in NUTRIENTS_ALL}

def get_nut_advice(name, ratio):
    if ratio < 0.9:
        advices = {
            "Calcium (mg)": "Ergänzung von Algenkalk oder Eierschale empfohlen.",
            "Vit A (IE)": "Leberanteil in der Ration leicht erhöhen.",
            "Jod (µg)": "Seealgenmehl-Dosierung präzisieren.",
            "Protein (g)": "Anteil an Muskelfleisch oder hochwertigem Protein steigern."
        }
        return advices.get(name, "Zufuhr dieses Nährstoffs über Zusätze oder spezifische Komponenten erhöhen.")
    elif ratio > 1.5:
        return f"Überschuss: Zufuhr von {name} reduzieren (Komponenten prüfen)."
    return "Wert liegt im optimalen Bereich."

# --- 3. UI ---
st.title("⚖️ Experten-Rationsanalyse & Diätetik")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.info("⚙️ Bedarfswerte pro kg Körpergewicht (kg LG). Diese Faktoren bestimmen das Tagesziel.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Bedarf {n}/kg", value=float(st.session_state.nut_settings[n]["val"]), key=f"v_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"a_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_kastriert = st.checkbox("Kastriert?")
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 11.2)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        for d in p_krank: st.markdown(f'<div class="diagnosis-info"><b>{d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
    with c2:
        st.subheader("🥣 Ration")
        if 'futter_archiv' in st.session_state:
            sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                m = st.number_input(f"Menge {s} (g/ml)", 0.0, 5000.0, 100.0, key=f"m_{s}")
                akt_ration.append({"data": f_data, "Menge": m})

# --- 4. ANALYSE ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
for item in akt_ration:
    f = item["Menge"] / 100.0
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce') or 0
        total_nut[n] += val * f

with tab_analyse:
    if p_gew > 0:
        st.markdown('<div class="section-header">Individuelle Analyse (Tagesbedarf)</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        for i, n in enumerate([n for n in NUTRIENTS_ALL if st.session_state.nut_settings[n]["active"]]):
            target = st.session_state.nut_settings[n]["val"] * p_gew
            actual = total_nut[n]
            ratio = (actual / target) if target > 0 else 0
            
            style = "optimal" if 0.9 <= ratio <= 1.2 else "mangel" if ratio < 0.9 else "ueberschuss"
            with cols[i % 3]:
                st.markdown(f"""
                <div class="card {style}">
                    {n}<br>Ist: {actual:.2f} / Soll: {target:.2f}<br>Status: {ratio*100:.0f}%
                </div>
                <div class="advice-box">{get_nut_advice(n, ratio)}</div>
                """, unsafe_allow_html=True)
    else:
        st.warning("Bitte geben Sie ein gültiges Gewicht im Tierprofil an.")
