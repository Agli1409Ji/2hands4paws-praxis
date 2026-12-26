import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    /* Bericht-Design für die App */
    .report-box { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background-color: #ffffff; color: black; margin-bottom: 20px; }
    .status-up { color: #e74c3c; font-weight: bold; }
    .status-down { color: #3498db; font-weight: bold; }
    .status-ok { color: #2ecc71; }
    
    /* Fix für die Lesbarkeit der Checkbox-Labels */
    .stCheckbox label { color: black !important; font-weight: 500 !important; }

    /* Druck-Optimierung */
    @media print {
        /* UI ausblenden */
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print, header { 
            display: none !important; 
        }
        /* Layout-Fixes */
        .main { padding: 0 !important; background-color: white !important; }
        .report-box { border: 1px solid #eee; padding: 15px; page-break-inside: avoid; }
        
        /* Verhindert leere erste Seite */
        html, body { height: auto !important; overflow: visible !important; margin: 0 !important; padding: 0 !important; }
        .stApp { position: static !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUR LABORATORIUM ---
LAB_DATA = {
    "Großes Blutbild": {
        "Erythrozyten": {"unit": "T/l", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen.", "natur": "Eisen (Blutwurz), Vit B12."},
        "Hämoglobin": {"unit": "g/dl", "ref": [12, 18], "info": "Blutfarbstoff.", "natur": "Sauerstoffversorgung prüfen."},
        "Hämatokrit": {"unit": "l/l", "ref": [0.37, 0.55], "info": "Zellanteil im Blut.", "natur": "Flüssigkeitshaushalt prüfen."},
        "MCV": {"unit": "fl", "ref": [60, 77], "info": "Zellvolumen.", "natur": "Vit B Status optimieren."},
        "MCHC": {"unit": "g/dl", "ref": [32, 36], "info": "Hb-Sättigung.", "natur": "Eisenmangel ausschließen."},
        "Leukozyten": {"unit": "G/l", "ref": [6, 12], "info": "Weiße Blutkörperchen.", "natur": "Echinacea, Propolis."},
        "Thrombozyten": {"unit": "G/l", "ref": [150, 500], "info": "Blutplättchen.", "natur": "Gerinnung unterstützen."},
        "Retikulozyten": {"unit": "/1000 Erys", "ref": [0, 60], "info": "Junge Erys.", "natur": "Regenerationsfähigkeit prüfen."}
    },
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Eiweißabbau.", "natur": "Lespedeza sieboldii, Solidago."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Nierenfilter.", "natur": "Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Frühmarker Niere.", "natur": "Phosphatarme Diät, Omega-3."},
        "Phosphat": {"unit": "mmol/l", "ref": [0.7, 1.6], "info": "Nierenausscheidung.", "natur": "Phosphatbinder."},
        "Albumin": {"unit": "g/dL", "ref": [2.5, 4.0], "info": "Hauptprotein.", "natur": "Aminosäuren optimieren."}
    },
    "Leber & Pankreas": {
        "ALT (GPT)": {"unit": "U/L", "ref": [5, 100], "info": "Leberenzym.", "natur": "Mariendistel, Artischocke."},
        "ALKP (AP)": {"unit": "U/L", "ref": [10, 150], "info": "Galle/Knochen.", "natur": "Löwenzahnwurzel."},
        "GLDH": {"unit": "U/L", "ref": [0, 10], "info": "Leberzelle.", "natur": "Leberkur mit B-Vitaminen."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Bauchspeicheldrüse.", "natur": "Fettarm, Pankreasenzyme."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "EPI-Marker.", "natur": "Vitamin B12 Substitution."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Gallenfarbstoff.", "natur": "Schafgarbe."}
    },
    "Hormone & Vitamine": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.5, 4.5], "info": "Schilddrüsenhormon.", "natur": "Seealgenmehl (Jod) prüfen."},
        "TSH": {"unit": "ng/mL", "ref": [0, 0.5], "info": "Hypophysensteuerung.", "natur": "Schilddrüsenunterfunktion?"},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 5], "info": "Stresshormon.", "natur": "Ashwagandha, Stressreduktion."},
        "Vitamin B12": {"unit": "pg/mL", "ref": [300, 800], "info": "Nerven/Blutbildung.", "natur": "B-Komplex Kur."},
        "Folsäure": {"unit": "ng/mL", "ref": [5, 15], "info": "Zellteilung.", "natur": "Darmflora prüfen."}
    }
}

ALLERGIE_DATA = {
    "Gruppe: Futtermittel": ["Rind", "Huhn", "Lamm", "Schwein", "Pferd", "Fisch", "Weizen", "Mais", "Soya", "Reis", "Milchprodukte", "Ei"],
    "Gruppe: Milben & Pilze": ["Hausstaubmilben", "Vorratsmilben", "Schimmelpilz-Mix", "Malassezien"],
    "Gruppe: Pollen & Gräser": ["Baumpollen-Mix", "Gräser-Mix", "Unkraut-Mix"],
    "Gruppe: Insekten": ["Flohspeichel", "Biene", "Wespe", "Stechmücke"]
}

# --- 3. TABS ERSTELLEN ---
tab1, tab2, tab3 = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📑 Besitzer-Auswertung (Druck)"])

# --- TAB 1: LABORWERTE ---
with tab1:
    st.header("🐾 Patientenprofil & Laborbefund")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        besitzer = st.text_input("Name des Besitzers", "Halter-Name")
        tier_name = st.text_input("Name des Tieres", "Bello")
    with col_p2:
        tier_art = st.selectbox("Tierart", ["Hund", "Katze", "Kaninchen", "Meerschweinchen", "Pferd"])
        tier_alter = st.text_input("Alter", "5 Jahre")
    with col_p3:
        geschlecht = st.selectbox("Geschlecht", ["Männlich", "Weiblich"])
        kastriert = st.selectbox("Status", ["Intakt", "Kastriert"])

    st.divider()
    
    ergebnisse = {}
    for gruppe, parameter in LAB_DATA.items():
        with st.expander(f"🔹 {gruppe}", expanded=False):
            for p_name, p_info in parameter.items():
                col1, col2, col3, col4 = st.columns([0.5, 1, 1, 1])
                with col1:
                    aktiv = st.checkbox("", key=f"check_{p_name}")
                with col2:
                    st.markdown(f"**{p_name}**")
                if aktiv:
                    with col3:
                        wert = st.number_input(f"Wert ({p_info['unit']})", key=f"val_{p_name}", format="%.2f")
                    with col4:
                        ref_min = st.number_input("Ref Min", value=float(p_info['ref'][0]), key=f"min_{p_name}")
                        ref_max = st.number_input("Ref Max", value=float(p_info['ref'][1]), key=f"max_{p_name}")
                    ergebnisse[p_name] = {"wert": wert, "ref": [ref_min, ref_max], "gruppe": gruppe}

    st.divider()
    anmerkung_labor = st.text_area("Eigene fachliche Anmerkungen zu den Laborwerten", "")

# --- TAB 2: ALLERGIESCAN ---
with tab2:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    allergie_ergebnisse = {}
    
    for gruppe, allergene in ALLERGIE_DATA.items():
        st.subheader(gruppe)
        cols = st.columns(2)
        for i, allergen in enumerate(allergene):
            with cols[i % 2]:
                c1, c2 = st.columns([0.2, 0.8])
                with c1:
                    a_aktiv = st.checkbox("", key=f"alg_{allergen}")
                with c2:
                    st.markdown(f"**{allergen}**")
                if a_aktiv:
                    grad = st.selectbox(f"Ergebnis für {allergen}", ["Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"grad_{allergen}")
                    allergie_ergebnisse[allergen] = grad
        st.divider()

    anmerkung_allergie = st.text_area("Eigene fachliche Anmerkungen zur Allergologie", "")

# --- TAB 3: AUSWERTUNG ---
with tab3:
    st.markdown('<div class="no-print">🖨️ Drücken Sie <b>Strg + P</b> zum Drucken oder Speichern.</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="report-box">
        <h1 style="text-align: center; color: #16a085;">📑 Klinischer Befundbericht</h1>
        <hr>
        <h3>👤 Patientenprofil</h3>
        <p><b>Besitzer:</b> {besitzer} | <b>Tier:</b> {tier_name} ({tier_art})<br>
        <b>Alter:</b> {tier_alter} | <b>Geschlecht:</b> {geschlecht} ({kastriert})<br>
        <b>Datum der Untersuchung:</b> {date.today().strftime('%d.%m.%Y')}</p>
    </div>
    """, unsafe_allow_html=True)

    # Labor-Auswertung
    if ergebnisse:
        st.markdown("### 🧪 Klinische Parameter & Analyse")
        for p_name, data in ergebnisse.items():
            wert = data["wert"]
            r_min, r_max = data["ref"]
            p_info = None
            for g in LAB_DATA.values():
                if p_name in g: p_info = g[p_name]
            
            status_class = "status-ok"
            status_text = "Normal"
            if wert > r_max:
                status_class = "status-up"
                status_text = "Erhöht ↑"
            elif wert < r_min:
                status_class = "status-down"
                status_text = "Niedrig ↓"
            
            st.markdown(f"""
            <div class="report-box">
                <span style="font-size: 1.2rem;"><b>{p_name}:</b> {wert} {p_info['unit']}</span> 
                <span class="{status_class}">({status_text})</span><br>
                <small>Referenzbereich: {r_min} - {r_max} {p_info['unit']}</small><br>
                <p style="margin-top:10px;"><b>Bedeutung:</b> {p_info['info']}</p>
                <p style="color: #16a085;"><b>Naturheilkundlicher Ansatz:</b> {p_info['natur']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        if anmerkung_labor:
            st.markdown(f"**Zusätzliche fachliche Analyse:** {anmerkung_labor}")

    # Allergie-Auswertung
    if allergie_ergebnisse:
        st.divider()
        st.markdown("### 🛡️ Allergologische Befundung")
        for allergen, grad in allergie_ergebnisse.items():
            st.markdown(f"""
            <div class="report-box">
                <b>Allergen: {allergen}</b> — <span class="status-up">Reaktion: {grad}</span><br>
                <p style="color: #16a085; margin-top:5px;"><b>Empfehlung:</b> Allergenkarenz, Darmsanierung zur Immunmodulation, Omega-3 Fettsäuren.</p>
            </div>
            """, unsafe_allow_html=True)
        
        if anmerkung_allergie:
            st.markdown(f"**Zusätzliche fachliche Analyse (Allergie):** {anmerkung_allergie}")

    st.markdown("<hr><center><small>Erstellt von 2 HANDS 4 PAWS | Ernährungs- & Laborberatung</small></center>", unsafe_allow_html=True)
