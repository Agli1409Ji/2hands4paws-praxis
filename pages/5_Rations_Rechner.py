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
    .kritisch { border-left: 10px solid #e74c3c; background-color: #fff2f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 15px; font-weight: bold; }
    .diagnosis-info { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba; padding: 10px; border-radius: 5px; margin-bottom: 10px; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# --- 2. KONSTANTEN & DIAGNOSEN MIT INFO-TEXTEN ---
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
    "Gesund": "Keine diätetischen Einschränkungen erforderlich.",
    "IGOR / Gastritis / Sodbrennen": "Fettarme Ration, leicht verdauliche Proteine, mehrere kleine Mahlzeiten über den Tag verteilt, evtl. Rohfaser reduzieren.",
    "Pankreatitis": "Stark fettreduzierte Diät (<12% i.Tr.), hochverdauliches Protein, Verzicht auf bindegewebsreiche Schlachtabfälle und Kauartikel.",
    "EPI (Exokrine Pankreasinsuffizienz)": "Leicht verdauliche Kost, moderater Fettgehalt, zwingende Substitution von Pankreasenzymen zu jeder Mahlzeit.",
    "CNE (Chronische Niereninsuffizienz)": "Phosphorreduktion ist oberste Priorität. Moderater Gehalt an hochwertigem Protein, Erhöhung von Omega-3-Fettsäuren (EPA/DHA).",
    "Lebererkrankung": "Proteinmoderat, hochverdaulich (z.B. Milchprotein/Ei), Kupferreduktion prüfen, Ergänzung von Vitamin B-Komplex und Antioxidantien.",
    "IBD / Futtermittelallergie": "Strikti Ausschlussdiät mit einer bisher unbekannten Proteinquelle (Monoprotein) oder hydrolysiertem Protein.",
    "Herz (DCM/Mitralklappe)": "Natriumarme Fütterung zur Entlastung des Kreislaufs, Prüfung der Taurin- und L-Carnitin-Versorgung.",
    "Struvitsteine": "Harnansäuernde Diät, Reduktion von Magnesium und Phosphor, Förderung der Wasseraufnahme zur Harnverdünnung.",
    "Oxalatsteine": "Vermeidung von oxalatreichen Zutaten, Urin-pH im neutralen Bereich halten, Calcium-Überschüsse vermeiden."
}

# Standard-Richtwerte pro 100g Futtermenge
DEFAULT_100G = {
    "Protein (g)": 6.5, "Fett (g)": 4.0, "Calcium (mg)": 180.0, "Phosphor (mg)": 140.0,
    "Magnesium (mg)": 20.0, "Zink (mg)": 2.5, "Kupfer (mg)": 0.25, "Jod (µg)": 35.0,
    "Vit A (IE)": 200.0, "Vit D (IE)": 20.0, "Vit E (mg)": 2.5
}

if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_100G.get(n, 0.0), "active": (n in DEFAULT_100G)} for n in NUTRIENTS_ALL}

# --- 3. UI ---
st.title("⚖️ Klinische Rationsanalyse (Richtwerte pro 100g)")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.info("⚙️ Richtwerte pro 100g der fertigen Futtermischung.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Richtwert {n}/100g", value=float(st.session_state.nut_settings[n]["val"]), key=f"v_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"a_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Patient")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 20.0)
        p_age = st.selectbox("Altersphase", ["Adult", "Welpe", "Senior", "Trächtigkeit", "Laktation"])
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        
        # ANZEIGE DER INFO-FELDER
        for d in p_krank:
            st.markdown(f'<div class="diagnosis-info"><b>ℹ️ {d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
            
    with c2:
        st.subheader("🥣 Ration")
        if 'futter_archiv' in st.session_state:
            sel = st.multiselect("Zutaten wählen", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                m = st.number_input(f"Menge {s} (g/ml)", 0.0, 5000.0, 100.0, key=f"m_{s}")
                akt_ration.append({"data": f_data, "Menge": m})

# --- 4. BERECHNUNG ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_menge = sum(item["Menge"] for item in akt_ration)

for item in akt_ration:
    faktor = item["Menge"] / 100.0
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce') or 0
        total_nut[n] += val * faktor

with tab_analyse:
    if total_menge > 0:
        st.metric("Gesamtmenge Ration", f"{total_menge:.1f} g")
        
        # Calcium-Phosphor-Verhältnis
        ca = total_nut.get("Calcium (mg)", 0)
        ph = total_nut.get("Phosphor (mg)", 0)
        ratio = ca / ph if ph > 0 else 0
        
        st.markdown(f'<div class="card {"optimal" if 1.1 <= ratio <= 1.4 else "kritisch"}">Ca:P Verhältnis: {ratio:.2f} (Ziel: 1.1 - 1.4)</div>', unsafe_allow_html=True)
        
        cols = st.columns(3)
        for i, n in enumerate([n for n in NUTRIENTS_ALL if st.session_state.nut_settings[n]["active"]]):
            ist = total_nut[n] / (total_menge / 100.0) # Wert pro 100g Ration
            soll = st.session_state.nut_settings[n]["val"]
            status = ist / soll if soll > 0 else 0
            
            color = "optimal" if 0.9 <= status <= 1.2 else "ueberschuss" if status > 1.2 else "mangel"
            with cols[i % 3]:
                st.markdown(f"""
                <div class="card {color}">
                    {n}<br>
                    {ist:.2f} / {soll:.2f}<br>
                    Status: {status*100:.1f}%
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Bitte wählen Sie Zutaten und Mengen aus.")
