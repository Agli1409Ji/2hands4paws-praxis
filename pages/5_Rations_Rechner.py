import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Klinische Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .group-header { background-color: #2c3e50; color: white; padding: 8px; border-radius: 5px; margin-top: 20px; font-weight: bold; font-size: 1.1rem; }
    .diagnosis-info { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba; padding: 10px; border-radius: 5px; margin-bottom: 10px; font-size: 0.9rem; }
    .alleinfutter-banner { background-color: #d4edda; color: #155724; padding: 10px; border-radius: 5px; border: 1px solid #c3e6cb; font-weight: bold; margin-bottom: 15px; text-align: center; }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUREN ---
NUTRIENT_GROUPS = {
    "🥩 Makros & Energie": ["Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)"],
    "🦴 Mineralstoffe": ["Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)"],
    "🧪 Spurenelemente": ["Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)"],
    "💊 Vitamine": ["Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)"]
}
NUTRIENTS_ALL = [item for sublist in NUTRIENT_GROUPS.values() for item in sublist]

DIAGNOSES = {
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis / Sodbrennen": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten, evtl. Rohfaser reduzieren.",
    "Pankreatitis (akut/chronisch)": "Stark fettreduziert (<12% i.Tr.), hochverdaulich, keine Bindegewebe.",
    "EPI (Pankreasinsuffizienz)": "Leicht verdaulich, fettmoderat, zwingende Enzymsubstitution.",
    "CNE (Niereninsuffizienz)": "Phosphorreduktion, moderates hochwertiges Protein, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion prüfen, Vit B Komplex.",
    "IBD / Chronischer Durchfall": "Monoprotein / Ausschlussdiät, leicht verdaulich.",
    "Herz (DCM/Mitralklappe)": "Natriumarm, Taurin & Carnitin prüfen.",
    "Struvitsteine": "Harnansäuernd, Magnesium- & Phosphorreduziert.",
    "Oxalatsteine": "Urin-pH neutral, Calcium/Oxalat-Management.",
    "Diabetes Mellitus": "Stärkearm, faserreich, konstante Fütterungszeiten.",
    "Adipositas": "Kalorienreduziert, hoher Faseranteil zur Sättigung."
}

UNITS = ["g", "ml", "Stück", "Tablette", "Messlöffel", "Esslöffel", "Teelöffel"]

# --- 3. SESSION STATE ---
if 'nut_settings' not in st.session_state:
    defaults = {
        "Protein (g)": (2.1, 5.0), "Fett (g)": (1.0, 3.0),
        "Calcium (mg)": (50.0, 100.0), "Phosphor (mg)": (40.0, 80.0),
        "Zink (mg)": (0.8, 2.0), "Vit A (IE)": (80.0, 450.0), "Vit D (IE)": (8.0, 25.0)
    }
    st.session_state.nut_settings = {n: {"min": defaults.get(n, (0.0, 0.0))[0], "max": defaults.get(n, (0.0, 0.0))[1], "active": (n in defaults)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse (Pathologien & Multi-Einheiten)")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.warning("⚠️ Bitte laden Sie zuerst die Datenbank in Modul 4.")
    st.stop()

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

akt_ration = []

with tab_ref:
    st.info("⚙️ Bedarfswerte pro kg Körpergewicht. Definieren Sie den Toleranzbereich (Min - Max).")
    for group, n_list in NUTRIENT_GROUPS.items():
        with st.expander(group):
            for n in n_list:
                c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
                with c1: st.write(f"**{n}**")
                with c2: st.session_state.nut_settings[n]["min"] = st.number_input(f"Min {n}", value=float(st.session_state.nut_settings[n]["min"]), key=f"min_{n}")
                with c3: st.session_state.nut_settings[n]["max"] = st.number_input(f"Max {n}", value=float(st.session_state.nut_settings[n]["max"]), key=f"max_{n}")
                with c4: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"act_{n}")

with tab_plan:
    col_tier, col_ration = st.columns([1, 2])
    with col_tier:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_gew = st.number_input("Gewicht (kg)", 0.1, 100.0, 11.2)
        p_aktiv = st.slider("Aktivitätsfaktor (Energie)", 0.5, 2.5, 1.0)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        for d in p_krank:
            st.markdown(f'<div class="diagnosis-info"><b>{d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
            
    with col_ration:
        st.subheader("🥣 Ration zusammenstellen")
        sel_names = st.multiselect("Zutaten wählen", st.session_state.futter_archiv["Name"].tolist())
        for name in sel_names:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1: m = st.number_input(f"Menge {name}", 0.0, 5000.0, 100.0, key=f"m_{name}")
            with c2: unit = st.selectbox("Einheit", UNITS, key=f"u_{name}")
            with c3: st.write(f"({f_data['Kat']})")
            akt_ration.append({"data": f_data, "Menge": m, "Einheit": unit})

# --- BERECHNUNG ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0
is_alleinfutter = any(item["data"].get("Alleinfutter?", False) for item in akt_ration)

for item in akt_ration:
    # Hinweis: In der Datenbank sind Werte pro 100g/ml hinterlegt. 
    # Bei Stück/Tablette wird davon ausgegangen, dass 1 Stück = 100g der Daten entspricht, sofern nicht anders definiert.
    faktor = item["Menge"] / 100.0
    total_kcal += (pd.to_numeric(item["data"].get("Energie (kcal)", 0), errors='coerce') or 0) * faktor
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce') or 0
        total_nut[n] += val * faktor

with tab_analyse:
    if is_alleinfutter:
        st.markdown('<div class="alleinfutter-banner">✅ Diese Ration enthält ein bedarfsgerechtes Alleinfutter.</div>', unsafe_allow_html=True)
    
    # Energie-Ampel
    ziel_kcal = (95 * (p_gew**0.75)) * p_aktiv
    e_ratio = (total_kcal / ziel_kcal) * 100 if ziel_kcal > 0 else 0
    e_color = "ueberschuss" if e_ratio > 115 else ("mangel" if e_ratio < 85 else "optimal")
    st.markdown(f'<div class="card {e_color}">Energie: {total_kcal:.1f} / {ziel_kcal:.1f} kcal (Status: {e_ratio:.0f}%)</div>', unsafe_allow_html=True)

    # Nährstoff-Ampeln
    for group, n_list in NUTRIENT_GROUPS.items():
        st.markdown(f'<div class="group-header">{group}</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        for i, n in enumerate(n_list):
            target_min = st.session_state.nut_settings[n]["min"] * p_gew
            target_max = st.session_state.nut_settings[n]["max"] * p_gew
            ist = total_nut[n]
            
            # Ampel-Logik
            status_color = "optimal"
            if st.session_state.nut_settings[n]["active"]:
                if ist < target_min: status_color = "mangel"
                elif target_max > 0 and ist > target_max: status_color = "ueberschuss"
            
            with cols[i % 3]:
                st.markdown(f"""
                <div class="card {status_color}">
                    {n}<br>
                    <span style="font-size: 0.8rem;">Ist: {ist:.2f} | Ziel: {target_min:.1f}-{target_max:.1f}</span>
                </div>
                """, unsafe_allow_html=True)

    # Ca:P Verhältnis
    ca = total_nut.get("Calcium (mg)", 0)
    ph = total_nut.get("Phosphor (mg)", 0)
    if ph > 0:
        ratio = ca / ph
        r_color = "optimal" if 1.1 <= ratio <= 1.5 else "ueberschuss"
        st.markdown(f'<div class="card {r_color}">Calcium-Phosphor-Verhältnis: {ratio:.2f} (Ziel: 1.1 - 1.5)</div>', unsafe_allow_html=True)
