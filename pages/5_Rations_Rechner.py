import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsanalyse", layout="wide")

st.markdown("""
<style>
    /* Helle Karten für maximale Lesbarkeit */
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #000000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .kritisch { border-left: 10px solid #e74c3c; background-color: #fff2f2; }
    
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #f8f9fa !important; color: #2c3e50 !important; border: 1px solid #dee2e6; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-DATEN ---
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
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten, evtl. weniger Rohfaser.",
    "Pankreatitis": "Stark fettreduziert (< 10-12% i.Tr.), hochverdauliches Protein, keine Kauartikel.",
    "EPI (Exokrine Pankreasinsuffizienz)": "Leicht verdaulich, fettmoderat, Enzymzugabe erforderlich.",
    "CNE (Niereninsuffizienz)": "Phosphorreduziert, hochwertiges Protein in moderater Menge, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, hochverdaulich, Kupferreduktion prüfen, Vit B Komplex.",
    "IBD / Chron. Durchfall": "Monoprotein, hypoallergen, evtl. fettreduziert, lösliche Fasern.",
    "Herz (Mitralklappe/DCM)": "Natriumarm, Taurin & L-Carnitin prüfen, Omega-3 Fettsäuren.",
    "Urolithe (Struvit/Oxalat)": "Mineralstoffoptimiert, Harn-pH beachten, Wasseraufnahme steigern."
}

# --- 3. INITIALISIERUNG ---
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": 100.0, "active": True} for n in NUTRIENTS_ALL}
    # Beispielhafte Startwerte (MJ-Basis)
    st.session_state.nut_settings["Protein (g)"]["val"] = 5.0
    st.session_state.nut_settings["Calcium (mg)"]["val"] = 90.0
    st.session_state.nut_settings["Phosphor (mg)"]["val"] = 70.0
    st.session_state.nut_settings["Zink (mg)"]["val"] = 2.2
    st.session_state.nut_settings["Kupfer (mg)"]["val"] = 0.2
    st.session_state.nut_settings["Jod (µg)"]["val"] = 35.0
    st.session_state.nut_settings["Vit A (IE)"]["val"] = 110.0
    st.session_state.nut_settings["Vit D (IE)"]["val"] = 0.3

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Diätetik")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Datenbank leer! Bitte in Modul 4 Daten laden.")
    st.stop()

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Ration planen", "📊 Experten-Analyse", "⚙️ Bedarfs-Parameter"])

with tab_ref:
    st.subheader("Bedarfswerte pro MJ metabolisierbarer Energie")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([3, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Faktor für {n}", value=float(st.session_state.nut_settings[n]["val"]), key=f"ref_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.toggle("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"tog_{n}")

with tab_plan:
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_sex = st.selectbox("Geschlecht", ["Männlich", "Weiblich"])
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_phase = st.selectbox("Lebensphase", ["Adult", "Welpe/Wachstum", "Senior", "Sport", "Trächtigkeit", "Laktation"])
        p_diag = st.selectbox("Diagnose", list(DIAGNOSES.keys()))
        st.info(f"**Diätetik-Info:** {DIAGNOSES[p_diag]}")
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.1)
    
    with col_b:
        st.subheader("🥣 Komponenten")
        selected = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for s in selected:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            c1, c2, c3 = st.columns([2, 1, 1])
            with c1: st.write(f"**{s}**")
            with c2: menge = st.number_input("Menge", 0.0, 5000.0, 100.0, key=f"m_{s}")
            with c3: einheit = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tablette"], key=f"e_{s}")
            akt_ration.append({"data": f_data, "Menge": menge, "Einheit": einheit})

# --- BERECHNUNG ---
stoff_gew = p_gew**0.75
base_kcal = 95 if p_art == "Hund" else 75
if p_kastriert == "Ja": base_kcal *= 0.85
if p_phase == "Welpe/Wachstum": base_kcal *= 1.5
if p_phase == "Sport": base_kcal *= 1.3

ziel_kcal = base_kcal * stoff_gew * p_aktiv
ziel_mj = ziel_kcal * 0.004184

total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
is_allein = False

for item in akt_ration:
    # Umrechnungsfaktoren
    m_val = item["Menge"]
    if item["Einheit"] == "Tropfen": m_val *= 0.05
    if item["Einheit"] == "Tablette": m_val *= 1.0
    
    faktor = m_val / 100.0
    if item["data"].get("Alleinfutter?", False): is_allein = True
    
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce')
        if not pd.isna(val):
            total_nut[n] += (val * faktor)

# --- ANALYSE ---
with tab_analyse:
    st.subheader(f"Ergebnis für {p_name}")
    if is_allein: st.success("✅ Diese Ration enthält ein bedarfsgerechtes Alleinfutter.")
    
    # Ca:P Verhältnis
    ca = total_nut.get("Calcium (mg)", 0)
    ph = total_nut.get("Phosphor (mg)", 1) # Vermeide /0
    if ph > 0:
        ratio = round(ca / ph, 2)
        st.metric("Calcium-Phosphor-Verhältnis", f"{ratio} : 1", delta="Ziel: 1.1 - 1.4", delta_color="normal")

    st.markdown("<div class='section-header'>Essentielle Versorgung</div>", unsafe_allow_html=True)
    cols = st.columns(3)
    idx = 0
    
    for n in NUTRIENTS_ALL:
        if not st.session_state.nut_settings[n]["active"]: continue
        
        ist = total_nut[n]
        soll = st.session_state.nut_settings[n]["val"] * ziel_mj
        
        # Sicherheitscheck
        if soll <= 0: soll = 1.0
        prozent = int((ist / soll) * 100)
        
        status_class = "optimal"
        if prozent < 90: status_class = "mangel"
        elif prozent > 150: status_class = "ueberschuss"
        if prozent < 50 or prozent > 300: status_class = "kritisch"
        
        with cols[idx % 3]:
            st.markdown(f"""
            <div class='card {status_class}'>
                {n}<br>
                <small>{round(ist, 2)} / {round(soll, 2)}</small><br>
                Status: {prozent}%
            </div>
            """, unsafe_allow_html=True)
            if prozent < 90: st.markdown(f"<div class='advice-box'>💡 Mangel: Zufuhr von {n} erhöhen.</div>", unsafe_allow_html=True)
            elif prozent > 150: st.markdown(f"<div class='advice-box'>⚠️ Überschuss: {n} reduzieren.</div>", unsafe_allow_html=True)
        idx += 1
