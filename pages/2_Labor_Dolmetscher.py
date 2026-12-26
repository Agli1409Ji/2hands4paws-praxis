import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labor Dolmetscher", layout="wide")

st.markdown("""
<style>
    /* Bericht-Design */
    .report-box { padding: 20px; border-radius: 10px; border: 1px solid #ddd; background-color: #ffffff; color: black; margin-bottom: 20px; }
    .status-up { color: #e74c3c; font-weight: bold; }
    .status-down { color: #3498db; font-weight: bold; }
    .status-ok { color: #2ecc71; }
    .lab-row { margin-bottom: 15px; padding: 10px; border-bottom: 1px solid #eee; }
    
    /* Druck-Optimierung für mehrere Seiten */
    @media print {
        [data-testid="stSidebar"], .stTabs [role="tablist"], .no-print { display: none !important; }
        .main { padding: 0 !important; background-color: white !important; }
        .report-box { border: none; padding: 0; }
        html, body { height: auto !important; overflow: visible !important; }
        /* Verhindert das Abschneiden von Inhalten am Seitenende */
        div, table, p { page-break-inside: avoid; }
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
    "Hormone & Spezialwerte": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.5, 4.0], "info": "Schilddrüse.", "natur": "Seealgenmehl (nur bei Mangel)."},
        "TSH": {"unit": "ng/mL", "ref": [0, 0.5], "info": "Hypophysensteuerung.", "natur": "Schilddrüsenunterstützung."},
        "proBNP": {"unit": "pmol/L", "ref": [0, 900], "info": "Herzmuskeldehnung.", "natur": "Weißdorn (Crataegus), Taurin."},
        "Vitamin B12": {"unit": "pg/mL", "ref": [300, 800], "info": "Darmschleimhaut.", "natur": "B12-Kur, Darmaufbau."},
        "Folsäure": {"unit": "ng/mL", "ref": [4, 15], "info": "Darmflora/Dünndarm.", "natur": "Präbiotika, Dysbiose-Check."},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 4], "info": "Stresshormon.", "natur": "Ashwagandha, Entspannung."}
    }
}

# --- 3. ALLERGIE-GRUPPEN ---
ALLERGY_GROUPS = {
    "Gruppe: Futtermittel": ["Rind", "Huhn", "Lamm", "Schwein", "Ente", "Pute", "Lachs", "Weißfisch", "Weizen", "Mais", "Soya", "Reis", "Kartoffel", "Ei"],
    "Gruppe: Milben & Pilze": ["Hausstaubmilben", "Vorratsmilben", "Acarus siro", "Tyrophagus", "Malassezien", "Aspergillus"],
    "Gruppe: Pollen & Gräser": ["Birke", "Hasel", "Erle", "Beifuß", "Wegerich", "Gräser-Mix", "Roggen"],
    "Gruppe: Insekten": ["Flohspeichel", "Biene", "Wespe", "Stechmücke (Culex)"]
}

# --- 4. APP-LAYOUT ---
st.title("🩺 Klinischer Labor-Dolmetscher & Befundanalyse")

t1, t2, t3 = st.tabs(["🧪 Laborwerte eingeben", "🛡️ Allergiescan", "📑 Besitzer-Auswertung (Druck)"])

# --- TAB 1: LABORWERTE ---
with t1:
    st.header("📋 Patientendaten")
    c1, c2, c3 = st.columns(3)
    p_besitzer = c1.text_input("Name des Besitzers", "")
    p_name = c2.text_input("Name des Tieres", "Bello")
    p_art = c3.selectbox("Tierart", ["Hund", "Katze", "Pferd", "Kaninchen", "Meerschweinchen"])
    
    c4, c5, c6 = st.columns(3)
    p_alter = c4.text_input("Alter (z.B. 5 Jahre)", "")
    p_geschlecht = c5.selectbox("Geschlecht", ["Männlich", "Weiblich"])
    p_status = c6.selectbox("Status", ["Intakt", "Kastriert"])
    
    st.divider()
    
    active_lab_results = {}
    
    for group, params in LAB_DATA.items():
        with st.expander(f"🔹 {group}", expanded=False):
            for p_name_lab, p_info in params.items():
                col_check, col_val, col_min, col_max = st.columns([0.5, 2, 1, 1])
                is_active = col_check.checkbox("", key=f"check_{p_name_lab}")
                if is_active:
                    val = col_val.number_input(f"{p_name_lab} ({p_info['unit']})", value=0.0, step=0.1, key=f"val_{p_name_lab}")
                    ref_min = col_min.number_input("Ref Min", value=float(p_info['ref'][0]), key=f"min_{p_name_lab}")
                    ref_max = col_max.number_input("Ref Max", value=float(p_info['ref'][1]), key=f"max_{p_name_lab}")
                    active_lab_results[p_name_lab] = {
                        "val": val, "min": ref_min, "max": ref_max, 
                        "info": p_info['info'], "natur": p_info['natur'], "group": group
                    }

    st.divider()
    anmerkung_lab = st.text_area("🖋️ Eigene fachliche Anmerkungen zu den klinischen Parametern", 
                                 placeholder="Hier können Sie zusätzliche Tipps oder Beobachtungen notieren...")

# --- TAB 2: ALLERGIESCAN ---
with t2:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    active_allergies = {}
    
    for group, allergens in ALLERGY_GROUPS.items():
        st.subheader(group)
        cols = st.columns(2)
        for i, alg in enumerate(allergens):
            col_idx = i % 2
            with cols[col_idx]:
                c_alg, c_res = st.columns([1, 1])
                is_alg = c_alg.checkbox(alg, key=f"alg_{alg}")
                if is_alg:
                    res = c_res.selectbox("Ergebnis", ["Gering (1)", "Mittelgradig (2)", "Hochgradig (3/4)"], key=f"res_{alg}")
                    active_allergies[alg] = {"res": res, "group": group}
    
    st.divider()
    anmerkung_alg = st.text_area("🖋️ Eigene fachliche Anmerkungen zur Allergologie", 
                                 placeholder="Notieren Sie hier spezifische Karenz-Empfehlungen oder naturheilkundliche Ansätze...")

# --- TAB 3: AUSWERTUNG ---
with t3:
    st.markdown("### 📑 Erstellter Befundbericht")
    st.info("💡 Nutzen Sie **Strg + P** zum Drucken oder Speichern als PDF.")
    
    # Der eigentliche Bericht-Container
    st.markdown(f"""
    <div class="report-box">
        <center><h2>Befundbericht: {p_name}</h2></center>
        <hr>
        <p><b>Besitzer:</b> {p_besitzer} | <b>Tierart:</b> {p_art} | <b>Alter:</b> {p_alter}<br>
        <b>Geschlecht:</b> {p_geschlecht} | <b>Status:</b> {p_status} | <b>Datum:</b> {date.today().strftime('%d.%m.%Y')}</p>
    """, unsafe_allow_html=True)
    
    # 1. KLINISCHE PARAMETER
    if active_lab_results:
        st.markdown("### 1. Klinische Parameter & Analyse")
        for p, data in active_lab_results.items():
            status_class = "status-ok"
            status_text = "Normal"
            if data['val'] > data['max']:
                status_class = "status-up"
                status_text = "Erhöht ↑"
            elif data['val'] < data['min']:
                status_class = "status-down"
                status_text = "Niedrig ↓"
            
            st.markdown(f"""
            <div class="lab-row">
                <b>{p}:</b> {data['val']} {LAB_DATA[data['group']][p]['unit']} 
                (Ref: {data['min']} - {data['max']}) → <span class="{status_class}">{status_text}</span><br>
                <small><i>Bedeutung:</i> {data['info']}</small><br>
                <span style="color: #16a085;">🌿 <b>Naturheilkundlicher Ansatz:</b> {data['natur']}</span>
            </div>
            """, unsafe_allow_html=True)
        
        if anmerkung_lab:
            st.markdown(f"**Zusätzliche Anmerkungen:**\n\n{anmerkung_lab}")

    # 2. ALLERGIESCAN
    if active_allergies:
        st.markdown("<br>### 2. Allergiescan & Unverträglichkeiten", unsafe_allow_html=True)
        for alg, data in active_allergies.items():
            st.markdown(f"✅ **{alg}**: {data['res']} ({data['group']})")
        
        st.markdown("""
        <div style="background-color: #e8f6f3; padding: 15px; border-radius: 5px; margin-top: 10px;">
            <b style="color: #16a085;">🌿 Naturheilkundliche Strategie bei Allergien:</b><br>
            - <b>Darm-Sanierung:</b> Da 80% des Immunsystems im Darm sitzen (Symbioselenkung).<br>
            - <b>Entzündungshemmung:</b> Einsatz von Omega-3-Fettsäuren und Schwarzkümmelöl (nicht bei Katzen!).<br>
            - <b>Desensibilisierung:</b> Unterstützung durch Homöopathie oder Phytotherapie (z.B. Brennnesselextrakt als natürliches Antihistaminikum).<br>
            - <b>Hautbarriere:</b> Lokale Pflege mit Nachtkerzenöl oder Silber-Spray bei Juckreiz.
        </div>
        """, unsafe_allow_html=True)
        
        if anmerkung_alg:
            st.markdown(f"**Anmerkungen zur Allergologie:**\n\n{anmerkung_alg}")

    if not active_lab_results and not active_allergies:
        st.warning("Keine Daten für den Bericht ausgewählt.")

    st.markdown("</div>", unsafe_allow_html=True)
    st.caption("Dieser Bericht dient der Information und ersetzt im Akutfall nicht den Tierarztbesuch.")
