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
    "Pankreatitis": "Stark fettreduziert (<12% i.Tr.), hochverdaulich, keine Bindegewebe.",
    "EPI": "Leicht verdaulich, Enzyme zugeben.",
    "CNE (Niere)": "Phosphorreduziert, hochwertiges Protein.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion prüfen.",
    "IBD / Allergie": "Monoprotein / Ausschlussdiät.",
    "Herz": "Natriumarm, Taurin prüfen.",
    "Struvit": "Harnansäuernd, Magnesium reduziert.",
    "Oxalat": "pH-neutral, Calcium/Oxalat-Management."
}

# Standard-Bedarfswerte pro kg Körpergewicht (Initialwerte)
DEFAULT_PER_KG = {
    "Protein (g)": 2.5, "Calcium (mg)": 60.0, "Phosphor (mg)": 45.0,
    "Magnesium (mg)": 10.0, "Zink (mg)": 1.0, "Jod (µg)": 15.0,
    "Vit A (IE)": 100.0, "Vit D (IE)": 10.0, "Fett (g)": 1.5
}

if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_PER_KG.get(n, 0.0), "active": (n in DEFAULT_PER_KG)} for n in NUTRIENTS_ALL}

# --- 3. UI ---
st.title("⚖️ Klinische Rationsanalyse & Diätetik")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.warning("⚠️ Keine Datenbank gefunden. Bitte laden Sie zuerst Modul 4 (Zentraldatenbank).")
    st.stop()

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

akt_ration = []

with tab_plan:
    col_tier, col_ration = st.columns([1, 2])
    
    with col_tier:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_kastriert = st.checkbox("Kastriert?")
        p_gew = st.number_input("Gewicht (kg)", 0.1, 100.0, 11.2)
        p_age = st.selectbox("Lebensphase", ["Adult", "Welpe", "Junior", "Senior", "Trächtigkeit", "Laktation"])
        p_aktiv = st.slider("Aktivitätsfaktor", 0.5, 2.0, 1.0)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        
        for d in p_krank:
            st.markdown(f'<div class="diagnosis-info"><b>{d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
            
    with col_ration:
        st.subheader("🥣 Ration zusammenstellen")
        sel_names = st.multiselect("Zutaten aus Datenbank wählen", st.session_state.futter_archiv["Name"].tolist())
        
        for name in sel_names:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            m = st.number_input(f"Menge für {name} (g/ml)", 0.0, 5000.0, 100.0, key=f"m_{name}")
            akt_ration.append({"data": f_data, "Menge": m})

# --- BERECHNUNG ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0
for item in akt_ration:
    f = item["Menge"] / 100.0
    total_kcal += (float(item["data"].get("Energie (kcal)", 0)) * f)
    for n in NUTRIENTS_ALL:
        total_nut[n] += (float(item["data"].get(n, 0)) * f)

with tab_ref:
    st.subheader("⚙️ Bedarfswerte pro kg Körpergewicht")
    st.info("Passen Sie hier den Bedarf pro kg Körpergewicht an. Die Tagesziele werden automatisch berechnet.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Bedarf {n}/kg", value=float(st.session_state.nut_settings[n]["val"]), key=f"v_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"a_{n}")

with tab_analyse:
    st.subheader("📊 Auswertung der Ration")
    if not akt_ration:
        st.info("Bitte wählen Sie Zutaten im ersten Tab aus.")
    else:
        st.metric("Energieaufnahme gesamt", f"{total_kcal:.2f} kcal")
        
        # Ca:P Verhältnis
        ca = total_nut.get("Calcium (mg)", 0)
        ph = total_nut.get("Phosphor (mg)", 0)
        if ph > 0:
            cap = ca / ph
            color = "optimal" if 1.1 <= cap <= 1.4 else "ueberschuss"
            st.markdown(f'<div class="card {color}">Calcium-Phosphor-Verhältnis: {cap:.2f} (Ziel: 1.1 - 1.4)</div>', unsafe_allow_html=True)

        cols = st.columns(3)
        for i, n in enumerate([n for n in NUTRIENTS_ALL if st.session_state.nut_settings[n]["active"]]):
            target = st.session_state.nut_settings[n]["val"] * p_gew
            ist = total_nut[n]
            ratio = (ist / target * 100) if target > 0 else 100
            
            status_class = "optimal"
            if ratio < 90: status_class = "mangel"
            elif ratio > 120: status_class = "ueberschuss"
            if ratio < 50 or ratio > 200: status_class = "kritisch"

            with cols[i % 3]:
                st.markdown(f"""
                <div class="card {status_class}">
                    {n}<br>
                    {ist:.2f} / {target:.2f}<br>
                    Status: {ratio:.0f}%
                </div>
                """, unsafe_allow_html=True)
                
                # Kurze Analyse-Empfehlung
                if ratio < 90: st.markdown(f'<div class="advice-box">⚠️ Mangel: Zufuhr von {n} erhöhen.</div>', unsafe_allow_html=True)
                elif ratio > 120: st.markdown(f'<div class="advice-box">ℹ️ Überschuss von {n} prüfen.</div>', unsafe_allow_html=True)
                else: st.markdown(f'<div class="advice-box">✅ {n} ist optimal abgedeckt.</div>', unsafe_allow_html=True)
