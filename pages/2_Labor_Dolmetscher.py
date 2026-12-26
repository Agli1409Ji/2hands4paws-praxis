import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher Pro", layout="wide")

# Styling
st.markdown("""
<style>
    .reportview-container .main .block-container { padding-top: 2rem; }
    .stCheckbox { margin-bottom: -10px; }
    .parameter-card { padding: 15px; border-radius: 10px; border: 1px solid #eee; background-color: #f8f9fa; margin-bottom: 10px; }
    .high-val { color: #e74c3c; font-weight: bold; }
    .low-val { color: #3498db; font-weight: bold; }
    .normal-val { color: #2ecc71; }
</style>
""", unsafe_allow_html=True)

# --- 2. PARAMETER-DATENBANK ---
# Struktur: { Gruppe: { Parameter: { Einheit: "", Info: "", Referenz: (min, max) } } }
LAB_DATA = {
    "🩸 Großes Blutbild": {
        "Erythrozyten (RBC)": {"unit": "T/l", "info": "Sauerstofftransport. Hoch: Austrocknung. Niedrig: Anämie."},
        "Hämoglobin (HGB)": {"unit": "g/dl", "info": "Blutfarbstoff. Maß für Sauerstoffkapazität."},
        "Hämatokrit (HCT)": {"unit": "%", "info": "Anteil fester Bestandteile am Blutvolumen."},
        "Leukozyten (WBC)": {"unit": "G/l", "info": "Immunzellen. Hoch: Entzündung/Stress. Niedrig: Infektionskrankheit."},
        "Thrombozyten (PLT)": {"unit": "G/l", "info": "Blutplättchen. Wichtig für die Gerinnung."},
        "Retikulozyten": {"unit": "k/µl", "info": "Junge Erythrozyten. Zeichen für regenerative Anämie."},
        "Neutrophile": {"unit": "%", "info": "Abwehr von Bakterien."},
        "Lymphozyten": {"unit": "%", "info": "Viren/Chronische Entzündung/Stress."},
        "Monozyten": {"unit": "%", "info": "Phagozyten ('Fresszellen'), bei chronischen Entzündungen."},
        "Eosinophile": {"unit": "%", "info": "Parasiten oder Allergien."},
    },
    "🧪 Nierenwerte & Elektrolyte": {
        "Harnstoff (Urea)": {"unit": "mg/dl", "info": "Entgiftungsprodukt. Hoch: Nierenproblem oder proteinreiches Futter."},
        "Kreatinin": {"unit": "mg/dl", "info": "Nierenfunktionstest. Verlässlicher als Harnstoff."},
        "SDMA": {"unit": "µg/dl", "info": "Frühwarnwert für Niereninsuffizienz (IDEXX Spezialwert)."},
        "Natrium": {"unit": "mmol/l", "info": "Wasserhaushalt."},
        "Kalium": {"unit": "mmol/l", "info": "Herzmuskelfunktion. Kritisch bei Nierenproblemen."},
        "Calcium": {"unit": "mmol/l", "info": "Knochenstoffwechsel/Tumorgeschehen."},
        "Phosphat": {"unit": "mmol/l", "info": "Nieren/Knochen. Sehr wichtig bei CNE."},
    },
    "🧬 Leber- & Muskelwerte": {
        "ALT (GPT)": {"unit": "U/l", "info": "Leberspezifisch (Zytoplasma)."},
        "AST (GOT)": {"unit": "U/l", "info": "Leber und Muskel."},
        "ALKP (AP)": {"unit": "U/l", "info": "Leber/Galle/Wachstum. Bei Cortisolanstieg hoch."},
        "GLDH": {"unit": "U/l", "info": "Sehr spezifisch für Leberschäden (Mitochondrien)."},
        "Bilirubin": {"unit": "mg/dl", "info": "Abbauprodukt von Hämoglobin. Gelbsucht-Marker."},
        "Albumin": {"unit": "g/dl", "info": "Transportprotein der Leber. Niedrig bei Darmschaden oder Leberversagen."},
        "CK (Creatinkinase)": {"unit": "U/l", "info": "Muskelwert (Anstrengung/Verletzung)."},
    },
    "🥓 Pankreas & Stoffwechsel": {
        "Spec cPL / fPL": {"unit": "µg/l", "info": "Spezifische Pankreas-Lipase. Der Goldstandard für Pankreatitis."},
        "Amylase": {"unit": "U/l", "info": "Bauchspeicheldrüse/Darm."},
        "TLI": {"unit": "µg/l", "info": "Test auf Exokrine Pankreasinsuffizienz (EPI)."},
        "Glukose": {"unit": "mg/dl", "info": "Blutzucker. Stresswert (besonders bei Katzen)."},
        "Fruktosamine": {"unit": "µmol/l", "info": "Langzeitzucker (letzte 2-3 Wochen)."},
        "Cholesterin": {"unit": "mg/dl", "info": "Fettstoffwechsel/Schilddrüse."},
    },
    "🩺 Herz & Hormone": {
        "NT-proBNP": {"unit": "pmol/l", "info": "Dehnungsmarker des Herzmuskels. Früherkennung Herzinsuffizienz."},
        "T4 (Gesamtthyroxin)": {"unit": "µg/dl", "info": "Hauptwert Schilddrüse."},
        "fT4 (Freies T4)": {"unit": "ng/dl", "info": "Aktive Form des Schilddrüsenhormons."},
        "TSH": {"unit": "ng/ml", "info": "Steuerungshormon der Schilddrüse."},
        "Cortisol": {"unit": "µg/dl", "info": "Stresshormon (Cushing/Addison)."},
        "Vitamin B12": {"unit": "pg/ml", "info": "Wichtig für Darm und Blutbildung."},
        "Folsäure": {"unit": "ng/ml", "info": "Marker für Dünndarmprobleme/Bakterielle Dysbiose."},
    }
}

