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
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUR LABORATORIUM ---
LAB_DATA = {
    "Nierenprofil": {
        "Harnstoff": {"unit": "mg/dL", "ref": [10, 30], "info": "Abfallprodukt Proteinstoffwechsel.", "natur": "Solidago, Lespedeza sieboldii, viel frisches Wasser."},
        "Kreatinin": {"unit": "mg/dL", "ref": [0.5, 1.5], "info": "Muskelstoffwechsel-Produkt, Nierenfilter-Indikator.", "natur": "Süßholzwurzel (moderat), Brennnesselsamen."},
        "SDMA": {"unit": "µg/dL", "ref": [0, 14], "info": "Früherkennung Nierenfunktionsverlust.", "natur": "Phosphatarme Diät, Omega-3-Fettsäuren."},
        "Gesamtprotein": {"unit": "g/dL", "ref": [5.4, 7.5], "info": "Eiweißhaushalt.", "natur": "Prüfung der Darmresorption / Leberfunktion."},
        "Albumin": {"unit": "g/dL", "ref": [2.5, 4.0], "info": "Wichtigstes Transportprotein.", "natur": "Hochwertiges Protein füttern."}
    },
    "Leber & Pankreas": {
        "ALT (GPT)": {"unit": "U/L", "ref": [5, 100], "info": "Leberspezifisches Enzym.", "natur": "Mariendistel (Silymarin), Artischocke."},
        "ALKP (AP)": {"unit": "U/L", "ref": [10, 150], "info": "Gallengänge / Knochen.", "natur": "Löwenzahnwurzel, Curcuma."},
        "GLDH": {"unit": "U/L", "ref": [0, 10], "info": "Hinweis auf schwere Leberschädigung.", "natur": "Leberkur, Vitamin B-Komplex."},
        "Bilirubin": {"unit": "mg/dL", "ref": [0, 0.3], "info": "Gallenfarbstoff.", "natur": "Gallefluss anregen mit Schafgarbe."},
        "Spec fPL / cPL": {"unit": "µg/L", "ref": [0, 200], "info": "Spezifische Pankreaslipase.", "natur": "Fettarme Diät, Pankreasenzyme, Vitamin B12."},
        "TLI": {"unit": "µg/L", "ref": [5, 35], "info": "Hinweis auf EPI.", "natur": "Substitution von Pankreasenzymen."}
    },
    "Blutzucker & Fette": {
        "Glukose": {"unit": "mg/dL", "ref": [70, 120], "info": "Momentaufnahme Zucker.", "natur": "Heidelbeerblätter, Chrom."},
        "Fruktosamin": {"unit": "µmol/L", "ref": [200, 340], "info": "Langzeitzucker (2-3 Wochen).", "natur": "Konstante Fütterungszeiten, Rohfaser."},
        "Cholesterin": {"unit": "mg/dL", "ref": [100, 300], "info": "Fettstoffwechsel.", "natur": "Lecithin, Ballaststoffe."},
        "Triglyzeride": {"unit": "mg/dL", "ref": [20, 150], "info": "Neutralfette.", "natur": "Omega-3-Öle, Bewegung."}
    },
    "Elektrolyte & Mineralstoffe": {
        "Calcium": {"unit": "mmol/L", "ref": [2.3, 3.0], "info": "Knochen, Herz, Muskeln.", "natur": "Eierschalenpulver bei Mangel (BARF prüfen)."},
        "Phosphor": {"unit": "mmol/L", "ref": [0.8, 1.6], "info": "Nierengegenspieler zu Calcium.", "natur": "Phosphatbinder bei CNE."},
        "Magnesium": {"unit": "mmol/L", "ref": [0.7, 1.1], "info": "Nerven und Muskeln.", "natur": "Magnesiumbisglycinat."},
        "Natrium": {"unit": "mmol/L", "ref": [140, 155], "info": "Wasserhaushalt.", "natur": "Flüssigkeitszufuhr prüfen."},
        "Kalium": {"unit": "mmol/L", "ref": [3.5, 5.1], "info": "Herzrhythmus.", "natur": "Bananen (moderat) bei Mangel."}
    },
    "Hormone & Vitamine": {
        "T4 (Gesamt)": {"unit": "µg/dL", "ref": [1.0, 4.0], "info": "Schilddrüsenhauptwert.", "natur": "Seealgenmehl (nur bei Mangel!), Jodkontrolle."},
        "TSH": {"unit": "ng/mL", "ref": [0, 0.5], "info": "Steuerungshormon Schilddrüse.", "natur": "Bei SDU: Schilddrüsenextrakt o. Forthyron."},
        "Cortisol": {"unit": "µg/dL", "ref": [1, 5], "info": "Nebennierenhormon (Stress).", "natur": "Adaptogene (Ashwagandha), Stressmanagement."},
        "Vitamin B12": {"unit": "pg/mL", "ref": [300, 800], "info": "Wichtig für Blutbildung/Nerven.", "natur": "B12-Tropfen, Bierhefe."},
        "Folsäure": {"unit": "ng/mL", "ref": [4, 15], "info": "Darmschleimhaut-Indikator.", "natur": "Darmsanierung, grünes Gemüse."},
        "proBNP": {"unit": "pmol/L", "ref": [0, 900], "info": "Herzmuskeldehnungswert.", "natur": "Weißdorn (Crataegus), Taurin, Omega-3."}
    },
    "Hämatologie (Blutbild)": {
        "Leukozyten": {"unit": "G/L", "ref": [6, 12], "info": "Immunsystem (Abwehr).", "natur": "Echinacea, Propolis, Hagebutte."},
        "Erythrozyten": {"unit": "T/L", "ref": [5.5, 8.5], "info": "Rote Blutkörperchen (Sauerstoff).", "natur": "Eisenkraut, Rote Beete."},
        "Hämoglobin": {"unit": "g/dL", "ref": [15, 19], "info": "Blutfarbstoff.", "natur": "Eisen (Blut, Leber), Vitamin C."},
        "Hämatokrit": {"unit": "%", "ref": [44, 52], "info": "Zähigkeit des Blutes.", "natur": "Trinkmenge optimieren."},
        "Thrombozyten": {"unit": "G/L", "ref": [150, 500], "info": "Blutgerinnung.", "natur": "Vitamin K1."},
        "Eosinophile": {"unit": "%", "ref": [0, 6], "info": "Allergie / Parasiten.", "natur": "Schwarzkümmelöl, Wurmkur/Kotest."}
    }
}

