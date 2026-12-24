import streamlit as st
import pandas as pd

st.title("⚖️ Rations-Konfigurator")

# Patientenprofil global speichern
if 'patient' not in st.session_state:
    st.session_state.patient = {'name': 'Balu', 'gew': 25.0, 'art': 'Hund', 'aktiv': 1.2, 'krank': []}

with st.expander("👤 Patientenprofil", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        st.session_state.patient['name'] = st.text_input("Tiername", st.session_state.patient['name'])
        st.session_state.patient['halter'] = st.text_input("Tierhalter", "Fam. Müller")
        st.session_state.patient['art'] = st.selectbox("Tierart", ["Hund", "Katze"])
    with c2:
        st.session_state.patient['gew'] = st.number_input("Gewicht (kg)", 0.5, 100.0, st.session_state.patient['gew'])
        st.session_state.patient['krank'] = st.multiselect("Diagnosen", ["CNE", "EPI", "Gastritis", "IBD", "Herz", "Allergie"])

# Ration zusammenstellen
st.divider()
st.subheader("🥣 Ration zusammenstellen")
available_foods = st.session_state.futter_archiv["Name"].tolist()
selected = st.multiselect("Zutaten wählen", available_foods)

ration_data = []
for s in selected:
    menge = st.number_input(f"Menge für {s} (g)", 0, 2000, 100)
    food_vals = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
    # Mathematische Berechnung der Nährstoffe
    ration_data.append({'Name': s, 'Menge': menge, 'Protein': (food_vals['Protein'] * menge / 100)})

if st.button("✅ Ration speichern für Analyse"):
    st.session_state.aktuelle_ration = ration_data
    st.success("Ration gespeichert! Wechseln Sie nun zum Modul Auswertung.")
