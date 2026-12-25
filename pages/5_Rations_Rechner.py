import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .kritisch { border-left: 10px solid #e74c3c; background-color: #fff2f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #f8f9fa !important; color: #2c3e50 !important; border: 1px solid #dee2e6; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. FEDIAF / NRC REFERENZWERTE (MJ-Basis) ---
# Korrigierte Faktoren für realistische Bedarfsberechnung
DEFAULT_FACTORS = {
    "Protein (g)": 14.0, "Fett (g)": 4.0, "Calcium (mg)": 200.0, "Phosphor (mg)": 160.0,
    "Magnesium (mg)": 20.0, "Natrium (mg)": 30.0, "Kalium (mg)": 150.0, "Eisen (mg)": 3.5,
    "Kupfer (mg)": 0.3, "Zink (mg)": 3.0, "Mangan (mg)": 0.25, "Jod (µg)": 45.0, "Selen (µg)": 6.0,
    "Vit A (IE)": 200.0, "Vit D (IE)": 35.0, "Vit E (mg)": 2.5, "Vit B1 (mg)": 0.1
}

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
    "Pankreatitis": "Stark fettreduziert, hochverdauliches Protein, keine Bindegewebe.",
    "EPI": "Leicht verdaulich, fettmoderat, Enzymsubstitution.",
    "CNE (Niere)": "Phosphorreduziert, moderates Protein, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion, Vit B Komplex.",
    "IBD / Allergie": "Monoprotein oder hypoallergen, Ausschlussdiät.",
    "Herz": "Natriumarm, Taurin/Carnitin prüfen.",
    "Struvit": "Harnansäuernd, Magnesium- & Phosphorreduziert.",
    "Oxalat": "Urin-pH neutral, Oxalatmanagement."
}

# --- 3. SESSION STATE INITIALISIERUNG ---
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_FACTORS.get(n, 0.0), "active": (n in DEFAULT_FACTORS)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Diätetik")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.subheader("⚙️ Bedarfs-Referenzwerte (pro MJ Energie)")
    st.info("Diese Faktoren bilden die Basis der Berechnung. Sie wurden auf FEDIAF 2024 Standards korrigiert.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Faktor für {n}", value=float(st.session_state.nut_settings[n]["val"]), key=f"v_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"a_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_sex = st.radio("Geschlecht", ["Weiblich", "Männlich"], horizontal=True)
        p_alter = st.number_input("Alter (Jahre)", 0.0, 25.0, 5.0)
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 11.2)
        p_phase = st.selectbox("Lebensphase", ["Adult", "Welpe / Wachstum", "Junghund", "Senior", "Sporthund", "Trächtig", "Laktierend"])
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_aktiv = st.slider("Aktivität (Faktor)", 0.7, 2.0, 1.0)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()), default=["Gesund"])

    with c2:
        st.subheader("🥣 Komponenten der Ration")
        if 'futter_archiv' in st.session_state and not st.session_state.futter_archiv.empty:
            selected = st.multiselect("Zutaten auswählen", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in selected:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                col1, col2 = st.columns([2, 1])
                with col1:
                    menge = st.number_input(f"{s}", 0.0, 5000.0, 100.0, key=f"m_{s}")
                with col2:
                    einheit = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tabletten"], key=f"e_{s}")
                akt_ration.append({"data": f_data, "Menge": menge, "Einheit": einheit})
        else:
            st.warning("⚠️ Bitte zuerst in Modul 4 die Datenbank laden.")

# --- BERECHNUNG ---
# Energiebedarf (kcal)
stoff_gew = p_gew**0.75
base_kcal = 95 if p_art == "Hund" else 75
if p_kastriert == "Ja": base_kcal *= 0.85
if p_phase == "Welpe / Wachstum": base_kcal *= 2.0
elif p_phase == "Sporthund": base_kcal *= 1.4

ziel_kcal = base_kcal * stoff_gew * p_aktiv
ziel_mj = ziel_kcal * 0.004184

total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0

for item in akt_ration:
    # Umrechnung Einheiten auf g (Basis 100g in DB)
    menge_g = item["Menge"]
    if item["Einheit"] == "Tropfen": menge_g *= 0.05
    elif item["Einheit"] == "Tabletten": menge_g *= 1.0
    
    faktor = menge_g / 100.0
    total_kcal += (item["data"].get("Energie (kcal)", 0.0) * faktor)
    
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0.0), errors='coerce')
        if not pd.isna(val):
            total_nut[n] += (val * faktor)

# --- ANALYSE ANZEIGE ---
with tab_analyse:
    st.subheader(f"Ergebnis für {p_name}")
    
    # Energie & Ca:P
    c1, c2 = st.columns(2)
    en_status = (total_kcal / ziel_kcal) * 100 if ziel_kcal > 0 else 0
    c1.metric("Energie (kcal)", f"{round(total_kcal)} / {round(ziel_kcal)}", f"{round(en_status)}%")
    
    ca = total_nut.get("Calcium (mg)", 0)
    ph = total_nut.get("Phosphor (mg)", 0)
    cap_ratio = round(ca / ph, 2) if ph > 0 else 0
    c2.metric("Ca:P Verhältnis", f"{cap_ratio}", "Ziel: 1.1 - 1.4")
    
    # Diagnosen-Info
    if p_krank:
        with st.expander("🩺 Diätetische Hinweise"):
            for k in p_krank:
                st.write(f"**{k}:** {DIAGNOSES.get(k)}")

    # Nährstoff-Karten
    st.markdown('<div class="section-header">Essentielle Versorgung</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    idx = 0
    
    for n in NUTRIENTS_ALL:
        if st.session_state.nut_settings[n]["active"]:
            target = st.session_state.nut_settings[n]["val"] * ziel_mj
            ist = total_nut[n]
            ratio = (ist / target) * 100 if target > 0 else 0
            
            # Status-Logik
            status_class = "optimal"
            msg = "Wert optimal."
            if ratio < 90:
                status_class = "mangel"
                msg = f"Mangel: Zufuhr von {n} erhöhen."
            elif ratio > 150:
                status_class = "ueberschuss"
                msg = f"Überschuss: Zufuhr von {n} reduzieren."
            
            with cols[idx % 3]:
                st.markdown(f"""
                <div class="card {status_class}">
                    {n}<br>
                    <span style="font-size: 1.2rem;">{round(ist, 2)} / {round(target, 2)}</span><br>
                    Status: {round(ratio)}%
                </div>
                <div class="advice-box">💡 {msg}</div>
                """, unsafe_allow_html=True)
            idx += 1