ALLERGENE = [
    "Rind", "Huhn", "Lamm", "Schwein", "Ente", "Fisch", "Getreide/Weizen", "Mais", "Soya", "Milchprodukte",
    "Hausstaubmilbe", "Vorratsmilbe", "Gräserpollen", "Birke", "Beifuss", "Flohspeichel"
]

# --- 3. UI TABS ---
st.title("🔬 Klinischer Labor-Dolmetscher & Befundanalyse")

tab1, tab2, tab3 = st.tabs(["📋 Laborwerte eingeben", "🛡️ Allergiescan", "📄 Besitzer-Auswertung (Druck)"])

# --- TAB 1: LABORWERTE ---
with tab1:
    st.header("🐾 Tierprofil & Befunde")
    c1, c2, c3 = st.columns(3)
    with c1:
        t_name = st.text_input("Name des Tieres", "Bello")
        t_art = st.selectbox("Tierart", ["Hund", "Katze", "Kaninchen", "Meerschweinchen", "Pferd"])
    with c2:
        t_alter = st.number_input("Alter (Jahre)", 0, 40, 5)
        t_geschlecht = st.radio("Geschlecht", ["Männlich", "Weiblich"], horizontal=True)
    with c3:
        t_kastriert = st.checkbox("Kastriert")
        t_datum = st.date_input("Labor-Datum", date.today())

    st.divider()
    
    st.session_state.labor_ergebnisse = {}

    for gruppe, werte in LAB_DATA.items():
        with st.expander(gruppe):
            for wert, details in werte.items():
                col_check, col_name, col_val, col_min, col_max, col_unit = st.columns([0.5, 2, 2, 1, 1, 1])
                with col_check:
                    aktiv = st.checkbox("", key=f"check_{wert}")
                with col_name:
                    st.write(f"**{wert}**")
                with col_val:
                    val = st.number_input("Wert", value=0.0, format="%.2f", key=f"val_{wert}", label_visibility="collapsed")
                with col_min:
                    ref_min = st.number_input("Min", value=float(details["ref"][0]), key=f"min_{wert}", label_visibility="collapsed")
                with col_max:
                    ref_max = st.number_input("Max", value=float(details["ref"][1]), key=f"max_{wert}", label_visibility="collapsed")
                with col_unit:
                    st.caption(details["unit"])
                
                if aktiv:
                    st.session_state.labor_ergebnisse[wert] = {
                        "wert": val, "min": ref_min, "max": ref_max, "unit": details["unit"],
                        "info": details["info"], "natur": details["natur"], "gruppe": gruppe
                    }