ALLERGENE = {
    "Milben": ["Hausstaubmilben", "Vorratsmilben (Futtermilben)"],
    "Pollen": ["Gräserpollen", "Baumpollen (Birke, Erle)", "Kräuter/Unkraut"],
    "Pilze": ["Alternaria", "Aspergillus", "Cladosporium"],
    "Ektoparasiten": ["Flohspeichel-Antigen"]
}

# --- 3. UI LAYOUT ---
st.title("🔬 Professioneller Labor-Dolmetscher")
st.info("Aktivieren Sie die gemessenen Werte und geben Sie Ergebnis sowie Referenzbereich ein.")

tab1, tab2 = st.tabs(["📊 Klinische Chemie & Blutbild", "🤧 Allergiescan"])

with tab1:
    col_sel, col_val = st.columns([1, 3])
    
    selected_params = []
    with col_sel:
        st.subheader("Werte auswählen")
        for group, params in LAB_DATA.items():
            with st.expander(group, expanded=False):
                for p in params.keys():
                    if st.checkbox(p, key=f"check_{p}"):
                        selected_params.append((group, p))

    with col_val:
        st.subheader("Ergebnisse eingeben")
        if not selected_params:
            st.warning("Bitte wählen Sie links die Parameter aus, die Sie auswerten möchten.")
        else:
            analysis_results = []
            for group, p in selected_params:
                c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
                with c1: st.markdown(f"**{p}** ({LAB_DATA[group][p]['unit']})")
                with c2: val = st.number_input("Ergebnis", key=f"val_{p}", format="%.2f")
                with c3: ref_min = st.number_input("Ref Min", key=f"min_{p}", format="%.2f")
                with c4: ref_max = st.number_input("Ref Max", key=f"max_{p}", format="%.2f")
                
                # Sofort-Check
                status = ""
                if val > ref_max and ref_max > 0:
                    status = "🔺 ZU HOCH"
                    color = "red"
                elif val < ref_min and ref_min > 0:
                    status = "🔹 ZU NIEDRIG"
                    color = "blue"
                elif ref_max > 0:
                    status = "✅ NORMAL"
                    color = "green"
                
                if status:
                    st.markdown(f"<span style='color:{color}; font-weight:bold;'>{status}:</span> {LAB_DATA[group][p]['info']}", unsafe_allow_html=True)
                    st.divider()

with tab2:
    st.subheader("Allergie-Untersuchung")
    col_a_sel, col_a_res = st.columns([1, 2])
    
    with col_a_sel:
        active_groups = []
        for g in ALLERGENE.keys():
            if st.checkbox(f"Gruppe: {g}", key=f"check_alg_{g}"):
                active_groups.append(g)
                
    with col_a_res:
        if not active_groups:
            st.info("Wählen Sie die Allergengruppen aus dem Befund aus.")
        else:
            for g in active_groups:
                st.markdown(f"### {g}")
                for allerg in ALLERGENE[g]:
                    res = st.radio(f"{allerg}", ["Negativ (0)", "Geringgradig (1-2)", "Hochgradig (3-5)"], key=f"rad_{allerg}", horizontal=True)
                    if "Hochgradig" in res:
                        st.error(f"⚠️ Starke Reaktion auf {allerg}. Kontakt/Fütterung strikt vermeiden!")
