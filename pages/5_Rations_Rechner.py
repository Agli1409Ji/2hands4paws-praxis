import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #fff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 15px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. REFERENZDATEN (Basis: kg^0.75) ---
DEFAULT_FACTORS = {
    "Protein (g)": 5.0, "Calcium (mg)": 90.0, "Phosphor (mg)": 75.0, "Magnesium (mg)": 15.0,
    "Natrium (mg)": 30.0, "Kalium (mg)": 130.0, "Eisen (mg)": 1.5, "Kupfer (mg)": 0.2,
    "Zink (mg)": 2.5, "Jod (µg)": 35.0, "Selen (µg)": 5.0, "Vit A (IE)": 150.0,
    "Vit D (IE)": 1.5, "Vit E (mg)": 2.0, "Vit B1 (mg)": 0.05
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
    "Gesund": "Keine Einschränkung.",
    "IGOR / Gastritis": "Fettarm, leicht verdaulich.",
    "Pankreatitis": "Stark fettreduziert (<12% i.Tr.).",
    "EPI": "Leicht verdaulich, Enzyme zugeben.",
    "CNE (Niere)": "Phosphorreduziert, hochwertiges Protein.",
    "Leber": "Kupferreduziert, Vit B Komplex.",
    "IBD / Allergie": "Ausschlussdiät / Monoprotein.",
    "Herz": "Natriumarm, Taurin prüfen.",
    "Struvit": "Magnesiumreduziert, pH-Wert senken."
}

if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_FACTORS.get(n, 0.0), "active": (n in DEFAULT_FACTORS)} for n in NUTRIENTS_ALL}

# --- 3. UI ---
st.title("⚖️ Klinische Rationsanalyse")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.info("Bedarfsfaktoren pro kg Stoffwechselgewicht (kg^0.75).")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Faktor {n}", value=float(st.session_state.nut_settings[n]["val"]), key=f"val_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"act_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 20.0)
        p_age = st.selectbox("Altersphase", ["Adult", "Welpe/Wachstum", "Senior", "Trächtigkeit", "Laktation"])
        p_aktiv = st.slider("Aktivität", 0.7, 2.0, 1.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        for d in p_krank: st.warning(f"**{d}:** {DIAGNOSES[d]}")
    with c2:
        st.subheader("🥣 Ration")
        if 'futter_archiv' in st.session_state:
            sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                col1, col2 = st.columns([2, 1])
                with col1: m = st.number_input(f"{s}", 0.0, 5000.0, 100.0, key=f"m_{s}")
                with col2: e = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tablette"], key=f"e_{s}")
                akt_ration.append({"data": f_data, "Menge": m})

# --- 4. BERECHNUNG ---
if 'futter_archiv' in st.session_state:
    stoff_gew = p_gew**0.75
    en_basis = 95 if p_art == "Hund" else 75
    if p_kastriert == "Ja": en_basis *= 0.85
    if p_age == "Welpe/Wachstum": en_basis *= 1.5
    ziel_kcal = en_basis * stoff_gew * p_aktiv
    
    total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
    total_kcal = 0.0
    for item in akt_ration:
        f = item["Menge"] / 100.0
        total_kcal += item["data"].get("Energie (kcal)", 0) * f
        for n in NUTRIENTS_ALL:
            val = pd.to_numeric(item["data"].get(n, 0), errors='coerce')
            if not pd.isna(val): total_nut[n] += (val * f)

    with tab_analyse:
        st.subheader(f"Ergebnis für {p_name}")
        # Energie-Check
        en_status = (total_kcal / ziel_kcal) * 100
        en_color = "optimal" if 90 <= en_status <= 110 else "mangel" if en_status < 90 else "ueberschuss"
        st.markdown(f'<div class="card {en_color}">Energie: {total_kcal:.1f} / {ziel_kcal:.1f} kcal (Status: {en_status:.1f}%)</div>', unsafe_allow_html=True)
        
        # Ca:P Verhältnis
        ca, ph = total_nut.get("Calcium (mg)", 0), total_nut.get("Phosphor (mg)", 0)
        if ph > 0:
            rel = ca / ph
            rel_color = "optimal" if 1.1 <= rel <= 1.4 else "kritisch"
            st.markdown(f'<div class="card {rel_color}">Ca:P Verhältnis: {rel:.2f} (Ziel: 1.1 - 1.4)</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">Nährstoff-Auswertung</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        idx = 0
        for n in NUTRIENTS_ALL:
            if st.session_state.nut_settings[n]["active"]:
                target = st.session_state.nut_settings[n]["val"] * stoff_gew
                if target > 0:
                    val = total_nut[n]
                    status = (val / target) * 100
                    color = "optimal" if 95 <= status <= 120 else "mangel" if status < 95 else "ueberschuss"
                    with cols[idx % 3]:
                        st.markdown(f'<div class="card {color}">{n}<br>{val:.2f} / {target:.2f}<br>Status: {status:.1f}%</div>', unsafe_allow_html=True)
                    idx += 1
