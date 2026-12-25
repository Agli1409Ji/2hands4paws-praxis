import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Experten Rationsanalyse", layout="wide")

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

# --- 2. FEDIAF 2024 REFERENZWERTE (Erhaltung Adult) ---
# Werte pro MJ metabolisierbarer Energie
DEFAULT_FACTORS = {
    "Protein (g)": 13.0,  # FEDIAF empfiehlt ca. 11-14g/MJ für Erhaltung
    "Fett (g)": 3.5,
    "Calcium (mg)": 150.0,
    "Phosphor (mg)": 120.0,
    "Magnesium (mg)": 20.0,
    "Natrium (mg)": 30.0,
    "Kalium (mg)": 120.0,
    "Eisen (mg)": 3.0,
    "Kupfer (mg)": 0.25,
    "Zink (mg)": 2.5,
    "Mangan (mg)": 0.2,
    "Jod (µg)": 40.0,
    "Selen (µg)": 6.0,
    "Vit A (IE)": 150.0,
    "Vit D (IE)": 0.5,
    "Vit E (mg)": 2.0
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

DIAGNOSES = {
    "Gesund": "Standard-Bedarf.",
    "IGOR / Gastritis / Sodbrennen": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten.",
    "Pankreatitis (akut/chronisch)": "Sehr fettarm (<10% i.Tr.), hochverdaulich, keine Bindegewebe.",
    "EPI": "Leicht verdaulich, fettmoderat, Enzymsubstitution.",
    "CNE (Niere)": "Phosphorreduziert, moderates hochwertiges Protein, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion, hochwertige KH.",
    "IBD / Allergie": "Monoprotein / Ausschlussdiät, hypoallergen.",
    "Herz (DCM/Mitralklappe)": "Natriumarm, Taurin & Carnitin prüfen.",
    "Struvitsteine": "Harnansäuernd, Magnesium- & Phosphorreduziert.",
    "Oxalatsteine": "Calcium- & Oxalatmanagement, Urin-pH neutral."
}

# --- 3. SESSION STATE ---
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_FACTORS.get(n, 0.0), "active": (n in DEFAULT_FACTORS or n == "Protein (g)")} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Experten-Rationsanalyse & Diätetik")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.subheader("⚙️ Bedarfs-Referenzwerte (pro MJ Energie)")
    st.info("Diese Werte basieren auf FEDIAF 2024 Empfehlungen für adulte Hunde.")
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
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 11.2)
        p_aktiv = st.slider("Aktivität (Faktor)", 0.7, 2.0, 1.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()), default=["Gesund"])
        
        # Energieberechnung (NRC)
        stoff_gew = p_gew**0.75
        en_basis = 95 if p_kastriert == "Nein" else 80
        ziel_kcal = en_basis * stoff_gew * p_aktiv
        ziel_mj = ziel_kcal * 0.004184
        st.success(f"Ziel: {round(ziel_kcal)} kcal ({round(ziel_mj, 2)} MJ)")

    with c2:
        st.subheader("🥣 Ration")
        if 'futter_archiv' in st.session_state and not st.session_state.futter_archiv.empty:
            sel = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                col_m, col_e = st.columns([2, 1])
                m = col_m.number_input(f"{s}", 0.0, 5000.0, 100.0, key=f"m_{s}")
                e = col_e.selectbox("Einheit", ["g", "ml", "Tropfen", "Tablette"], key=f"e_{s}")
                akt_ration.append({"data": f_data, "Menge": m})
        else:
            st.warning("Keine Datenbank geladen (Modul 1).")

# --- 5. BERECHNUNG & ANALYSE ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0
is_alleinfutter = False

if 'akt_ration' in locals():
    for item in akt_ration:
        f = item["Menge"] / 100.0
        if item["data"].get("Alleinfutter?", False): is_alleinfutter = True
        total_kcal += item["data"].get("Energie (kcal)", 0.0) * f
        for n in NUTRIENTS_ALL:
            val = pd.to_numeric(item["data"].get(n, 0.0), errors='coerce')
            if not pd.isna(val): total_nut[n] += val * f

total_mj = total_kcal * 0.004184

with tab_analyse:
    if total_kcal == 0:
        st.info("Bitte stellen Sie eine Ration zusammen.")
    else:
        # Energie-Check
        en_status = total_kcal / ziel_kcal
        en_color = "optimal" if 0.9 <= en_status <= 1.1 else ("mangel" if en_status < 0.9 else "ueberschuss")
        st.markdown(f'<div class="card {en_color}">Energie: {round(total_kcal)} / {round(ziel_kcal)} kcal (Status: {round(en_status*100)}%)</div>', unsafe_allow_html=True)
        
        # Ca:P Verhältnis
        ca = total_nut.get("Calcium (mg)", 0)
        ph = total_nut.get("Phosphor (mg)", 0)
        if ph > 0:
            cap = round(ca/ph, 2)
            cap_color = "optimal" if 1.1 <= cap <= 1.4 else "kritisch"
            st.markdown(f'<div class="card {cap_color}">Ca:P Verhältnis: {cap} (Ziel: 1.1 - 1.4)</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">Essentielle Nährstoffe</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        idx = 0
        for n in NUTRIENTS_ALL:
            if st.session_state.nut_settings[n]["active"]:
                target = st.session_state.nut_settings[n]["val"] * ziel_mj
                current = total_nut[n]
                status = current / target if target > 0 else 0
                
                # Protein-Logik
                if n == "Protein (g)":
                    is_nierenkrank = any(d in p_krank for d in ["CNE (Niere)", "Lebererkrankung"])
                    if is_nierenkrank:
                        color = "optimal" if 0.9 <= status <= 1.2 else ("mangel" if status < 0.9 else "kritisch")
                    else:
                        color = "optimal" if status >= 0.9 else "mangel"
                else:
                    color = "optimal" if 0.9 <= status <= 1.5 else ("mangel" if status < 0.9 else "ueberschuss")
                
                with cols[idx % 3]:
                    st.markdown(f'''
                    <div class="card {color}">
                        {n}<br>
                        {round(current, 2)} / {round(target, 2)}<br>
                        Status: {round(status*100)}%
                    </div>
                    ''', unsafe_allow_html=True)
                idx += 1
