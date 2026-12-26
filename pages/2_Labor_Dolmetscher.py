import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    .report-box { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background-color: #f9f9f9; color: black; margin-bottom: 20px; }
    .status-up { color: #e74c3c; font-weight: bold; }
    .status-down { color: #3498db; font-weight: bold; }
    .status-ok { color: #2ecc71; }
    @media print {
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print { display: none !important; }
        .main { padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. KOMPLETTE DATENSTRUKTUR ---
LAB_DATA = {
    "Großes Blutbild": {
        "Erythrozyten": {"unit": "T/l", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen.", "natur": "Eisen, Vit B12."},
        "Hämoglobin": {"unit": "g/dl", "ref": [12, 18], "info": "Blutfarbstoff.", "natur": "Sauerstofftransport prüfen."},
        "Hämatokrit": {"unit": "l/l", "ref": [0.37, 0.55], "info": "Zellanteil im Blut.", "natur": "Flüssigkeitshaushalt."},
        "MCV": {"unit": "fl", "ref": [60, 77], "info": "Zellvolumen.", "natur": "Vit B Status."},
        "MCHC": {"unit": "g/dl", "ref": [32, 36], "info": "Hb-Konzentration.", "natur": "Eisenmangel prüfen."},
        "Leukozyten": {"unit": "G/l", "ref": [6, 12], "info": "Weiße Blutkörperchen.", "natur": "Immunsystem stärken."},
        "Thrombozyten": {"unit": "G/l", "ref": [150, 500], "info": "Blutplättchen.", "natur": "Blutgerinnung."},
        "Retikulozyten": {"unit": "/1000 Erys", "ref": [0, 60], "info": "Junge Erys.", "natur": "Regeneration prüfen."}
    },
    "Differentialblutbild": {
        "Neutrophile abs.": {"unit": "G/l", "ref": [3.0, 9.0], "info": "Akute Infektion.", "natur": "Katzenkralle, Propolis."},
        "Lymphozyten abs.": {"unit": "G/l", "ref": [1.0, 3.6], "info": "Chron. Infekt/Stress.", "natur": "Echinacea, Stressmanagement."},
        "Monozyten abs.": {"unit": "G/l", "ref": [0.04, 0.5], "info": "Gewebereaktion.", "natur": "Entzündungshemmung."},
        "Eosinophile abs.": {"unit": "G/l", "ref": [0.1, 0.6], "info": "Allergie/Parasiten.", "natur": "Darmkur, Schwarzkümmelöl."}
    },
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Proteinabbau.", "natur": "Solidago, Lespedeza."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Nierenfilter.", "natur": "Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Früherkennung Niere.", "natur": "Phosphatarme Diät."},
        "Phosphat": {"unit": "mmol/l", "ref": [0.7, 1.6], "info": "Nierenausscheidung.", "natur": "Phosphatbinder."},
        "Gesamtprotein": {"unit": "g/dL", "ref": [5.4, 7.5], "info": "Eiweißstatus.", "natur": "Proteinaufnahme prüfen."}
    },
    "Leber & Pankreas": {
        "ALT (GPT)": {"unit": "U/l", "ref": [5, 100], "info": "Leberenzym.", "natur": "Mariendistel."},
        "ALKP (AP)": {"unit": "U/l", "ref": [10, 150], "info": "Galle/Knochen.", "natur": "Löwenzahn."},
        "GLDH": {"unit": "U/l", "ref": [0, 10], "info": "Leberzellschaden.", "natur": "Leberkur."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Galle.", "natur": "Artischocke."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Pankreaslipase.", "natur": "Fettarm, Enzyme."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "Exokrine Funktion.", "natur": "Pankreasenzyme."},
        "Glucose": {"unit": "mg/dl", "ref": [70, 120], "info": "Zucker.", "natur": "Zimtextrakt."},
        "Fruktosamine": {"unit": "µmol/l", "ref": [200, 340], "info": "Langzeitzucker.", "natur": "Konstante Ernährung."}
    },
    "Herz, Muskeln & Vitamine": {
        "proBNP": {"unit": "pmol/l", "ref": [0, 900], "info": "Herzdehnungswert.", "natur": "Weißdorn (Crataegus), CoEnzym Q10."},
        "CK (Kreatinkinase)": {"unit": "U/l", "ref": [0, 190], "info": "Muskelwert.", "natur": "Magnesium, Ruhe."},
        "Vitamin B12": {"unit": "pg/ml", "ref": [300, 800], "info": "Darmschleimhaut.", "natur": "B-Komplex, Darmkur."},
        "Folsäure": {"unit": "ng/ml", "ref": [7, 15], "info": "Bakterielle Synthese.", "natur": "Darmflora-Aufbau."},
        "CRP / SAA": {"unit": "mg/l", "ref": [0, 10], "info": "Akute Entzündung.", "natur": "Hagebutte, Weihrauch."}
    }
}

ALLERGY_GROUPS = {
    "Gruppe: Futtermittel": ["Rind", "Huhn", "Lamm", "Schwein", "Pferd", "Ente", "Pute", "Fisch (Mix)", "Weizen", "Mais", "Soya", "Reis", "Kartoffel", "Ei", "Milch"],
    "Gruppe: Milben & Pilze": ["Hausstaubmilben", "Vorratsmilben", "Aspergillus", "Penicillium", "Alternaria"],
    "Gruppe: Pollen & Gräser": ["Birke", "Hasel", "Erle", "Gräser-Mix", "Roggen", "Beifuß", "Wegerich"],
    "Gruppe: Insekten": ["Flohspeichel", "Biene", "Wespe", "Stechmücke (Culex)", "Gnitzen"]
}

# --- 3. SESSION STATE ---
if "lab_results" not in st.session_state:
    st.session_state.lab_results = {}
if "allergy_results" not in st.session_state:
    st.session_state.allergy_results = {}

# --- 4. TABS ---
t1, t2, t3 = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📑 Besitzer-Auswertung (Druck)"])

with t1:
    st.header("📋 Patient & Laborparameter")
    c1, c2, c3 = st.columns(3)
    p_name = c1.text_input("Name des Tieres", "Bello")
    p_art = c2.selectbox("Tierart", ["Hund", "Katze", "Pferd", "Kaninchen", "Meerschweinchen"])
    p_alter = c3.text_input("Alter", "5 Jahre")
    
    for group, params in LAB_DATA.items():
        with st.expander(f"🔹 {group}", expanded=False):
            for p_name_lab, info in params.items():
                col_active, col_val, col_ref, col_unit = st.columns([0.5, 2, 2, 1])
                is_active = col_active.checkbox("", key=f"active_{p_name_lab}")
                
                if is_active:
                    val = col_val.number_input(f"{p_name_lab}", value=0.0, format="%.2f", key=f"val_{p_name_lab}")
                    ref_min = col_ref.number_input("Ref Min", value=float(info["ref"][0]), key=f"min_{p_name_lab}")
                    ref_max = col_ref.number_input("Ref Max", value=float(info["ref"][1]), key=f"max_{p_name_lab}")
                    col_unit.text(f"\n{info['unit']}")
                    st.session_state.lab_results[p_name_lab] = {
                        "val": val, "min": ref_min, "max": ref_max, 
                        "info": info["info"], "natur": info["natur"], "unit": info["unit"]
                    }
                else:
                    st.session_state.lab_results.pop(p_name_lab, None)

with t2:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    st.info("Markieren Sie alle Allergene mit einer Reaktion (Klasse 1-5).")
    
    for group_name, allergens in ALLERGY_GROUPS.items():
        st.subheader(group_name)
        cols = st.columns(2)
        for i, alg in enumerate(allergens):
            col = cols[i % 2]
            with col:
                c_check, c_res = st.columns([1, 2])
                active = c_check.checkbox(alg, key=f"alg_check_{alg}")
                if active:
                    res = c_res.selectbox(f"Ergebnis für {alg}", ["Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)", "Sehr hoch (5)"], key=f"alg_res_{alg}")
                    st.session_state.allergy_results[alg] = res
                else:
                    st.session_state.allergy_results.pop(alg, None)

with t3:
    st.markdown('<div class="no-print">🖨️ <b>Bericht fertig?</b> Nutzen Sie <b>Strg + P</b> zum Speichern/Drucken.</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="report-box">
        <h2 style="color: #16a085; text-align: center;">🐾 Klinischer Befundbericht</h2>
        <hr>
        <p><b>Patient:</b> {p_name} ({p_art}) | <b>Alter:</b> {p_alter} | <b>Datum:</b> {date.today().strftime('%d.%m.%Y')}</p>
    </div>
    """, unsafe_allow_html=True)

    # Auswertung Labor
    if st.session_state.lab_results:
        st.subheader("1. Klinische Parameter & Analyse")
        for name, data in st.session_state.lab_results.items():
            status_class = "status-ok"
            status_txt = "Normal"
            if data["val"] > data["max"]:
                status_class = "status-up"; status_txt = "⬆️ Erhöht"
            elif data["val"] < data["min"]:
                status_class = "status-down"; status_txt = "⬇️ Niedrig"
            
            if status_txt != "Normal":
                st.markdown(f"""
                <div style="margin-bottom: 15px; border-left: 4px solid #16a085; padding-left: 10px;">
                    <b>{name}:</b> {data['val']} {data['unit']} <span class="{status_class}">({status_txt})</span><br>
                    <small>Referenz: {data['min']} - {data['max']} | {data['info']}</small><br>
                    <i style="color: #27ae60;">Naturheilkundlicher Ansatz: {data['natur']}</i>
                </div>
                """, unsafe_allow_html=True)
    
    # Auswertung Allergie
    if st.session_state.allergy_results:
        st.subheader("2. Allergologischer Befund")
        alg_txt = ", ".join([f"<b>{k}</b> ({v})" for k, v in st.session_state.allergy_results.items()])
        st.markdown(f"""
        <div class="report-box">
            Folgende Sensibilisierungen wurden festgestellt:<br>{alg_txt}<br><br>
            <b>Empfehlung:</b> Karenz der Futtermittel für 8-12 Wochen; bei Umweltallergenen Unterstützung der Hautbarriere (Omega-3, Biotin).
        </div>
        """, unsafe_allow_html=True)

    if not st.session_state.lab_results and not st.session_state.allergy_results:
        st.info("Bitte geben Sie in Tab 1 oder 2 Daten ein, um eine Auswertung zu generieren.")

    st.divider()
    st.caption("Dieser Bericht dient der Information und ersetzt keine tierärztliche Diagnose.")
```p
