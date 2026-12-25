import streamlit as st
import pandas as pd

st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

# ... (CSS wie gehabt) ...

NUTRIENTS_ALL = [
    "Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)", "Rohasche (g)", "Feuchtigkeit (g)",
    "Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)",
    "Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)",
    "Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit K (mg)", "Vit C (mg)",
    "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)",
    "Folsäure (mg)", "Niacin (mg)", "Pantothensäure (mg)", "Taurin (mg)",
    "Linolsäure (g)", "Arachidonsäure (g)", "EPA+DHA (mg)"
]

# Bedarfs-Initialisierung
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": 0.0, "active": False} for n in NUTRIENTS_ALL}
    st.session_state.nut_settings["Protein (g)"] = {"val": 3.0, "active": True}
    st.session_state.nut_settings["Calcium (mg)"] = {"val": 70.0, "active": True}
    st.session_state.nut_settings["Phosphor (mg)"] = {"val": 55.0, "active": True}

st.title("⚖️ Experten-Rationscheck")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.warning("⚠️ Bitte zuerst Datenbank in Modul 4 laden.")
    st.stop()

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

akt_ration = [] # Wichtig: Hier initialisieren, um NameError zu vermeiden

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 11.2)
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_kastriert = st.checkbox("Kastriert?")
    with c2:
        st.subheader("🥣 Ration")
        sel_names = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        for name in sel_names:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            m = st.number_input(f"Menge {name} (g)", 0.0, 5000.0, 100.0, key=f"m_{name}")
            akt_ration.append({"data": f_data, "Menge": m})

# ... Rest der Berechnungslogik ...
