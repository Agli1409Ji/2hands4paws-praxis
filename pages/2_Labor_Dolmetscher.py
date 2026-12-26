import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    .report-card { background-color: #ffffff; padding: 25px; border-radius: 10px; color: #000; border: 1px solid #eee; }
    .status-normal { color: #27ae60; font-weight: bold; }
    .status-hoch { color: #c0392b; font-weight: bold; }
    .status-niedrig { color: #2980b9; font-weight: bold; }
    @media print {
        header, footer, [data-testid="stSidebar"], .stButton, .no-print { display: none !important; }
        .main { background-color: white !important; padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. PARAMETER-DEFINITIONEN (ERWEITERT) ---
LAB_DATA = {
    "🔴 Blutbild (Groß)": {
        "Erythrozyten (RBC)": {"unit": "T/l", "ref": "5.5 - 8.5", "desc": "Sauerstofftransport"},
        "Hämoglobin (HGB)": {"unit": "g/dl", "ref": "15 - 19", "desc": "Roter Blutfarbstoff"},
        "Hämatokrit (HCT)": {"unit": "%", "ref": "44 - 52", "desc": "Fließeigenschaft des Blutes"},
        "Leukozyten (WBC)": {"unit": "G/l", "ref": "6 - 12", "desc": "Weiße Blutkörperchen (Immunabwehr)"},
        "Thrombozyten (PLT)": {"unit": "G/l", "ref": "150 - 500", "desc": "Blutplättchen (Gerinnung)"},
        "Retikulozyten": {"unit": "G/l", "ref": "< 60", "desc": "Junge rote Blutkörperchen"},
        "Neutrophile": {"unit": "%", "ref": "60 - 75", "desc": "Bakterielle Infektionsabwehr"},
        "Lymphozyten": {"unit": "%", "ref": "12 - 30", "desc": "Virusabwehr / Immunantwort"},
        "Monozyten": {"unit": "%", "ref": "3 - 9", "desc": "Fresszellen (chron. Entzündungen)"},
        "Eosinophile": {"unit": "%", "ref": "2 - 10", "desc": "Parasiten / Allergien"},
    },
    "🧪 Organprofile (IDEXX/Laboklin)": {
        "SDMA (Niere)": {"unit": "µg/dl", "ref": "0 - 14", "desc": "Frühwert für Nierenfunktion"},
        "Kreatinin": {"unit": "mg/dl", "ref": "0.5 - 1.5", "desc": "Nierenfiltrationsleistung"},
        "Harnstoff (Urea)": {"unit": "mg/dl", "ref": "10 - 30", "desc": "Nierenwert / Eiweißstoffwechsel"},
        "ALT (GPT)": {"unit": "U/l", "ref": "< 100", "desc": "Leberwert (Zellschaden)"},
        "GLDH": {"unit": "U/l", "ref": "< 10", "desc": "Leberwert (schwerer Schaden)"},
        "Alkalische Phosphatase (AP)": {"unit": "U/l", "ref": "< 212", "desc": "Leber/Gallenabfluss/Knochen"},
        "Bilirubin gesamt": {"unit": "mg/dl", "ref": "< 0.3", "desc": "Gallenfarbstoff (Gelbsucht-Check)"},
        "Glukose": {"unit": "mg/dl", "ref": "70 - 120", "desc": "Blutzucker"},
        "Fruktosamine": {"unit": "µmol/l", "ref": "200 - 370", "desc": "Langzeitzucker (Diabetes)"},
        "Gesamteiweiß": {"unit": "g/dl", "ref": "5.5 - 7.5", "desc": "Proteinstatus / Hydratation"},
        "Albumin": {"unit": "g/dl", "ref": "2.3 - 4.0", "desc": "Wichtigstes Transportprotein"},
    },
    "🩺 Spezial- & Hormonwerte": {
        "Spezifische Pankreaslipase (cPL/fPL)": {"unit": "µg/l", "ref": "< 200", "desc": "Bauchspeicheldrüsen-Entzündung"},
        "NT-proBNP": {"unit": "pmol/l", "ref": "< 900", "desc": "Herzmuskel-Dehnung (Herz-Check)"},
        "TLI": {"unit": "µg/l", "ref": "5 - 35", "desc": "Bauchspeicheldrüsen-Insuffizienz (EPI)"},
        "T4 (Gesamtthyroxin)": {"unit": "µg/dl", "ref": "1.3 - 4.5", "desc": "Schilddrüsenhormon"},
        "TSH": {"unit": "ng/ml", "ref": "< 0.5", "desc": "Steuerungshormon Schilddrüse"},
        "Cortisol": {"unit": "µg/dl", "ref": "1.0 - 5.0", "desc": "Nebennieren-Hormon (Stress)"},
        "Vitamin B12 (Cobalamin)": {"unit": "pg/ml", "ref": "300 - 800", "desc": "Darmaufnahme / Vitaminspeicher"},
        "Folsäure": {"unit": "ng/ml", "ref": "4 - 15", "desc": "Bakterielle Fehlbesiedlung Darm"},
    }
}

# --- 3. LOGIK FÜR AUSWERTUNG ---
def get_status(val, ref_str):
    try:
        parts = ref_str.split('-')
        if len(parts) == 2:
            low, high = float(parts[0]), float(parts[1])
            if val < low: return "Niedrig", "status-niedrig"
            if val > high: return "Hoch", "status-hoch"
        elif '<' in ref_str:
            high = float(ref_str.replace('<', '').strip())
            if val > high: return "Hoch", "status-hoch"
        return "Normal", "status-normal"
    except: return "Check", "status-normal"

# --- 4. UI ---
st.title("🩺 Klinischer Labor-Dolmetscher & Befundanalyse")

if 'lab_results' not in st.session_state:
    st.session_state.lab_results = {}

tab1, tab2, tab3 = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📋 Besitzer-Auswertung (Druck)"])

with tab1:
    st.info("Setzen Sie das Häkchen bei den Werten, die im Befund vorliegen.")
    for category, params in LAB_DATA.items():
        with st.expander(category, expanded=True):
            for p, meta in params.items():
                c1, c2, c3, c4 = st.columns([0.1, 2, 1, 1.5])
                active = c1.checkbox("", key=f"active_{p}")
                c2.write(f"**{p}** ({meta['unit']})")
                val = c3.number_input("Wert", key=f"val_{p}", step=0.1)
                c4.caption(f"Ref: {meta['ref']}")
                
                if active:
                    status, css = get_status(val, meta['ref'])
                    st.session_state.lab_results[p] = {"val": val, "unit": meta['unit'], "ref": meta['ref'], "status": status, "css": css, "desc": meta['desc']}
                else:
                    st.session_state.lab_results.pop(p, None)

with tab2:
    st.subheader("🛡️ Allergiescan & Unverträglichkeiten")
    allergien = ["Rind", "Lamm", "Huhn", "Pute", "Ente", "Weizen", "Mais", "Reis", "Kartoffel", "Soja", "Milch"]
    st.session_state.active_allergies = {}
    for a in allergien:
        c1, c2, c3 = st.columns([0.1, 1, 2])
        if c1.checkbox("", key=f"all_act_{a}"):
            res = c3.selectbox("Ergebnis", ["Negativ (0)", "Geringgradig (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"all_res_{a}")
            st.session_state.active_allergies[a] = res

with tab3:
    st.header("📋 Laborbericht für Tierbesitzer")
    c1, c2 = st.columns(2)
    t_name = c1.text_input("Name des Tieres", "Bello")
    h_name = c2.text_input("Besitzer", "Halter-Name")
    empfehlung = st.text_area("Therapeutische Empfehlung / Interpretation", "Die Werte deuten auf...")

    if st.button("🖨️ Druckansicht vorbereiten"):
        st.write("---")
        st.markdown(f"### Laborbefund-Interpretation für: **{t_name}**")
        st.write(f"Datum: {date.today().strftime('%d.%m.%Y')} | Erstellt von: 2 HANDS 4 PAWS")
        
        if st.session_state.lab_results:
            st.markdown("#### 🔍 Auffällige & Untersuchte Organparameter")
            for p, d in st.session_state.lab_results.items():
                st.markdown(f"**{p}**: {d['val']} {d['unit']} → <span class='{d['css']}'>{d['status']}</span> (Normal: {d['ref']})  \n*{d['desc']}*", unsafe_allow_html=True)
        
        if st.session_state.active_allergies:
            st.markdown("#### 🛡️ Allergie-Status")
            for a, res in st.session_state.active_allergies.items():
                st.write(f"• **{a}**: {res}")
        
        st.info(f"**Empfehlung:** {empfehlung}")
        st.caption("Hinweis: Diese Interpretation ersetzt keine tierärztliche Diagnose.")
        st.markdown('<div class="no-print">Tipp: Nutzen Sie Strg+P zum Drucken</div>', unsafe_allow_html=True)
