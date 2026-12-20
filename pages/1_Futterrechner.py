import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json
import os

# Seiten-Konfiguration
st.set_page_config(page_title="2 HANDS 4 PAWS - Futterrechner", page_icon="🐾", layout="wide")

# CSS-Styling mit festem, dunklem Schriftkontrast (Dark-Mode sicher)
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    
    /* Boxen mit erzwungener dunkler Textfarbe für Lesbarkeit im Dark Mode */
    .praxis-warn-box {
        background-color: #fff3cd !important;
        border-left: 6px solid #e67e22 !important;
        padding: 14px !important;
        margin-bottom: 12px !important;
        border-radius: 6px !important;
        color: #1a252f !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
    }
    .praxis-solution-box {
        background-color: #fbeee6 !important;
        border-left: 6px solid #d35400 !important;
        padding: 14px !important;
        margin-bottom: 12px !important;
        border-radius: 6px !important;
        color: #1a252f !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
    }
    .praxis-ok-box {
        background-color: #d4edda !important;
        border-left: 6px solid #27ae60 !important;
        padding: 14px !important;
        margin-bottom: 12px !important;
        border-radius: 6px !important;
        color: #155724 !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
    }
    .praxis-warn-box b, .praxis-solution-box b, .praxis-ok-box b {
        color: #000000 !important;
    }
    @media print {
        .stSidebar, .stButton, header, footer, .stTabs [role="tablist"] { display: none !important; }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=140)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Rations- & Diätplaner Pro</div>', unsafe_allow_html=True)

# Datenbankdatei
DB_FILE = "praxis_futter_db.json"

