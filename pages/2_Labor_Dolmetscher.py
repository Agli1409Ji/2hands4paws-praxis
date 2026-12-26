import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    .report-box { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background-color: #ffffff; color: black; margin-bottom: 20px; }
    .status-up { color: #e74c3c; font-weight: bold; }
    .status-down { color: #3498db; font-weight: bold; }
    .status-ok { color: #2ecc71; }
    .stCheckbox label { color: black !important; font-weight: 500 !important; }
    @media print {
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print, header { display: none !important; }
        .main { padding: 0 !important; background-color: white !important; }
        .report-box { border: 1px solid #eee; padding: 15px; page-break-inside: avoid; }
        html, body { height: auto !important; overflow: visible !important; margin: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. KOMPLETTE DATENSTRUKTUR (LABOKLIN/IDEXX STANDARD) ---
LAB_DATA = {
    "Großes Blutbild": {
        "Erythrozyten": {"unit": "T/l", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen.", "natur": "Eisen, Vit B12."},
        "Hämoglobin": {"unit": "g/dl", "ref": [12, 18], "info": "Blutfarbstoff.", "natur": "Sauerstoffversorgung."},
        "Hämatokrit": {"unit": "l/l", "ref": [0.37, 0.55], "info": "Zellanteil.", "natur": "Hydratation."},
        "MCV": {"unit": "fl", "ref": [60, 77], "info": "Zellvolumen.", "natur": "B-Vitamine."},
        "MCHC": {"unit": "g/dl", "ref": [32, 36], "info": "Hb-Sättigung.", "natur": "Eisenstatus."},
        "Leukozyten": {"unit": "G/l", "ref": [6, 12], "info": "Weiße Blutkörperchen.", "natur": "Immunsystem."},
        "Thrombozyten": {"unit": "G/l", "ref": [150, 500], "info": "Blutplättchen.", "natur": "Gerinnung."}
    },
    "Differentialblutbild": {
        "Neutrophile abs.": {"unit": "G/l", "ref": [3.0, 9.0], "info": "Akute Abwehr.", "natur": "Propolis."},
        "Lymphozyten abs.": {"unit": "G/l", "ref": [1.0, 3.6], "info": "Chron. Infekt/Stress.", "natur": "Echinacea."},
        "Monozyten abs.": {"unit": "G/l", "ref": [0.04, 0.5], "info": "Fresszellen.", "natur": "Entzündungshemmung."},
        "Eosinophile abs.": {"unit": "G/l", "ref": [0.1, 0.6], "info": "Allergie/Parasiten.", "natur": "Darmkur."},
        "Basophile abs.": {"unit": "G/l", "ref": [0, 0.04], "info": "Allergie.", "natur": "Histaminsenkung."}
    },
    "Entzündungswerte": {
        "CRP (Hund)": {"unit": "mg/l", "ref": [0, 10], "info": "Akute Phase.", "natur": "Hagebutte, Weihrauch."},
        "SAA (Katze/Pferd)": {"unit": "µg/ml", "ref": [0, 5], "info": "Akute Phase.", "natur": "Omega-3 Fettsäuren."}
    },
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Eiweißabbau.", "natur": "Lespedeza, Solidago."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Nierenfilter.", "natur": "Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Frühmarker.", "natur": "Nierendiät."},
        "Phosphat": {"unit": "mmol/l", "ref": [0.7, 1.6], "info": "Nierenausscheidung.", "natur": "Phosphatbinder."}
    },
    "Leber & Pankreas": {
        "ALT (GPT)": {"unit": "U/L", "ref": [5, 100], "info": "Leberenzym.", "natur": "Mariendistel."},
        "ALKP (AP)": {"unit": "U/L", "ref": [10, 150], "info": "Galle/Knochen.", "natur": "Löwenzahn."},
        "GLDH": {"unit": "U/L", "ref": [0, 10], "info": "Leberzelle.", "natur": "Leberkur."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Galle.", "natur": "Schafgarbe."},
        "Amylase": {"unit": "U/L", "ref": [300, 1500], "info": "Bauchspeicheldrüse.", "natur": "Schonkost."},
        "Lipase": {"unit": "U/L", "ref": [0, 300], "info": "Fettverdauung.", "natur": "Pankreasenzyme."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Spez. Pankreaslipase.", "natur": "Vitamin B12."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "EPI-Marker.", "natur": "Enzymsubstitution."}
    },
    "Herz & Muskel": {
        "proBNP": {"unit": "pmol/l", "ref": [0, 900], "info": "Herzbelastung.", "natur": "Weißdorn."},
        "CK (Kreatinkinase)": {"unit": "U/L", "ref": [0, 200], "info": "Muskelwert.", "natur": "Magnesium."},
        "LDH": {"unit": "U/L", "ref": [0, 450], "info": "Zellschaden.", "natur": "Antioxidantien."}
    },
    "Stoffwechsel & Elektrolyte": {
        "Glukose": {"unit": "mg/dL", "ref": [70, 120], "info": "Zucker.", "natur": "Heidelbeerblätter."},
        "Fruktosamin": {"unit": "µmol/L", "ref": [200, 340], "info": "Langzeitzucker.", "natur": "Ernährung prüfen."},
        "Cholesterin": {"unit": "mg/dL", "ref": [100, 300], "info": "Blutfett.", "natur": "Lecithin."},
        "Triglyzeride": {"unit": "mg/dL", "ref": [20, 150], "info": "Fette.", "natur": "Bewegung."},
        "Natrium": {"unit": "mmol/l", "ref": [140, 155], "info": "Elektrolyt.", "natur": "Salzhalt prüfen."},
        "Kalium": {"unit": "mmol/l", "ref": [3.5, 5.1], "info": "Herz/Muskel.", "natur": "Nierenprüfung."},
        "Calcium": {"unit": "mmol/l", "ref": [2.3, 3.0], "info": "Mineral.", "natur": "Darmresorption."}
    },
    "Hormone & Vitamine": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.5, 4.0], "info": "Schilddrüse.", "natur": "Seealgenmehl."},
        "T3": {"unit": "ng/ml", "ref": [0.2, 2.0], "info": "Aktives Hormon.", "natur": "Selenspiegel."},
        "TSH": {"unit": "ng/ml", "ref": [0, 0.5], "info": "Hypophyse.", "natur": "Schilddrüsen-Check."},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 5], "info": "Nebenniere.", "natur": "Ashwagandha (bei Stress)."},
        "Vitamin B12": {"unit": "pg/ml", "ref": [300, 800], "info": "Darm/Leber.", "natur": "Substitution B12."},
        "Folsäure": {"unit": "ng/ml", "ref": [5, 15], "info": "Darmflora.", "natur": "Darmaufbau."}
    }
}

ALLERGIE_DATA = {
    "Gruppe: Futtermittel": ["Rind", "Huhn", "Lamm", "Schwein", "Ente", "Pute", "Fisch", "Ei", "Weizen", "Mais", "Reis", "Soya", "Kartoffel", "Milchprotein"],
    "Gruppe: Milben & Pilze": ["Hausstaubmilbe", "Vorratsmilbe", "Acarus siro", "Tyrophagus", "Malassezien", "Aspergillus", "Alternaria"],
    "Gruppe: Pollen & Gräser": ["Birke", "Hasel", "Erle", "Beifuß", "Wegerich", "Ampfer", "Gräser-Mix", "Roggen"],
    "Gruppe: Insekten": ["Flohspeichel", "Biene", "Wespe", "Stechmücke", "Gnitzen", "Wadenstecher"]
}

# --- 3. APP LOGIK ---
tabs = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📑 Besitzer-Auswertung (Druck)"])

# --- TAB 1: LABORWERTE ---
with tabs[0]:
    st.header("📋 Tier- & Halterprofil")
    c1, c2, c3 = st.columns(3)
    besitzer = c1.text_input("Name des Besitzers", "")
    tier_name = c2.text_input("Name des Tieres", "")
    tierart = c3.selectbox("Tierart", ["Hund", "Katze", "Pferd", "Kaninchen", "Meerschweinchen"])
    
    c4, c5, c6 = st.columns(3)
    alter = c4.text_input("Alter", "")
    geschlecht = c5.selectbox("Geschlecht", ["Männlich", "Weiblich"])
    status = c6.selectbox("Status", ["Intakt", "Kastriert"])
    
    st.divider()
    st.subheader("🧪 Klinische Parameter")
    
    if 'lab_results' not in st.session_state:
        st.session_state.lab_results = {}

    for cat, params in LAB_DATA.items():
        with st.expander(f"🔹 {cat}", expanded=False):
            for p_name, p_data in params.items():
                col_check, col_val, col_min, col_max = st.columns([2, 2, 1, 1])
                
                is_active = col_check.checkbox(f"{p_name} ({p_data['unit']})", key=f"check_{p_name}")
                
                if is_active:
                    val = col_val.number_input("Messwert", value=0.0, step=0.1, key=f"val_{p_name}")
                    ref_min = col_min.number_input("Ref Min", value=float(p_data['ref'][0]), step=0.1, key=f"min_{p_name}")
                    ref_max = col_max.number_input("Ref Max", value=float(p_data['ref'][1]), step=0.1, key=f"max_{p_name}")
                    
                    st.session_state.lab_results[p_name] = {
                        "val": val, "min": ref_min, "max": ref_max, "cat": cat,
                        "info": p_data['info'], "natur": p_data['natur']
                    }
                elif p_name in st.session_state.lab_results:
                    del st.session_state.lab_results[p_name]

    st.divider()
    anmerkung_klinik = st.text_area("✍️ Eigene fachliche Anmerkungen (Klinik)", key="anm_klinik")

# --- TAB 2: ALLERGIESCAN ---
with tabs[1]:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    if 'allergie_results' not in st.session_state:
        st.session_state.allergie_results = {}

    for gruppe, stoffe in ALLERGIE_DATA.items():
        st.markdown(f"### {gruppe}")
        cols = st.columns(2)
        for i, stoff in enumerate(stoffe):
            col = cols[i % 2]
            res = col.selectbox(f"{stoff}", ["Keine Reaktion", "Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"alg_{stoff}")
            if res != "Keine Reaktion":
                st.session_state.allergie_results[stoff] = res
            elif stoff in st.session_state.allergie_results:
                del st.session_state.allergie_results[stoff]
    
    st.divider()
    anmerkung_alg = st.text_area("✍️ Eigene fachliche Anmerkungen (Allergologie)", key="anm_alg")

# --- TAB 3: AUSWERTUNG ---
with tabs[2]:
    st.markdown(f"## 🐾 Befundbericht: {tier_name if tier_name else 'Patient'}")
    st.markdown(f"**Halter:** {besitzer} | **Tierart:** {tierart} | **Alter:** {alter} | **Status:** {geschlecht} ({status})")
    st.markdown(f"*Datum: {date.today().strftime('%d.%m.%Y')}*")
    
    # 1. Klinische Analyse
    if st.session_state.lab_results:
        st.markdown("### 1. Klinische Parameter & Auswertung")
        for p, d in st.session_state.lab_results.items():
            status_txt = ""
            cls = "status-ok"
            if d['val'] > d['max']:
                status_txt = "⬆️ Erhöht"
                cls = "status-up"
            elif d['val'] < d['min']:
                status_txt = "⬇️ Erniedrigt"
                cls = "status-down"
            else:
                status_txt = "✅ Normal"

            st.markdown(f"""
            <div class="report-box">
                <span class="{cls}">{p}: {d['val']} {LAB_DATA.get(d['cat'], {}).get(p, {}).get('unit', '')}</span> ({status_txt})<br>
                <small>Referenz: {d['min']} - {d['max']}</small><br>
                <b>Bedeutung:</b> {d['info']}<br>
                <b>Naturheilkundlicher Ansatz:</b> {d['natur']}
            </div>
            """, unsafe_allow_html=True)
        
        if anmerkung_klinik:
            st.info(f"**Zusätzliche fachliche Analyse:** {anmerkung_klinik}")

    # 2. Allergie Analyse
    if st.session_state.allergie_results:
        st.markdown("### 2. Allergologische Befunde")
        for s, r in st.session_state.allergie_results.items():
            st.error(f"🚩 **{s}:** {r}")
        
        st.markdown("""
        **Naturheilkundliche Empfehlung bei Allergien:**
        - **Darmsanierung:** Da 80% des Immunsystems im Darm sitzen (z.B. Huminsäuren, Probiotika).
        - **Entzündungshemmung:** Omega-3-Fettsäuren (Lachsöl/Algenöl).
        - **Hautbarriere:** Zink und Biotin zur Unterstützung.
        """)
        if anmerkung_alg:
            st.info(f"**Anmerkung Allergologie:** {anmerkung_alg}")

    st.divider()
    st.caption("Dieser Bericht dient der Orientierung und ersetzt nicht die Therapie durch den Tierarzt/Tierheilpraktiker.")
