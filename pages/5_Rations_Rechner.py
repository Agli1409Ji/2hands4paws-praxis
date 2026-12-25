import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Klinische Analyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; border: 1px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; }
    .mangel { background-color: #f1c40f; }
    .ueberschuss { background-color: #e67e22; }
    .section-header { background-color: #16a085; color: white; padding: 8px; border-radius: 5px; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #ffffff !important; color: #2c3e50 !important; border: 1px solid #34495e; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-DEFINITION ---
NUTRIENTS_ALL = [
    "Protein (g)", "Fett (g)", "Rohfaser (g)", "Rohasche (g)", "Feuchtigkeit (g)", "NfE (g)",
    "Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)",
    "Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)",
    "Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit K (mg)", "Vit C (mg)",
    "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)",
    "Folsäure (mg)", "Niacin (mg)", "Pantothensäure (mg)", "Taurin (mg)",
    "Linolsäure (g)", "Arachidonsäure (g)", "EPA+DHA (mg)"
]

# --- 3. BEDARFSWERTE INITIALISIEREN ---
if 'nut_settings' not in st.session_state:
    # Initialwerte pro MJ metabolische Energie (Standard Adult)
    st.session_state.nut_settings = {
        "Protein (g)": {"val": 5.0, "active": True},
        "Calcium (mg)": {"val": 90.0, "active": True},
        "Phosphor (mg)": {"val": 70.0, "active": True},
        "Zink (mg)": {"val": 2.2, "active": True},
        "Kupfer (mg)": {"val": 0.2, "active": True},
        "Jod (µg)": {"val": 35.0, "active": True},
        "Vit A (IE)": {"val": 110.0, "active": True},
        "Vit D (IE)": {"val": 0.3, "active": True},
        "Vit E (mg)": {"val": 2.0, "active": True},
        "Vit B1 (mg)": {"val": 0.1, "active": True},
        "Taurin (mg)": {"val": 20.0, "active": True}
    }
    # Restliche auf inaktiv setzen
    for n in NUTRIENTS_ALL:
        if n not in st.session_state.nut_settings:
            st.session_state.nut_settings[n] = {"val": 0.0, "active": False}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Experten-Check")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Datenbank leer. Bitte in Modul 4 Daten laden.")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration planen", "📊 Experten-Analyse", "⚙️ Bedarf & Parameter"])

# --- TAB 3: PARAMETER-STEUERUNG ---
with tab_ref:
    st.subheader("⚙️ Bedarfs-Einstellungen & Sichtbarkeit")
    phase = st.selectbox("Voreinstellung Lebensphase", ["Adult", "Welpe", "Sport", "Trächtigkeit"])
    if st.button("Voreinstellung anwenden"):
        if phase == "Welpe":
            st.session_state.nut_settings["Protein (g)"]["val"] = 8.5
            st.session_state.nut_settings["Calcium (mg)"]["val"] = 210.0
        elif phase == "Adult":
            st.session_state.nut_settings["Protein (g)"]["val"] = 5.0
            st.session_state.nut_settings["Calcium (mg)"]["val"] = 90.0
        st.success(f"Werte für {phase} geladen.")

    st.write("Wählen Sie aus, welche Nährstoffe analysiert werden sollen:")
    cols = st.columns(3)
    for idx, n in enumerate(NUTRIENTS_ALL):
        with cols[idx % 3]:
            st.session_state.nut_settings[n]["active"] = st.checkbox(f"Analyse: {n}", value=st.session_state.nut_settings[n]["active"])
            st.session_state.nut_settings[n]["val"] = st.number_input(f"Bedarf {n} (pro MJ)", value=float(st.session_state.nut_settings[n]["val"]), format="%.4f")

# --- TAB 1: RATIONSPLANUNG ---
with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Patientenprofil")
        p_name = st.text_input("Name", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_sex = st.radio("Geschlecht", ["Männlich", "Weiblich"], horizontal=True)
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.5, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE (Niere)", "Herzinsuffizienz", "Adipositas", "Allergie", "IBD"])
        
        if "CNE (Niere)" in p_krank:
            st.info("💡 Info: Phosphorreduktion und hochwertige Proteine anstreben.")
        if "Herzinsuffizienz" in p_krank:
            st.info("💡 Info: Natriumzufuhr moderat halten.")

    with c2:
        st.subheader("🥣 Komponenten")
        sel_names = st.multiselect("Zutaten auswählen", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for name in sel_names:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            col_m, col_e = st.columns([2, 1])
            with col_m: m = st.number_input(f"{name}", 0.0, 5000.0, 100.0, key=f"m_{name}")
            with col_e: e = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tablette"], key=f"e_{name}")
            akt_ration.append({"data": f_data, "Menge": m})

# --- BERECHNUNGS-LOGIK ---
# Energiebedarf
stoff_gew = p_gew**0.75
base_kcal = 95 if p_art == "Hund" else 75
if p_kastriert == "Ja": base_kcal *= 0.85
target_kcal = base_kcal * stoff_gew * p_aktiv
target_mj = target_kcal * 0.004184

# Rations-Summe
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_nut["Energie (kcal)"] = 0.0
is_alleinfutter = False

for item in akt_ration:
    faktor = item["Menge"] / 100.0
    if item["data"].get("Alleinfutter?", False): is_alleinfutter = True
    total_nut["Energie (kcal)"] += (item["data"].get("Energie (kcal)", 0.0) * faktor)
    for n in NUTRIENTS_ALL:
        total_nut[n] += (item["data"].get(n, 0.0) * faktor)

# --- TAB 2: ANALYSE ---
with tab_ampel:
    st.header(f"Ergebnis für {p_name}")
    if is_alleinfutter:
        st.success("✅ Diese Ration enthält ein bedarfsgerechtes Alleinfutter.")
    
    # 1. ESSENTIELLE WERTE
    st.markdown("<div class='section-header'>⭐ Essentielle Versorgung (Bedarfsdeckung)</div>", unsafe_allow_html=True)
    cols = st.columns(3)
    col_idx = 0
    
    for n in NUTRIENTS_ALL:
        if st.session_state.nut_settings[n]["active"] and st.session_state.nut_settings[n]["val"] > 0:
            target = st.session_state.nut_settings[n]["val"] * target_mj
            ist = total_nut[n]
            ratio = ist / target if target > 0 else 0
            
            # Farbe bestimmen
            status_class = "optimal"
            if ratio < 0.9: status_class = "mangel"
            if ratio > 1.3: status_class = "ueberschuss"
            if ratio < 0.5 or ratio > 2.0: status_class = "kritisch"
            
            with cols[col_idx % 3]:
                st.markdown(f"""
                <div class='card {status_class}'>
                    {n}<br>
                    {round(ist, 2)} / {round(target, 2)}<br>
                    Status: {int(ratio*100)}%
                </div>
                """, unsafe_allow_html=True)
                # Expertentipp
                advice = "Wert optimal."
                if ratio < 0.9: advice = f"⚠️ Mangel: Erhöhen Sie Komponenten mit viel {n}."
                if ratio > 1.3: advice = f"❗ Überschuss: Reduzieren Sie die Zufuhr von {n}."
                st.markdown(f"<div class='advice-box'>💡 {advice}</div>", unsafe_allow_html=True)
            col_idx += 1

    # 2. CALCIUM-PHOSPHOR VERHÄLTNIS
    st.markdown("<div class='section-header'>⚖️ Mineralstoff-Verhältnis</div>", unsafe_allow_html=True)
    ca = total_nut["Calcium (mg)"]
    ph = total_nut["Phosphor (mg)"]
    ratio_cp = round(ca / ph, 2) if ph > 0 else 0
    cp_color = "#2ecc71" if 1.1 <= ratio_cp <= 1.4 else "#e67e22"
    st.metric("Ca:P Verhältnis", f"{ratio_cp} : 1", delta="Optimal: 1.1 - 1.4", delta_color="normal")

    # 3. WEITERE PARAMETER
    st.markdown("<div class='section-header'>📊 Weitere Parameter (Informativ)</div>", unsafe_allow_html=True)
    st.write("Diese Werte sind in der Ration enthalten, aber nicht als essentielles Ziel aktiviert:")
    other_vals = {n: round(total_nut[n], 2) for n in NUTRIENTS_ALL if not st.session_state.nut_settings[n]["active"] and total_nut[n] > 0}
    st.write(other_vals)