# --- TAB 2: ALLERGIESCAN ---
with tab2:
    st.header("🛡️ Allergiescan & Unverträglichkeiten")
    st.info("Wählen Sie die Reaktionen aus dem Laborbericht aus.")
    
    st.session_state.allergie_ergebnisse = {}
    
    # Grid für Allergene
    cols = st.columns(2)
    for i, allergene in enumerate(ALLERGENE):
        with cols[i % 2]:
            c_inner1, c_inner2 = st.columns([1, 3])
            with c_inner1:
                a_aktiv = st.checkbox("", key=f"alg_{allergene}")
            with c_inner2:
                st.write(f"**{allergene}**")
            
            if a_aktiv:
                grad = st.select_slider(f"Reaktion für {allergene}", options=["Leicht", "Mittelgradig", "Hochgradig"], key=f"grad_{allergene}")
                st.session_state.allergie_ergebnisse[allergene] = grad

# --- TAB 3: BESITZER-AUSWERTUNG ---
with tab3:
    st.header(f"📄 Befundbericht: {t_name}")
    
    if st.button("🖨️ Bericht drucken (Strg + P)"):
        st.info("Bitte nutzen Sie das Druckmenü Ihres Browsers.")

    # Kopfbereich
    st.markdown(f"""
    <div class="report-box">
        <h3>Patientenprofil</h3>
        <b>Name:</b> {t_name} | <b>Art:</b> {t_art} | <b>Alter:</b> {t_alter} Jahre<br>
        <b>Geschlecht:</b> {t_geschlecht} ({'kastriert' if t_kastriert else 'intakt'})<br>
        <b>Datum der Untersuchung:</b> {t_datum.strftime('%d.%m.%Y')}
    </div>
    """, unsafe_allow_html=True)

    # 1. Klinische Laboranalyse
    st.subheader("1. Klinische Parameter & Auswertung")
    if not st.session_state.get("labor_ergebnisse"):
        st.warning("Keine Laborwerte zur Auswertung ausgewählt.")
    else:
        for wert, d in st.session_state.labor_ergebnisse.items():
            status = "status-ok"
            hinweis = "Im Referenzbereich."
            arrow = "↔️"
            
            if d["wert"] > d["max"]:
                status = "status-up"
                hinweis = f"Erhöht. {d['info']}"
                arrow = "⬆️"
            elif d["wert"] < d["min"] and d["wert"] > 0:
                status = "status-down"
                hinweis = f"Niedrig. {d['info']}"
                arrow = "⬇️"
            
            if d["wert"] > 0:
                st.markdown(f"""
                <div style="border-left: 5px solid {'#2ecc71' if status=='status-ok' else '#e74c3c'}; padding: 10px; margin-bottom: 5px; background: white;">
                    <span style="font-size: 1.1rem;">{arrow} <b>{wert}</b>: {d['wert']} {d['unit']} </span> 
                    <span style="color: grey;">(Ref: {d['min']} - {d['max']})</span><br>
                    <small><i>{hinweis}</i></small><br>
                    <div style="margin-top: 5px; color: #16a085;"><b>🌿 Naturheilkundlicher Ansatz:</b> {d['natur']}</div>
                </div>
                """, unsafe_allow_html=True)

    # 2. Allergie-Auswertung
    st.subheader("2. Allergologische Befunde")
    if not st.session_state.get("allergie_ergebnisse"):
        st.write("Keine Allergien dokumentiert.")
    else:
        for alg, grad in st.session_state.allergie_ergebnisse.items():
            st.warning(f"⚠️ **{alg}**: Stufe {grad}")
            if grad == "Hochgradig":
                st.error(f"Dringende Meidung von {alg} empfohlen!")

    # 3. Zusammenfassung
    st.subheader("3. Zusammenfassende Empfehlung")
    st.text_area("Therapeutische Anmerkungen", "Basierend auf den vorliegenden Werten empfehle ich...", height=150)
    
    st.divider()
    st.caption("Dieser Bericht dient der Information des Besitzers und ersetzt keine tierärztliche Diagnose. Alle naturheilkundlichen Empfehlungen sind als Unterstützung zu verstehen.")
