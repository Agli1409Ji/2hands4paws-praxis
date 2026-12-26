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
    
    /* Blendet UI-Elemente beim Drucken aus */
    @media print {
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print { 
            display: none !important; 
        }
        .main { padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUR LABORATORIUM ---
LAB_DATA = {
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Proteinabbau.", "natur": "Solidago, Lespedeza sieboldii."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Nierenfilterwert.", "natur": "Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Früherkennung Niere.", "natur": "Omega-3, phosphorarm."},
        "Gesamtprotein": {"unit": "g/dL", "ref": [5.4, 7.5], "info": "Eiweißstatus.", "natur": "Darmprüfung."},
        "Albumin": {"unit": "g/dL", "ref": [2.5, 4.0], "info": "Transportprotein.", "natur": "Proteinqualität prüfen."}
    },
    "Leber & Pankreas": {
        "ALT (GPT)": {"unit": "U/L", "ref": [5, 100], "info": "Leberenzym.", "natur": "Mariendistel, Artischocke."},
        "ALKP (AP)": {"unit": "U/L", "ref": [10, 150], "info": "Galle/Knochen.", "natur": "Löwenzahn, Curcuma."},
        "GLDH": {"unit": "U/L", "ref": [0, 10], "info": "Leberzellschaden.", "natur": "Leberkur, Vit B."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Gallenfarbstoff.", "natur": "Schafgarbe."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Bauchspeicheldrüse.", "natur": "Fettarm, Pankreasenzyme."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "EPI-Marker.", "natur": "Enzymsubstitution."},
        "Amylase / Lipase": {"unit": "U/L", "ref": [0, 1000], "info": "Pankreasenzyme.", "natur": "Schonkost."}
    },
    "Entzündung & Immunsystem": {
        "CRP (Hund)": {"unit": "mg/L", "ref": [0, 10], "info": "Akute Entzündung.", "natur": "Hagebutte, Katzenkralle, Weihrauch."},
        "SAA (Katze/Pferd)": {"unit": "µg/mL", "ref": [0, 5], "info": "Akute Phase Protein.", "natur": "Omega-3, entzündungshemmende Kräuter."},
        "Leukozyten": {"unit": "G/L", "ref": [6, 12], "info": "Weiße Blutkörperchen.", "natur": "Echinacea, Propolis."}
    },
    "Hormone & Vitamine": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.5, 4.0], "info": "Schilddrüse.", "natur": "Jodstatus prüfen, Seealgenmehl."},
        "TSH": {"unit": "ng/mL", "ref": [0, 0.5], "info": "Schilddrüsen-Steuerung.", "natur": "Ggf. Substitution."},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 5], "info": "Nebenniere.", "natur": "Adaptogene (Ashwagandha)."},
        "Vitamin B12": {"unit": "pg/mL", "ref": [300, 800], "info": "Darmschleimhaut.", "natur": "Darmsanierung, B12-Kur."},
        "Folsäure": {"unit": "ng/mL", "ref": [5, 15], "info": "Bakterielle Dysbiose.", "natur": "Präbiotika."}
    },
    "Blutbild": {
        "Erythrozyten": {"unit": "T/L", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen.", "natur": "Eisen, Vit C."},
        "Hämoglobin": {"unit": "g/dL", "ref": [13, 19], "info": "Blutfarbstoff.", "natur": "Blutreinigung."},
        "Hämatokrit": {"unit": "%", "ref": [37, 55], "info": "Blutdicke/Flüssigkeit.", "natur": "Hydrierung prüfen."},
        "Thrombozyten": {"unit": "G/L", "ref": [150, 500], "info": "Blutgerinnung.", "natur": "Prüfung Entzündung."}
    }
}

ALLERGY_GROUPS = {
    "Futtermittel": ["Rind", "Lamm", "Huhn", "Schwein", "Weizen", "Mais", "Soya", "Reis", "Pferd", "Fisch (Mix)", "Ei"],
    "Milben & Pilze": ["Hausstaubmilbe (D. farinae)", "Vorratsmilbe (Acarus siro)", "Schimmelpilze (Mix)", "Malassezien"],
    "Pollen & Gräser": ["Gräser-Mix (Frühblüher)", "Kräuter-Mix (Spätblüher)", "Birke", "Hasel", "Beifuß", "Wegerich"],
    "Insekten": ["Flohspeichel", "Mücke (Culex)", "Fliege (Tabanus)"]
}

# --- 3. SESSION STATE INITIALISIERUNG ---
if 'lab_input' not in st.session_state:
    st.session_state.lab_input = {}
if 'allergy_input' not in st.session_state:
    st.session_state.allergy_input = {}

# --- 4. TABS ---
tab1, tab2, tab3 = st.tabs(["💉 Laborwerte eingeben", "🛡️ Allergiescan", "📄 Besitzer-Auswertung (Druck)"])

