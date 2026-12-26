import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    .report-box { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background-color: #f9f9f9; color: black; margin-bottom: 20px; }
    .status-up { color: #e74c3c; font-weight: bold; }
    .status-down { color: #3498db; font-weight: bold; }
    .status-ok { color: #2ecc71; }
    .lab-row { margin-bottom: 15px; padding: 10px; border-bottom: 1px solid #eee; }
    @media print {
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print { display: none !important; }
        .main { padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUR LABORATORIUM ---
LAB_DATA = {
    "Großes Blutbild": {
        "Erythrozyten": {"unit": "T/l", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen.", "natur": "Eisen, Vit B12."},
        "Hämoglobin": {"unit": "g/dl", "ref": [12, 18], "info": "Blutfarbstoff.", "natur": "Sauerstoffversorgung."},
        "Hämatokrit": {"unit": "l/l", "ref": [0.37, 0.55], "info": "Zellanteil im Blut.", "natur": "Flüssigkeitshaushalt."},
        "MCV": {"unit": "fl", "ref": [60, 77], "info": "Zellvolumen.", "natur": "Vit B Status prüfen."},
        "MCHC": {"unit": "g/dl", "ref": [32, 36], "info": "Hb-Sättigung.", "natur": "Eisenmangel ausschließen."},
        "Leukozyten": {"unit": "G/l", "ref": [6, 12], "info": "Weiße Blutkörperchen.", "natur": "Immunsystem stärken."},
        "Thrombozyten": {"unit": "G/l", "ref": [150, 500], "info": "Blutplättchen.", "natur": "Gerinnungsfaktoren."},
        "Retikulozyten": {"unit": "/1000 Erys", "ref": [0, 60], "info": "Junge Erys.", "natur": "Regenerationsfähigkeit."}
    },
    "Differentialblutbild": {
        "Neutrophile abs.": {"unit": "G/l", "ref": [3.0, 9.0], "info": "Akute Infektion.", "natur": "Propolis, Katzenkralle."},
        "Lymphozyten abs.": {"unit": "G/l", "ref": [1.0, 3.6], "info": "Chron. Infekt/Stress.", "natur": "Echinacea."},
        "Monozyten abs.": {"unit": "G/l", "ref": [0.04, 0.5], "info": "Gewebereaktion.", "natur": "Entzündungshemmung."},
        "Eosinophile abs.": {"unit": "G/l", "ref": [0.1, 0.6], "info": "Allergie/Parasiten.", "natur": "Darmkur, Schwarzkümmelöl."}
    },
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Eiweißabbau.", "natur": "Solidago, Lespedeza."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Nierenfilter.", "natur": "Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Frühmarker Niere.", "natur": "Phosphatarme Diät."},
        "Phosphat": {"unit": "mmol/l", "ref": [0.7, 1.6], "info": "Nierenausscheidung.", "natur": "Phosphatbinder."},
        "Gesamtprotein": {"unit": "g/dL", "ref": [5.4, 7.5], "info": "Eiweißhaushalt.", "natur": "Leber/Darm prüfen."},
        "Albumin": {"unit": "g/dL", "ref": [2.5, 4.0], "info": "Hauptprotein.", "natur": "Aminosäuren optimieren."}
    },
    "Leber, Pankreas & Muskel": {
        "ALT (GPT)": {"unit": "U/L", "ref": [5, 100], "info": "Leberenzym.", "natur": "Mariendistel, Artischocke."},
        "ALKP (AP)": {"unit": "U/L", "ref": [10, 150], "info": "Galle/Knochen.", "natur": "Löwenzahn."},
        "GLDH": {"unit": "U/L", "ref": [0, 10], "info": "Leberzelle.", "natur": "Leberkur."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Gallefarbstoff.", "natur": "Gallefluss anregen."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Pankreaslipase.", "natur": "Fettarme Diät, B12."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "EPI-Check.", "natur": "Enzymsubstitution."},
        "CK (Creatinkinase)": {"unit": "U/L", "ref": [0, 200], "info": "Muskelwert.", "natur": "Magnesium, Vitamin E."},
        "AST (GOT)": {"unit": "U/L", "ref": [0, 60], "info": "Leber & Muskel.", "natur": "Regeneration fördern."}
    },
    "Stoffwechsel & Entzündung": {
        "Glukose": {"unit": "mg/dL", "ref": [70, 120], "info": "Blutzucker.", "natur": "Zimtextrakt, Chrom."},
        "Fruktosamin": {"unit": "µmol/L", "ref": [200, 340], "info": "Langzeitzucker.", "natur": "Diätanpassung."},
        "Cholesterin": {"unit": "mg/dL", "ref": [100, 300], "info": "Blutfett.", "natur": "Omega-3, Lecithin."},
        "CRP (Hund)": {"unit": "mg/L", "ref": [0, 10], "info": "Entzündung Hund.", "natur": "Hagebutte, Weihrauch."},
        "SAA (Katze/Pferd)": {"unit": "µg/mL", "ref": [0, 5], "info": "Entzündung.", "natur": "Katzenkralle."},
        "proBNP": {"unit": "pmol/l", "ref": [0, 900], "info": "Herzmuskeldehnung.", "natur": "Weißdorn, Taurin, L-Carnitin."}
    },
    "Hormone & Vitamine": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.5, 4.0], "info": "Schilddrüse.", "natur": "Seealgenmehl (Jod)."},
        "TSH": {"unit": "ng/ml", "ref": [0, 0.5], "info": "Hypophysensteuerung.", "natur": "Schilddrüsenkur."},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 5], "info": "Nebenniere.", "natur": "Ashwagandha, Stressabbau."},
        "Vitamin B12": {"unit": "pg/ml", "ref": [300, 800], "info": "Darm/Pankreas.", "natur": "Substitution B12."},
        "Folsäure": {"unit": "ng/ml", "ref": [5, 15], "info": "Dünndarm.", "natur": "Darmsanierung."}
    },
    "Elektrolyte": {
        "Natrium": {"unit": "mmol/l", "ref": [140, 155], "info": "Salzhaushalt.", "natur": "Wasserhaushalt prüfen."},
        "Kalium": {"unit": "mmol/l", "ref": [3.5, 5.1], "info": "Herzerregung.", "natur": "Bananenpulver, Kräuter."},
        "Kalzium": {"unit": "mmol/l", "ref": [2.3, 3.0], "info": "Knochen/Nerven.", "natur": "Eierschalenpulver."},
        "Magnesium": {"unit": "mmol/l", "ref": [0.7, 1.1], "info": "Muskelentspannung.", "natur": "Magnesiumcitrat."}
    }
}

ALLERGENE = {
    "Futtermittel": ["Rind", "Huhn", "Lamm", "Schwein", "Pferd", "Fisch (Mix)", "Weizen", "Mais", "Reis", "Soya", "Milchprodukte", "Ei"],
    "Milben & Pilze": ["Hausstaubmilben", "Vorratsmilben", "Schimmelpilz-Mix", "Malassezien"],
    "Pollen & Gräser": ["Birke", "Hasel", "Erle", "Gräser-Mix", "Roggen", "Beifuß", "Wegerich"],
    "Insekten": ["Flohspeichel", "Biene", "Wespe", "Stechmücke", "Gnitzen/Kriebelmücke"]
}

# --- 3. SESSION STATE ---
if 'lab_results' not in st.session_state: st.session_state.lab_results = {}
if 'allergie_results' not in st.session_state: st.session_state.allergie_results = {}

# --- 4. TABS ---
tab1, tab2, tab3 = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📑 Besitzer-Auswertung (Druck)"])

# --- TAB 1: LABORWERTE ---
with tab1:
    st.header("🐾 Tier- & Besitzerprofil")
    c1, c2, c3 = st.columns(3)
    t_name = c1.text_input("Name des Tieres", "Bello")
    t_besitzer = c2.text_input("Name des Besitzers", "Halter-Name")
    t_art = c3.selectbox("Tierart", ["Hund", "Katze", "Kaninchen", "Meerschweinchen", "Pferd"])
    
    c4, c5, c6 = st.columns(3)
    t_alter = c4.text_input("Alter (Jahre/Monate)", "5 Jahre")
    t_sex = c5.selectbox("Geschlecht", ["Männlich", "Weiblich"])
    t_status = c6.selectbox("Status", ["Intakt", "Kastriert"])

    st.divider()
    
    for kat, werte in LAB_DATA.items():
        with st.expander(f"🔹 {kat}", expanded=False):
            for w_name, w_meta in werte.items():
                # Saubere Zeilenstruktur für bessere Lesbarkeit
                cols = st.columns([0.5, 2, 1, 1, 1])
                
                aktiv = cols[0].checkbox("", key=f"check_{w_name}")
                cols[1].markdown(f"**{w_name}**")
                
                if aktiv:
                    val = cols[2].number_input("Wert", value=0.0, step=0.1, key=f"val_{w_name}", format="%.2f")
                    ref_min = cols[3].number_input("Ref Min", value=float(w_meta['ref'][0]), key=f"min_{w_name}")
                    ref_max = cols[4].number_input("Ref Max", value=float(w_meta['ref'][1]), key=f"max_{w_name}")
                    st.session_state.lab_results[w_name] = {
                        "wert": val, "min": ref_min, "max": ref_max, "unit": w_meta['unit'],
                        "info": w_meta['info'], "natur": w_meta['natur'], "kat": kat
                    }
                else:
                    st.session_state.lab_results.pop(w_name, None)

# --- TAB 2: ALLERGIESCAN ---
with tab2:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    for gruppe, liste in ALLERGENE.items():
        st.subheader(f"Gruppe: {gruppe}")
        cols = st.columns(2)
        for i, allergen in enumerate(liste):
            col = cols[i % 2]
            with col:
                c_inner = st.columns([1, 3])
                a_aktiv = c_inner[0].checkbox("", key=f"alg_{allergen}")
                c_inner[1].write(allergen)
                if a_aktiv:
                    grad = st.select_slider(f"Ergebnis für {allergen}", options=["Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"grad_{allergen}")
                    st.session_state.allergie_results[allergen] = grad
                else:
                    st.session_state.allergie_results.pop(allergen, None)
        st.divider()

# --- TAB 3: AUSWERTUNG ---
with tab3:
    st.markdown('<div class="no-print">🖨️ Nutzen Sie <b>Strg + P</b> zum Speichern oder Drucken.</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="report-box">
        <h1 style='text-align: center; color: #16a085;'>Befundbericht: {t_name}</h1>
        <p style='text-align: center;'>Datum der Untersuchung: {date.today().strftime('%d.%m.%Y')}</p>
        <hr>
        <h3>👤 Patienten- & Halterprofil</h3>
        <b>Besitzer:</b> {t_besitzer}<br>
        <b>Tier:</b> {t_name} ({t_art}) | <b>Alter:</b> {t_alter}<br>
        <b>Geschlecht:</b> {t_sex} ({t_status})
    </div>
    """, unsafe_allow_html=True)

    # Laborauswertung
    if st.session_state.lab_results:
        st.subheader("1. Klinische Parameter & Analyse")
        for name, d in st.session_state.lab_results.items():
            status_css = "status-ok"
            hinweis = "Im Referenzbereich."
            
            if d['wert'] > d['max']:
                status_css = "status-up"
                hinweis = f"Erhöht. {d['info']}"
            elif d['wert'] < d['min']:
                status_css = "status-down"
                hinweis = f"Erniedrigt. {d['info']}"
            
            st.markdown(f"""
            <div style="margin-left: 20px; border-left: 3px solid #16a085; padding-left: 10px; margin-bottom: 10px;">
                <span style="font-size: 1.1em;"><b>{name}</b>: {d['wert']} {d['unit']} </span> 
                <small>(Ref: {d['min']} - {d['max']})</small> <br>
                <span class="{status_css}">{hinweis}</span><br>
                <i>🌱 Naturheilkundlicher Ansatz: {d['natur']}</i>
            </div>
            """, unsafe_allow_html=True)

    # Allergieauswertung
    if st.session_state.allergie_results:
        st.subheader("2. Allergologischer Befund")
        st.write("Folgende Allergene zeigten eine Reaktion:")
        for alg, grad in st.session_state.allergie_results.items():
            st.warning(f"⚠️ **{alg}**: Reaktionsgrad {grad}")
        
        st.info("💡 **Empfehlung:** Kontakt mit den oben genannten Stoffen minimieren. Bei Futtermittelallergien ist eine strikte Eliminationsdiät über 8-12 Wochen ratsam.")

    st.divider()
    st.caption("Dieser Bericht dient der Information des Halters und ersetzt keine tiermedizinische Diagnose. Die naturheilkundlichen Vorschläge sind als begleitende Unterstützung zu verstehen.")
