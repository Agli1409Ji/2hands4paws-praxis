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
    "🥩 Makros, Energie & Aminos": ["Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)", "Taurin (mg)"],
    "🦴 Mineralstoffe": ["Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)"],
    "🧪 Spurenelemente": ["Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)"],
    "💊 Vitamine": ["Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)", "Pantothensäure (mg)", "Niacin (mg)"]
}
NUTRIENTS_ALL = [item for sublist in NUTRIENT_GROUPS.values() for item in sublist]

DIAGNOSES = {
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis / Sodbrennen": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten.",
    "Pankreatitis (akut/chronisch)": "Stark fettreduziert (<12% i.Tr.), hochverdaulich, keine Bindegewebe.",
    "EPI (Pankreasinsuffizienz)": "Leicht verdaulich, fettmoderat, zwingende Enzymsubstitution.",
    "CNE (Niereninsuffizienz)": "Phosphorreduktion, moderates hochwertiges Protein, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion prüfen, Vit B Komplex.",
    "IBD / Allergie": "Monoprotein / Ausschlussdiät, leicht verdaulich.",
    "Herz (DCM/Mitralklappe)": "Natriumarm, Taurin & Carnitin prüfen.",
    "Struvitsteine": "Harnansäuernd, Magnesium- & Phosphorreduziert.",
    "Oxalatsteine": "Urin-pH neutral, Calcium/Oxalat-Management.",
    "Diabetes Mellitus": "Stärkearm, faserreich, konstante Fütterungszeiten.",
    "Adipositas": "Kalorienreduziert, hoher Faseranteil zur Sättigung."
}

LIFE_STAGES = ["Welpe / Wachstum", "Junghund", "Adult (Erhaltung)", "Senior", "Trächtig", "Laktierend", "Sport / Hohe Leistung"]
UNITS = ["g", "ml", "Stück", "Tablette", "Messlöffel", "Esslöffel", "Teelöffel"]

# --- 3. SESSION STATE ---
if 'nut_settings' not in st.session_state:
    defaults = {
        "Protein (g)": (2.1, 5.5), "Fett (g)": (1.0, 3.5), "Taurin (mg)": (10.0, 50.0),
        "Calcium (mg)": (50.0, 120.0), "Phosphor (mg)": (40.0, 95.0),
        "Zink (mg)": (0.8, 2.5), "Vit A (IE)": (80.0, 500.0), "Vit D (IE)": (8.0, 30.0)
    }
    st.session_state.nut_settings = {n: {"min": defaults.get(n, (0.0, 0.0))[0], "max": defaults.get(n, (0.0, 0.0))[1], "active": (n in defaults)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse (Hund & Katze)")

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
    col_t, col_r = st.columns([1, 2])
    
    with col_t:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Tiername", "Jinny")
        p_art = st.radio("Tierart", ["Hund", "Katze"], horizontal=True)
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_kastriert = st.checkbox("Kastriert")
        p_gew = st.number_input("Gewicht (kg)", 0.1, 120.0, 15.0)
        p_phase = st.selectbox("Lebensphase / Bedarfsgruppe", LIFE_STAGES)
        p_krank = st.multiselect("Diagnosen / Erkrankungen", list(DIAGNOSES.keys()))
        
        for d in p_krank:
            st.markdown(f'<div class="diagnosis-info"><b>{d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
            
    with col_r:
        st.subheader("🥣 Ration zusammenstellen")
        sel_items = st.multiselect("Zutaten wählen", st.session_state.futter_archiv["Name"].tolist())
        
        for name in sel_items:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            r1, r2 = st.columns([2, 1])
            with r1: m = st.number_input(f"Menge für {name}", 0.0, 5000.0, 100.0, key=f"m_{name}")
            with r2: u = st.selectbox(f"Einheit", UNITS, key=f"u_{name}")
            akt_ration.append({"data": f_data, "Menge": m, "Einheit": u})

# --- BERECHNUNG ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0
is_alleinfutter = False

for item in akt_ration:
    # Umrechnung: Wir gehen davon aus, dass 100g/ml in der DB hinterlegt sind. 
    # Sondereinheiten wie Stück/Tab müssen in der DB ebenfalls pro 100 Einheiten definiert sein oder hier skaliert werden.
    menge = item["Menge"]
    faktor = menge / 100.0
    
    if item["data"].get("Alleinfutter?", False):
        is_alleinfutter = True
    
    total_kcal += (pd.to_numeric(item["data"].get("Energie (kcal)", 0), errors='coerce') or 0) * faktor
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce') or 0
        total_nut[n] += val * faktor

with tab_analyse:
    if is_alleinfutter:
        st.markdown('<div class="alleinfutter-banner">✅ Diese Ration enthält ein als bedarfsdeckend markiertes Alleinfutter.</div>', unsafe_allow_html=True)

    # Energie-Check
    target_kcal = 1.0 # Platzhalter für individuelle Energieberechnung (z.B. nach NRC)
    # Vereinfacht: 0.4 MJ * kg^0.75
    target_kcal = 95 * (p_gew**0.75)
    e_status = "optimal" if 0.9 <= (total_kcal/target_kcal) <= 1.1 else ("mangel" if (total_kcal/target_kcal) < 0.9 else "ueberschuss")
    
    st.markdown(f'<div class="card {e_status}">Energie: {total_kcal:.1f} / Ziel ca. {target_kcal:.1f} kcal</div>', unsafe_allow_html=True)
    
    # Calcium-Phosphor Verhältnis
    if total_nut["Phosphor (mg)"] > 0:
        ca_p = total_nut["Calcium (mg)"] / total_nut["Phosphor (mg)"]
        cp_status = "optimal" if 1.1 <= ca_p <= 1.5 else "ueberschuss"
        st.markdown(f'<div class="card {cp_status}">Ca:P Verhältnis: {ca_p:.2f} (Ziel: 1.1 - 1.4)</div>', unsafe_allow_html=True)

    for group, n_list in NUTRIENT_GROUPS.items():
        st.markdown(f'<div class="group-header">{group}</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        for i, n in enumerate(n_list):
            if st.session_state.nut_settings[n]["active"]:
                target_min = st.session_state.nut_settings[n]["min"] * p_gew
                target_max = st.session_state.nut_settings[n]["max"] * p_gew
                val = total_nut[n]
                
                status = "optimal"
                if val < target_min: status = "mangel"
                elif val > target_max and target_max > 0: status = "ueberschuss"
                
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="card {status}">
                        {n}<br>
                        <span style="font-size: 0.8rem;">Ist: {val:.2f} | Ziel: {target_min:.1f}-{target_max:.1f}</span>
                    </div>
                    """, unsafe_allow_html=True)