with tab1:
    st.header("Patientenprofil & Laborwerte")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    p_name = col_p1.text_input("Name des Tieres", "Bello")
    p_art = col_p2.selectbox("Tierart", ["Hund", "Katze", "Pferd", "Kaninchen", "Meerschweinchen"])
    p_alter = col_p3.text_input("Alter (z.B. 5 Jahre)", "5 Jahre")
    
    col_p4, col_p5, col_p6 = st.columns(3)
    p_geschlecht = col_p4.selectbox("Geschlecht", ["Männlich", "Weiblich"])
    p_kastriert = col_p5.selectbox("Kastriert", ["Nein (intakt)", "Ja"])
    p_datum = col_p6.date_input("Untersuchungsdatum", date.today())

    st.divider()

    for kaste, werte in LAB_DATA.items():
        with st.expander(f"➔ {kaste}"):
            for w_name, w_meta in werte.items():
                c1, c2, c3, c4, c5 = st.columns([0.1, 0.3, 0.2, 0.2, 0.2])
                active = c1.checkbox("", key=f"check_{w_name}")
                c2.write(f"**{w_name}** ({w_meta['unit']})")
                
                if active:
                    val = c3.number_input("Wert", value=0.0, format="%.2f", key=f"val_{w_name}")
                    r_min = c4.number_input("Ref Min", value=float(w_meta['ref'][0]), key=f"min_{w_name}")
                    r_max = c5.number_input("Ref Max", value=float(w_meta['ref'][1]), key=f"max_{w_name}")
                    st.session_state.lab_input[w_name] = {"val": val, "min": r_min, "max": r_max, "info": w_meta['info'], "natur": w_meta['natur']}
                else:
                    st.session_state.lab_input.pop(w_name, None)

with tab2:
    st.header("Allergiescan & Unverträglichkeiten")
    st.info("Wählen Sie nur die Allergene aus, auf die das Tier eine Reaktion zeigt.")
    
    for group, items in ALLERGY_GROUPS.items():
        st.subheader(f"Group: {group}")
        cols = st.columns(2)
        for i, item in enumerate(items):
            key = f"all_{item}"
            with cols[i % 2]:
                c_check, c_res = st.columns([0.1, 0.9])
                is_checked = c_check.checkbox("", key=key)
                if is_checked:
                    res = c_res.selectbox(f"Ergebnis für {item}", ["Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"res_{item}")
                    st.session_state.allergy_input[item] = res
                else:
                    st.session_state.allergy_input.pop(item, None)

with tab3:
    # --- DRUCKHEADER ---
    st.markdown(f"""
    <div style="text-align: right; color: #16a085; font-weight: bold;">2 HANDS 4 PAWS | Vital-Check</div>
    <hr style="border: 2px solid #16a085;">
    <h1>📄 Befundbericht: {p_name}</h1>
    <div class="no-print" style="margin-bottom: 20px;">🖨️ <b>Bericht drucken:</b> Strg + P drücken</div>
    """, unsafe_allow_html=True)
    
    # Patientenprofil Box
    st.markdown(f"""
    <div class="report-box">
        <h3>Patientenprofil</h3>
        <b>Tierart:</b> {p_art} | <b>Alter:</b> {p_alter}<br>
        <b>Geschlecht:</b> {p_geschlecht} ({p_kastriert})<br>
        <b>Datum der Untersuchung:</b> {p_datum.strftime('%d.%m.%Y')}
    </div>
    """, unsafe_allow_html=True)

    # 1. KLINISCHE WERTE AUSWERTUNG
    if st.session_state.lab_input:
        st.header("1. Klinische Parameter & Auswertung")
        for name, data in st.session_state.lab_input.items():
            val, r_min, r_max = data['val'], data['min'], data['max']
            status = "status-ok"
            label = "Normal"
            
            if val > r_max:
                status, label = "status-up", "Erhöht ↑"
            elif val < r_min:
                status, label = "status-down", "Erniedrigt ↓"
            
            st.markdown(f"""
            <div style="margin-bottom: 10px; border-left: 5px solid {'#2ecc71' if label == 'Normal' else '#e74c3c' if '↑' in label else '#3498db'}; padding-left: 10px;">
                <b>{name}:</b> {val} (Ref: {r_min} - {r_max}) ➔ <span class="{status}">{label}</span><br>
                <small><i>Bedeutung:</i> {data['info']}</small><br>
                <span style="color: #16a085;">🌱 <b>Empfehlung:</b> {data['natur']}</span>
            </div>
            """, unsafe_allow_html=True)
    
    # 2. ALLERGIESCAN AUSWERTUNG
    if st.session_state.allergy_input:
        st.header("2. Allergiescan - Positive Befunde")
        st.write("Folgende Allergene wurden als klinisch relevant eingestuft:")
        
        all_df = pd.DataFrame([
            {"Allergen": k, "Reaktionsklasse": v} for k, v in st.session_state.allergy_input.items()
        ])
        st.table(all_df)
        
        st.warning("🌱 **Naturheilkundlicher Hinweis:** Bei Futtermittelallergien ist eine strikte Eliminationsdiät über 8-12 Wochen ratsam. Unterstützend können Zeolith oder Bentonit zur Toxinbindung sowie Schwarzkümmelöl (nicht bei Katzen!) zur Immunmodulation eingesetzt werden.")
    
    if not st.session_state.lab_input and not st.session_state.allergy_input:
        st.info("Keine Daten für die Auswertung vorhanden. Bitte geben Sie Werte in Tab 1 oder 2 ein.")

    st.divider()
    st.caption("Hinweis: Diese Auswertung dient der Unterstützung und ersetzt keine tierärztliche Diagnose. Alle naturheilkundlichen Empfehlungen sollten in Absprache mit einem Therapeuten erfolgen.")