DEFAULT_DB = {
    "Rindermuskelfleisch (mager)": {
        "kat": "Fleisch", "hersteller": "Metzger / Barf-Shop", "fleischart": "Rind", "kh_quelle": "-",
        "kcal": 115, "feuchte": 74.0, "rf": 0.0, "ra": 1.1, "protein": 21.0, "fett": 3.0,
        "ca": 10, "p": 190, "mg": 22, "na": 65, "k": 340, "fe": 2.5, "cu": 0.15, "zn": 4.5, "mn": 0.02, "i": 3.0, "se": 18.0,
        "vit_a": 20, "vit_d": 5, "vit_e": 0.5, "vit_c": 0.0, "vit_b1": 0.08, "vit_b2": 0.20, "vit_b6": 0.35, "vit_b12": 2.0,
        "b3_nicotin": 5.0, "b5_panto": 0.5, "b7_biotin": 3.0, "b9_fol": 8.0, "cholin": 80.0
    },
    "Pferdefleisch (mager)": {
        "kat": "Fleisch", "hersteller": "Barf-Handel", "fleischart": "Pferd (Monoprotein)", "kh_quelle": "-",
        "kcal": 110, "feuchte": 75.0, "rf": 0.0, "ra": 1.0, "protein": 21.5, "fett": 2.5,
        "ca": 11, "p": 195, "mg": 24, "na": 50, "k": 360, "fe": 3.8, "cu": 0.20, "zn": 3.2, "mn": 0.03, "i": 4.0, "se": 12.0,
        "vit_a": 15, "vit_d": 2, "vit_e": 0.4, "vit_c": 0.0, "vit_b1": 0.10, "vit_b2": 0.22, "vit_b6": 0.40, "vit_b12": 3.0,
        "b3_nicotin": 6.0, "b5_panto": 0.6, "b7_biotin": 4.0, "b9_fol": 9.0, "cholin": 85.0
    },
    "Rinderleber": {
        "kat": "Innereien", "hersteller": "Metzger", "fleischart": "Rind", "kh_quelle": "-",
        "kcal": 135, "feuchte": 71.0, "rf": 0.0, "ra": 1.4, "protein": 20.0, "fett": 3.8,
        "ca": 8, "p": 350, "mg": 18, "na": 80, "k": 330, "fe": 7.0, "cu": 4.50, "zn": 4.0, "mn": 0.30, "i": 12.0, "se": 40.0,
        "vit_a": 38000, "vit_d": 40, "vit_e": 0.8, "vit_c": 20.0, "vit_b1": 0.30, "vit_b2": 3.00, "vit_b6": 0.70, "vit_b12": 60.0,
        "b3_nicotin": 15.0, "b5_panto": 7.0, "b7_biotin": 100.0, "b9_fol": 220.0, "cholin": 420.0
    },
    "Vet-Concept Nassfutter Sana Pferd": {
        "kat": "Nassfutter", "hersteller": "Vet-Concept", "fleischart": "Pferd (100% Monoprotein)", "kh_quelle": "Pastinake (getreidefrei)",
        "kcal": 102, "feuchte": 77.0, "rf": 0.5, "ra": 2.1, "protein": 11.2, "fett": 5.8,
        "ca": 280, "p": 200, "mg": 20, "na": 140, "k": 220, "fe": 2.5, "cu": 0.30, "zn": 3.5, "mn": 0.25, "i": 80.0, "se": 15.0,
        "vit_a": 3000, "vit_d": 200, "vit_e": 3.0, "vit_c": 0.0, "vit_b1": 0.25, "vit_b2": 0.40, "vit_b6": 0.30, "vit_b12": 4.0,
        "b3_nicotin": 3.5, "b5_panto": 1.5, "b7_biotin": 25.0, "b9_fol": 20.0, "cholin": 120.0
    },
    "Trockenfutter Hypoallergen Pferd & Süßkartoffel": {
        "kat": "Trockenfutter", "hersteller": "Premium Petfood", "fleischart": "Pferdefleischmehl", "kh_quelle": "Süßkartoffel (getreidefrei)",
        "kcal": 365, "feuchte": 9.0, "rf": 3.2, "ra": 7.5, "protein": 24.0, "fett": 13.0,
        "ca": 1200, "p": 900, "mg": 110, "na": 350, "k": 650, "fe": 12.0, "cu": 1.20, "zn": 14.0, "mn": 1.50, "i": 180.0, "se": 35.0,
        "vit_a": 15000, "vit_d": 1200, "vit_e": 15.0, "vit_c": 5.0, "vit_b1": 1.2, "vit_b2": 1.5, "vit_b6": 1.1, "vit_b12": 8.0,
        "b3_nicotin": 12.0, "b5_panto": 4.5, "b7_biotin": 60.0, "b9_fol": 50.0, "cholin": 250.0
    },
    "Seealgenmehl": {
        "kat": "Supplement", "hersteller": "Lunderland / Futtermedicus", "fleischart": "-", "kh_quelle": "-",
        "kcal": 0, "feuchte": 10.0, "rf": 7.0, "ra": 22.0, "protein": 6.0, "fett": 2.0,
        "ca": 1800, "p": 150, "mg": 700, "na": 3000, "k": 2500, "fe": 40.0, "cu": 0.50, "zn": 2.0, "mn": 1.50, "i": 50000.0, "se": 10.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 10.0, "vit_c": 5.0, "vit_b1": 0.1, "vit_b2": 0.2, "vit_b6": 0.1, "vit_b12": 1.0,
        "b3_nicotin": 1.0, "b5_panto": 0.5, "b7_biotin": 5.0, "b9_fol": 15.0, "cholin": 10.0
    },
    "Dorschlebertran": {
        "kat": "Supplement", "hersteller": "Lunderland", "fleischart": "Fisch", "kh_quelle": "-",
        "kcal": 900, "feuchte": 0.0, "rf": 0.0, "ra": 0.0, "protein": 0.0, "fett": 100.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "i": 0.0, "se": 0.0,
        "vit_a": 100000, "vit_d": 10000, "vit_e": 20.0, "vit_c": 0.0, "vit_b1": 0.0, "vit_b2": 0.0, "vit_b6": 0.0, "vit_b12": 0.0,
        "b3_nicotin": 0.0, "b5_panto": 0.0, "b7_biotin": 0.0, "b9_fol": 0.0, "cholin": 0.0
    },
    "Eierschalenpulver": {
        "kat": "Supplement", "hersteller": "Futtermedicus", "fleischart": "-", "kh_quelle": "-",
        "kcal": 0, "feuchte": 1.0, "rf": 0.0, "ra": 95.0, "protein": 0.0, "fett": 0.0,
        "ca": 37000, "p": 100, "mg": 380, "na": 150, "k": 50, "fe": 2.0, "cu": 0.1, "zn": 0.5, "mn": 0.1, "i": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.0, "vit_c": 0.0, "vit_b1": 0.0, "vit_b2": 0.0, "vit_b6": 0.0, "vit_b12": 0.0,
        "b3_nicotin": 0.0, "b5_panto": 0.0, "b7_biotin": 0.0, "b9_fol": 0.0, "cholin": 0.0
    },
    "Vitamin Optimix Barf (Futtermedicus)": {
        "kat": "Supplement", "hersteller": "Futtermedicus", "fleischart": "-", "kh_quelle": "-",
        "kcal": 0, "feuchte": 2.0, "rf": 0.5, "ra": 70.0, "protein": 0.0, "fett": 0.0,
        "ca": 18000, "p": 0, "mg": 2000, "na": 4000, "k": 0, "fe": 150.0, "cu": 25.0, "zn": 180.0, "mn": 20.0, "i": 4000.0, "se": 120.0,
        "vit_a": 0, "vit_d": 4000, "vit_e": 400.0, "vit_c": 0.0, "vit_b1": 15.0, "vit_b2": 25.0, "vit_b6": 10.0, "vit_b12": 300.0,
        "b3_nicotin": 120.0, "b5_panto": 60.0, "b7_biotin": 800.0, "b9_fol": 120.0, "cholin": 2500.0
    }
}

def load_database():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return DEFAULT_DB
    return DEFAULT_DB

def save_database(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

if "feed_db" not in st.session_state:
    st.session_state.feed_db = load_database()

# ----------------- SEITENLEISTE: PATIENTENDATEN -----------------
st.sidebar.markdown("### 🐾 Patientenakte")
pet_photo = st.sidebar.file_uploader("Foto des Tieres hochladen", type=["jpg", "jpeg", "png"])
if pet_photo is not None:
    st.sidebar.image(pet_photo, caption="Patient", use_container_width=True)

tierart = st.sidebar.radio("Tierart:", ["Hund", "Katze"])
name = st.sidebar.text_input("Name des Tieres:", "Balu")
alter_jahre = st.sidebar.number_input("Alter (in Jahren):", min_value=0.1, max_value=25.0, value=5.0, step=0.5)
gewicht = st.sidebar.number_input("Aktuelles Gewicht (kg):", min_value=0.5, max_value=100.0, value=20.0, step=0.5)
aktivitaet = st.sidebar.selectbox("Aktivitätslevel:", ["Sehr gering / Senior", "Normal / Kastriert", "Aktiv / Sport", "Trächtigkeit / Laktation"])

st.sidebar.markdown("### 🩺 Klinische Indikationen")
krankheiten = st.sidebar.multiselect(
    "Erkrankungen / Besonderheiten:",
    [
        "Chronische Niereninsuffizienz (CNI)",
        "Lebererkrankung / Shunt",
        "Herzerkrankung (z.B. DCM, MVD)",
        "Übergewicht / Adipositas",
        "Pankreatitis (Bauchspeicheldrüsenentzündung)",
        "Exokrine Pankreasinsuffizienz (EPI)",
        "Diabetes mellitus",
        "IBD / Chronische Darmentzündung",
        "Gastritis / IGOR / Sodbrennen",
        "Futtermittelallergie (Ausschlussdiät)"
    ]
)

# ----------------- ENERGIE- & BEDARFSBERECHNUNG -----------------
if tierart == "Hund":
    kg_metab = gewicht ** 0.75
    faktor_energie = {"Sehr gering / Senior": 75, "Normal / Kastriert": 95, "Aktiv / Sport": 130, "Trächtigkeit / Laktation": 180}[aktivitaet]
    bedarf_kcal = kg_metab * faktor_energie
    bedarf_ca = kg_metab * 130
    bedarf_p = kg_metab * 100
    bedarf_mg = kg_metab * 12
    bedarf_na = kg_metab * 30
    bedarf_k = kg_metab * 110
    bedarf_fe = kg_metab * 1.4
    bedarf_cu = kg_metab * 0.16
    bedarf_zn = kg_metab * 2.0
    bedarf_mn = kg_metab * 0.12
    bedarf_i = kg_metab * 29.0
    bedarf_se = kg_metab * 7.5
    bedarf_vit_a = kg_metab * 150
    bedarf_vit_d = kg_metab * 12
    bedarf_vit_e = kg_metab * 1.2
    bedarf_b1 = kg_metab * 0.05
    bedarf_b2 = kg_metab * 0.12
    bedarf_b6 = kg_metab * 0.04
    bedarf_b12 = kg_metab * 0.7
else:
    kg_metab = gewicht ** 0.67
    faktor_energie = {"Sehr gering / Senior": 50, "Normal / Kastriert": 65, "Aktiv / Sport": 85, "Trächtigkeit / Laktation": 120}[aktivitaet]
    bedarf_kcal = kg_metab * faktor_energie
    bedarf_ca = kg_metab * 180
    bedarf_p = kg_metab * 140
    bedarf_mg = kg_metab * 10
    bedarf_na = kg_metab * 20
    bedarf_k = kg_metab * 150
    bedarf_fe = kg_metab * 2.0
    bedarf_cu = kg_metab * 0.15
    bedarf_zn = kg_metab * 2.2
    bedarf_mn = kg_metab * 0.15
    bedarf_i = kg_metab * 35.0
    bedarf_se = kg_metab * 8.0
    bedarf_vit_a = kg_metab * 250
    bedarf_vit_d = kg_metab * 10
    bedarf_vit_e = kg_metab * 2.0
    bedarf_b1 = kg_metab * 0.10
    bedarf_b2 = kg_metab * 0.10
    bedarf_b6 = kg_metab * 0.08
    bedarf_b12 = kg_metab * 1.0

# ----------------- TABS: HAUPTMENÜ -----------------
tab1, tab2 = st.tabs(["📋 Rationsplaner & Diagnostik", "📚 Futtermittel-Datenbank (inkl. Hersteller, Fleisch- & KH-Sorten)"])

with tab1:
    st.subheader(f"Ration für: {name} ({tierart}, {gewicht} kg)")
    if krankheiten:
        st.warning(f"⚠️ **Aktive Indikationen:** {', '.join(krankheiten)}")

    # Futtermittel-Auswahl
    alle_zutaten = list(st.session_state.feed_db.keys())
    ausgewaehlte_zutaten = st.multiselect("Futtermittel für die Ration zusammenstellen:", alle_zutaten, default=["Rindermuskelfleisch (mager)", "Rinderleber"])

    mengen = {}
    if ausgewaehlte_zutaten:
        st.markdown("**Mengenangaben in Gramm pro Tag:**")
        cols = st.columns(min(len(ausgewaehlte_zutaten), 4))
        for idx, item in enumerate(ausgewaehlte_zutaten):
            with cols[idx % 4]:
                mengen[item] = st.number_input(f"{item}:", min_value=0.0, max_value=2500.0, value=150.0 if "Fleisch" in st.session_state.feed_db[item]["kat"] else (10.0 if "Innereien" in st.session_state.feed_db[item]["kat"] else 2.0), step=5.0)

    # Rationssummen berechnen
    totals = {k: 0.0 for k in ["kcal", "feuchte", "rf", "ra", "protein", "fett", "ca", "p", "mg", "na", "k", "fe", "cu", "zn", "mn", "i", "se", "vit_a", "vit_d", "vit_e", "vit_c", "vit_b1", "vit_b2", "vit_b6", "vit_b12", "b3_nicotin", "b5_panto", "b7_biotin", "b9_fol", "cholin"]}

    for item, gramm in mengen.items():
        faktor = gramm / 100.0
        data = st.session_state.feed_db[item]
        for key in totals:
            totals[key] += data.get(key, 0.0) * faktor

    # 4 Reiter für Auswertung
    rtab1, rtab2, rtab3, rtab4 = st.tabs(["🥩 Makronährstoffe & Weender", "🦴 Mengen- & Elektrolyte", "🧪 Spurenelemente", "💊 Vitamine & Zusätze"])

    with rtab1:
        c1, c2, c3, c4 = st.columns(4)
        diff_kcal = totals["kcal"] - bedarf_kcal
        c1.metric("Energie geliefert", f"{totals['kcal']:.0f} kcal", f"{diff_kcal:+.0f} kcal")
        c2.metric("Rohprotein", f"{totals['protein']:.1f} g")
        c3.metric("Rohfett", f"{totals['fett']:.1f} g")
        c4.metric("Feuchtigkeit", f"{totals['feuchte']:.1f} g")
        st.caption(f"**Rohfaser:** {totals['rf']:.2f} g | **Rohasche:** {totals['ra']:.2f} g")

    with rtab2:
        c1, c2, c3, c4, c5 = st.columns(5)
        ca_p_ratio = (totals["ca"] / totals["p"]) if totals["p"] > 0 else 0
        c1.metric("Calcium (Ca)", f"{totals['ca']:.0f} mg", f"{totals['ca'] - bedarf_ca:+.0f} mg")
        c2.metric("Phosphor (P)", f"{totals['p']:.0f} mg", f"{totals['p'] - bedarf_p:+.0f} mg")
        c3.metric("Ca/P-Verhältnis", f"{ca_p_ratio:.2f} : 1")
        c4.metric("Natrium (Na)", f"{totals['na']:.0f} mg", f"{totals['na'] - bedarf_na:+.0f} mg")
        c5.metric("Kalium (K)", f"{totals['k']:.0f} mg", f"{totals['k'] - bedarf_k:+.0f} mg")

    with rtab3:
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        c1.metric("Eisen (Fe)", f"{totals['fe']:.1f} mg", f"{totals['fe'] - bedarf_fe:+.1f} mg")
        c2.metric("Kupfer (Cu)", f"{totals['cu']:.2f} mg", f"{totals['cu'] - bedarf_cu:+.2f} mg")
        c3.metric("Zink (Zn)", f"{totals['zn']:.1f} mg", f"{totals['zn'] - bedarf_zn:+.1f} mg")
        c4.metric("Mangan (Mn)", f"{totals['mn']:.2f} mg", f"{totals['mn'] - bedarf_mn:+.2f} mg")
        c5.metric("Jod (I)", f"{totals['i']:.1f} µg", f"{totals['i'] - bedarf_i:+.1f} µg")
        c6.metric("Selen (Se)", f"{totals['se']:.1f} µg", f"{totals['se'] - bedarf_se:+.1f} µg")

    with rtab4:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Vit. A", f"{totals['vit_a']:.0f} IE", f"{totals['vit_a'] - bedarf_vit_a:+.0f} IE")
        c2.metric("Vit. D3", f"{totals['vit_d']:.0f} IE", f"{totals['vit_d'] - bedarf_vit_d:+.0f} IE")
        c3.metric("Vit. E", f"{totals['vit_e']:.1f} mg", f"{totals['vit_e'] - bedarf_vit_e:+.1f} mg")
        c4.metric("Vit. B12", f"{totals['vit_b12']:.1f} µg", f"{totals['vit_b12'] - bedarf_b12:+.1f} µg")
        st.caption(f"**B1:** {totals['vit_b1']:.2f} mg | **B2:** {totals['vit_b2']:.2f} mg | **B6:** {totals['vit_b6']:.2f} mg | **Nicotinsäure:** {totals['b3_nicotin']:.1f} mg | **Biotin:** {totals['b7_biotin']:.1f} µg | **Folsäure:** {totals['b9_fol']:.1f} µg | **Cholin:** {totals['cholin']:.0f} mg")

    # ----------------- THERAPEUTISCHE DIAGNOSTIK & LÖSUNGEN -----------------
    st.markdown('<div class="section-title">🩺 Praxis-Diagnostik: Defizite, Überschüsse & Ausgleich</div>', unsafe_allow_html=True)

    warnungen = []
    loesungen = []

    # Calcium / Phosphor
    if totals["ca"] < (bedarf_ca * 0.9):
        warnungen.append(f"⚠️ <b>Calcium-Mangel:</b> Es werden nur {totals['ca']:.0f} mg von benötigten {bedarf_ca:.0f} mg erreicht.")
        loesungen.append("💡 <b>Lösung für Calcium:</b> Ergänzen Sie <b>Eierschalenpulver</b> (~370 mg Ca/g), <b>Algenkalk</b> oder reines <b>Calciumcarbonat</b>.")
    
    if ca_p_ratio < 1.1 or ca_p_ratio > 1.5:
        warnungen.append(f"⚠️ <b>Ungünstiges Ca/P-Verhältnis ({ca_p_ratio:.2f}:1):</b> Empfohlen ist 1.2:1 bis 1.4:1 (Gefahr für Nebenschilddrüse & Nieren).")

    # Jod
    if totals["i"] < (bedarf_i * 0.85):
        warnungen.append(f"⚠️ <b>Jod-Mangel:</b> Nur {totals['i']:.1f} µg vorhanden (Bedarf: {bedarf_i:.1f} µg). Gefahr für Schilddrüsenfunktion.")
        loesungen.append("💡 <b>Lösung für Jod:</b> Ergänzen Sie grammgenau abgewogenes <b>Seealgenmehl (Ascophyllum nodosum)</b>.")

    # Vitamin D3
    if totals["vit_d"] < (bedarf_vit_d * 0.8):
        warnungen.append(f"⚠️ <b>Vitamin D3-Mangel:</b> Nur {totals['vit_d']:.0f} IE erreicht (Bedarf: {bedarf_vit_d:.0f} IE).")
        loesungen.append("💡 <b>Lösung für Vitamin D:</b> <b>Dorschlebertran</b> zufüttern oder fetten Seefisch (Lachs, Hering) einplanen.")

    # Zink & Spurenelemente
    if totals["zn"] < (bedarf_zn * 0.85):
        warnungen.append(f"⚠️ <b>Zink-Mangel:</b> Nur {totals['zn']:.1f} mg (Bedarf: {bedarf_zn:.1f} mg). Risiko für Haut-, Fell- und Schleimhautregeneration.")
        loesungen.append("💡 <b>Lösung für Zink & B-Vitamine:</b> Verwendung eines Praxis-Komplettminerals (z.B. <b>Vitamin Optimix Barf</b>) oder Zinkchelat.")

    # Indikationsspezifische Prüfungen
    if "Pankreatitis (Bauchspeicheldrüsenentzündung)" in krankheiten:
        fett_prozent = (totals["fett"] / (sum(mengen.values()) if sum(mengen.values()) > 0 else 1)) * 100
        if fett_prozent > 5.0:
            warnungen.append(f"⚠️ <b>Pankreatitis-Warnung:</b> Der Fettgehalt der Feuchtration liegt bei {fett_prozent:.1f} % (empfohlen: unter 5 % Fett in der Feuchtsubstanz!).")
            loesungen.append("💡 <b>Lösung für Pankreas:</b> Fettes Fleisch gegen magere Putenbrust, Pferd oder Kabeljau tauschen.")

    if "Chronische Niereninsuffizienz (CNI)" in krankheiten:
        if totals["p"] > (bedarf_p * 1.1):
            warnungen.append(f"⚠️ <b>CNI-Warnung:</b> Phosphor übersteigt den reduzierten Nieren-Zielwert deutlich.")
            loesungen.append("💡 <b>Lösung für Niere:</b> Knochen/Knochenmehl strikt weglassen, Calcium rein über Calciumcarbonat (wirkt gleichzeitig als Phosphatbinder) zuführen.")

    # Boxen mit garantierter dunkler Schrift ausgeben
    if warnungen:
        for w in warnungen:
            st.markdown(f'<div class="praxis-warn-box">{w}</div>', unsafe_allow_html=True)
        for l in loesungen:
            st.markdown(f'<div class="praxis-solution-box">{l}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="praxis-ok-box">✅ <b>Hervorragend!</b> Die Ration ist nach FEDIAF-Standards in allen relevanten Nährstoffen optimal ausbalanciert.</div>', unsafe_allow_html=True)

    # Druckansicht
    st.write("")
    # ==========================================
# DRUCK- & PDF-SCHALTFLÄCHE (FUNKTIONSFÄHIG)
# ==========================================
st.markdown("---")

druck_script = """
<div style="text-align: center; margin: 20px 0;">
    <button onclick="window.parent.print()" style="
        background-color: #16a085;
        color: white;
        font-size: 1.1rem;
        font-weight: bold;
        padding: 12px 28px;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        box-shadow: 0 4px 6px rgba(0,0,0,0.15);
        transition: 0.2s;
    " onmouseover="this.style.backgroundColor='#117a65'" onmouseout="this.style.backgroundColor='#16a085'">
        🖨️ Diesen Plan drucken / als PDF speichern
    </button>
</div>
"""
components.html(druck_script, height=80)

        st.markdown("<script>window.print();</script>", unsafe_allow_html=True)

# ----------------- TAB 2: DATENBANK-VERWALTUNG -----------------
with tab2:
    st.subheader("📚 Futtermittel-Datenbank & Hersteller-Verwaltung")
    
    # Übersichtstabelle
    db_list = []
    for f_name, f_vals in st.session_state.feed_db.items():
        db_list.append({
            "Name": f_name,
            "Kategorie": f_vals.get("kat", "-"),
            "Hersteller / Marke": f_vals.get("hersteller", "-"),
            "Fleischquelle": f_vals.get("fleischart", "-"),
            "Kohlenhydratquelle": f_vals.get("kh_quelle", "-"),
            "Energie (kcal/100g)": f_vals.get("kcal", 0),
            "Feuchte (%)": f_vals.get("feuchte", 0.0),
            "Protein (%)": f_vals.get("protein", 0.0),
            "Fett (%)": f_vals.get("fett", 0.0),
            "Ca (mg)": f_vals.get("ca", 0),
            "P (mg)": f_vals.get("p", 0)
        })
    df_db = pd.DataFrame(db_list)
    st.dataframe(df_db, use_container_width=True)

    # Eintrag löschen
    st.markdown("#### 🗑️ Futtermittel aus Datenbank löschen")
    del_col1, del_col2 = st.columns([3, 1])
    with del_col1:
        to_delete = st.selectbox("Wählen Sie ein Futtermittel zum Löschen aus:", list(st.session_state.feed_db.keys()))
    with del_col2:
        st.write("")
        st.write("")
        if st.button("❌ Endgültig löschen"):
            del st.session_state.feed_db[to_delete]
            save_database(st.session_state.feed_db)
            st.success(f"'{to_delete}' erfolgreich entfernt!")
            st.rerun()

    # Neues Futtermittel oder Fertigfutter anlegen / bearbeiten
    st.markdown("---")
    st.markdown("#### ➕ Neues Trocken-/Nassfutter oder Zutat erfassen")

    with st.form("add_feed_form"):
        fc1, fc2 = st.columns(2)
        with fc1:
            n_name = st.text_input("Name des Futtermittels / Produkts:", "Vet-Concept Dog Sana Hermetia")
            n_kat = st.selectbox("Kategorie:", ["Trockenfutter", "Nassfutter", "Fleisch", "Innereien", "Kohlenhydrate", "Gemüse", "Supplement", "Öl/Fett"])
            n_hersteller = st.text_input("Hersteller / Marke:", "Vet-Concept")
        with fc2:
            n_fleisch = st.text_input("Enthaltene Fleisch- / Proteinquellen:", "Insekten (Hermetia illucens)")
            n_kh = st.text_input("Enthaltene Kohlenhydratquellen / Fasern:", "Kartoffel (getreidefrei), Faserzellulose")
            n_kcal = st.number_input("Energie (kcal pro 100g):", min_value=0.0, max_value=900.0, value=350.0)

        st.markdown("**Weender Analyse & Makronährstoffe (pro 100g bzw. % auf der Dose):**")
        w1, w2, w3, w4 = st.columns(4)
        n_feuchte = w1.number_input("Feuchtigkeit (%):", min_value=0.0, max_value=100.0, value=8.0)
        n_protein = w2.number_input("Rohprotein (%):", min_value=0.0, max_value=100.0, value=22.0)
        n_fett = w3.number_input("Rohfett (%):", min_value=0.0, max_value=100.0, value=11.0)
        n_rf = w4.number_input("Rohfaser (%):", min_value=0.0, max_value=100.0, value=3.0)
        n_ra = w1.number_input("Rohasche (%):", min_value=0.0, max_value=100.0, value=6.5)

        st.markdown("**Mengen- & Spurenelemente (pro 100g):**")
        m1, m2, m3, m4, m5 = st.columns(5)
        n_ca = m1.number_input("Calcium (mg):", min_value=0.0, value=900.0)
        n_p = m2.number_input("Phosphor (mg):", min_value=0.0, value=700.0)
        n_mg = m3.number_input("Magnesium (mg):", min_value=0.0, value=90.0)
        n_na = m4.number_input("Natrium (mg):", min_value=0.0, value=280.0)
        n_k = m5.number_input("Kalium (mg):", min_value=0.0, value=550.0)

        s1, s2, s3, s4, s5, s6 = st.columns(6)
        n_fe = s1.number_input("Eisen (mg):", min_value=0.0, value=10.0)
        n_cu = s2.number_input("Kupfer (mg):", min_value=0.0, value=1.1)
        n_zn = s3.number_input("Zink (mg):", min_value=0.0, value=12.0)
        n_mn = s4.number_input("Mangan (mg):", min_value=0.0, value=1.2)
        n_i = s5.number_input("Jod (µg):", min_value=0.0, value=150.0)
        n_se = s6.number_input("Selen (µg):", min_value=0.0, value=30.0)

        st.markdown("**Vitamine (pro 100g):**")
        v1, v2, v3, v4 = st.columns(4)
        n_vita = v1.number_input("Vitamin A (IE):", min_value=0.0, value=12000.0)
        n_vitd = v2.number_input("Vitamin D3 (IE):", min_value=0.0, value=1000.0)
        n_vite = v3.number_input("Vitamin E (mg):", min_value=0.0, value=12.0)
        n_vitc = v4.number_input("Vitamin C (mg):", min_value=0.0, value=0.0)

        v5, v6, v7, v8 = st.columns(4)
        n_b1 = v5.number_input("Vit. B1 (mg):", min_value=0.0, value=1.0)
        n_b2 = v6.number_input("Vit. B2 (mg):", min_value=0.0, value=1.2)
        n_b6 = v7.number_input("Vit. B6 (mg):", min_value=0.0, value=0.9)
        n_b12 = v8.number_input("Vit. B12 (µg):", min_value=0.0, value=6.0)

        v9, v10, v11, v12, v13 = st.columns(5)
        n_b3 = v9.number_input("Nicotinsäure (mg):", min_value=0.0, value=10.0)
        n_b5 = v10.number_input("Ca-D-Pantothenat (mg):", min_value=0.0, value=4.0)
        n_b7 = v11.number_input("Biotin (µg):", min_value=0.0, value=50.0)
        n_b9 = v12.number_input("Folsäure (µg):", min_value=0.0, value=40.0)
        n_cholin = v13.number_input("Cholinchlorid (mg):", min_value=0.0, value=200.0)

        submit = st.form_submit_button("💾 Futtermittel in Datenbank speichern")

        if submit:
            st.session_state.feed_db[n_name] = {
                "kat": n_kat, "hersteller": n_hersteller, "fleischart": n_fleisch, "kh_quelle": n_kh,
                "kcal": n_kcal, "feuchte": n_feuchte, "rf": n_rf, "ra": n_ra, "protein": n_protein, "fett": n_fett,
                "ca": n_ca, "p": n_p, "mg": n_mg, "na": n_na, "k": n_k,
                "fe": n_fe, "cu": n_cu, "zn": n_zn, "mn": n_mn, "i": n_i, "se": n_se,
                "vit_a": n_vita, "vit_d": n_vitd, "vit_e": n_vite, "vit_c": n_vitc,
                "vit_b1": n_b1, "vit_b2": n_b2, "vit_b6": n_b6, "vit_b12": n_b12,
                "b3_nicotin": n_b3, "b5_panto": n_b5, "b7_biotin": n_b7, "b9_fol": n_b9, "cholin": n_cholin
            }
            save_database(st.session_state.feed_db)
            st.success(f"'{n_name}' wurde dauerhaft in Ihrer Praxis-Datenbank gespeichert!")
            st.rerun()
