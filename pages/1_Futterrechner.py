import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Futterrechner Pro",
    page_icon="🐾",
    layout="wide"
)

# Praxis-Design & Optimierte Druckregeln (blendet iFrame, Buttons & Tabs im Druck aus)
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 15px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; font-weight: bold; }
    
    .praxis-warn-box {
        background-color: #fff3cd !important;
        border-left: 6px solid #e67e22 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #1a252f !important;
        font-weight: 500 !important;
    }
    .praxis-solution-box {
        background-color: #fbeee6 !important;
        border-left: 6px solid #d35400 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #1a252f !important;
        font-weight: 500 !important;
    }
    .praxis-ok-box {
        background-color: #d4edda !important;
        border-left: 6px solid #27ae60 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #155724 !important;
        font-weight: 500 !important;
    }

    /* DRUCKANSICHT: Blendet Navigation, Tabs, Sidebar, Textareas, IFrames und Druck-Buttons restlos aus */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .stTabs [role="tablist"], .no-print, button, .stButton, textarea, 
        [data-testid="stTextArea"], iframe, div[data-testid="stCustomComponentV1"],
        div.element-container:has(iframe) {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        body, .main, .block-container {
            background: white !important;
            padding: 0 !important;
            margin: 0 !important;
            color: black !important;
        }
        @page {
            size: A4 portrait;
            margin: 15mm;
        }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo
st.markdown('<div class="no-print">', unsafe_allow_html=True)
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Rations- & Diätkalkulator nach FEDIAF</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# ----------------- FUTTERMITTEL-DATENBANK INITIALISIEREN -----------------
standard_datenbank = {
    "Rindermuskelfleisch (mager)": {
        "kat": "Fleisch", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 115, "feuchte": 74.0, "rf": 0.0, "ra": 1.1, "protein": 21.0, "fett": 3.0,
        "ca": 10, "p": 190, "mg": 22, "na": 65, "k": 340, "fe": 2.5, "cu": 0.1, "zn": 4.5, "mn": 0.03, "j": 0.003, "se": 0.02,
        "vit_a": 20, "vit_d": 5, "vit_e": 0.5, "vit_b1": 0.08, "vit_b12": 3.0
    },
    "Hühnerbrustfilet": {
        "kat": "Fleisch", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 105, "feuchte": 75.0, "rf": 0.0, "ra": 1.2, "protein": 23.0, "fett": 1.5,
        "ca": 12, "p": 210, "mg": 28, "na": 70, "k": 360, "fe": 1.0, "cu": 0.05, "zn": 1.0, "mn": 0.02, "j": 0.004, "se": 0.02,
        "vit_a": 15, "vit_d": 4, "vit_e": 0.4, "vit_b1": 0.09, "vit_b12": 0.6
    },
    "Pferdefleisch (mager)": {
        "kat": "Fleisch", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 110, "feuchte": 75.0, "rf": 0.0, "ra": 1.0, "protein": 21.5, "fett": 2.5,
        "ca": 11, "p": 200, "mg": 24, "na": 50, "k": 360, "fe": 4.5, "cu": 0.15, "zn": 3.5, "mn": 0.03, "j": 0.004, "se": 0.015,
        "vit_a": 10, "vit_d": 3, "vit_e": 0.5, "vit_b1": 0.12, "vit_b12": 4.0
    },
    "Lachs (frisch)": {
        "kat": "Fisch", "hersteller": "Frisch / TK", "typ": "Einzelfutter",
        "kcal": 200, "feuchte": 68.0, "rf": 0.0, "ra": 1.3, "protein": 20.0, "fett": 13.0,
        "ca": 15, "p": 240, "mg": 30, "na": 55, "k": 390, "fe": 1.2, "cu": 0.1, "zn": 1.1, "mn": 0.02, "j": 0.04, "se": 0.03,
        "vit_a": 40, "vit_d": 600, "vit_e": 2.0, "vit_b1": 0.2, "vit_b12": 4.0
    },
    "Rinderleber": {
        "kat": "Innereien", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 135, "feuchte": 70.0, "rf": 0.0, "ra": 1.5, "protein": 20.0, "fett": 3.5,
        "ca": 8, "p": 350, "mg": 20, "na": 90, "k": 330, "fe": 7.0, "cu": 3.2, "zn": 4.8, "mn": 0.3, "j": 0.015, "se": 0.05,
        "vit_a": 38000, "vit_d": 40, "vit_e": 0.8, "vit_b1": 0.3, "vit_b12": 60.0
    },
    "Kartoffeln (gekocht)": {
        "kat": "Kohlenhydrate", "hersteller": "Küche", "typ": "Einzelfutter",
        "kcal": 70, "feuchte": 78.0, "rf": 1.5, "ra": 1.0, "protein": 2.0, "fett": 0.1,
        "ca": 10, "p": 50, "mg": 20, "na": 3, "k": 410, "fe": 0.8, "cu": 0.1, "zn": 0.3, "mn": 0.15, "j": 0.003, "se": 0.001,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.1, "vit_b1": 0.1, "vit_b12": 0.0
    },
    "Reis weiß (gekocht)": {
        "kat": "Kohlenhydrate", "hersteller": "Küche", "typ": "Einzelfutter",
        "kcal": 125, "feuchte": 70.0, "rf": 0.5, "ra": 0.5, "protein": 2.5, "fett": 0.3,
        "ca": 5, "p": 35, "mg": 12, "na": 2, "k": 35, "fe": 0.4, "cu": 0.05, "zn": 0.5, "mn": 0.35, "j": 0.002, "se": 0.008,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.1, "vit_b1": 0.03, "vit_b12": 0.0
    },
    "Karotten (püriert)": {
        "kat": "Gemüse", "hersteller": "Küche", "typ": "Einzelfutter",
        "kcal": 30, "feuchte": 88.0, "rf": 3.0, "ra": 0.9, "protein": 1.0, "fett": 0.2,
        "ca": 35, "p": 30, "mg": 13, "na": 60, "k": 320, "fe": 0.5, "cu": 0.04, "zn": 0.25, "mn": 0.15, "j": 0.005, "se": 0.001,
        "vit_a": 1500, "vit_d": 0, "vit_e": 0.5, "vit_b1": 0.06, "vit_b12": 0.0
    },
    "Eierschalenpulver": {
        "kat": "Zusatz / Mineral", "hersteller": "Lunderland", "typ": "Mineralfutter",
        "kcal": 0, "feuchte": 1.0, "rf": 0.0, "ra": 95.0, "protein": 0.0, "fett": 0.0,
        "ca": 37000, "p": 150, "mg": 380, "na": 150, "k": 50, "fe": 2.0, "cu": 0.1, "zn": 0.5, "mn": 0.1, "j": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.0, "vit_b1": 0.0, "vit_b12": 0.0
    },
    "Seealgenmehl (Ascophyllum)": {
        "kat": "Zusatz / Jod", "hersteller": "Lunderland / DHN", "typ": "Mineralfutter",
        "kcal": 0, "feuchte": 8.0, "rf": 8.0, "ra": 20.0, "protein": 5.0, "fett": 2.0,
        "ca": 1800, "p": 150, "mg": 700, "na": 3000, "k": 2500, "fe": 50.0, "cu": 0.5, "zn": 1.2, "mn": 2.5, "j": 60.0, "se": 0.05,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.0, "vit_b1": 0.0, "vit_b12": 0.0
    },
    "Dorschlebertran": {
        "kat": "Öl / Vitamin A+D", "hersteller": "Lunderland", "typ": "Einzelfutter",
        "kcal": 900, "feuchte": 0.0, "rf": 0.0, "ra": 0.0, "protein": 0.0, "fett": 100.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "j": 0.5, "se": 0.0,
        "vit_a": 100000, "vit_d": 10000, "vit_e": 20.0, "vit_b1": 0.0, "vit_b12": 0.0
    },
    "Lachsöl": {
        "kat": "Öl / Omega-3", "hersteller": "Diverse", "typ": "Einzelfutter",
        "kcal": 900, "feuchte": 0.0, "rf": 0.0, "ra": 0.0, "protein": 0.0, "fett": 100.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "j": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 10.0, "vit_b1": 0.0, "vit_b12": 0.0
    },
    "Vitamin Optimix Barf": {
        "kat": "Komplettzusatz", "hersteller": "Futtermedicus", "typ": "Mineralfutter",
        "kcal": 0, "feuchte": 3.0, "rf": 0.0, "ra": 85.0, "protein": 0.0, "fett": 0.0,
        "ca": 20000, "p": 0, "mg": 1000, "na": 2500, "k": 0, "fe": 150.0, "cu": 25.0, "zn": 200.0, "mn": 15.0, "j": 3.5, "se": 0.8,
        "vit_a": 250000, "vit_d": 25000, "vit_e": 1500.0, "vit_b1": 150.0, "vit_b12": 1500.0
    },
    "Royal Canin Gastrointestinal (Dose)": {
        "kat": "Nassfutter", "hersteller": "Royal Canin", "typ": "Alleinfutter",
        "kcal": 108, "feuchte": 74.0, "rf": 1.9, "ra": 2.0, "protein": 8.5, "fett": 6.0,
        "ca": 300, "p": 250, "mg": 20, "na": 190, "k": 220, "fe": 4.5, "cu": 0.4, "zn": 4.0, "mn": 0.4, "j": 0.035, "se": 0.04,
        "vit_a": 4000, "vit_d": 250, "vit_e": 15.0, "vit_b1": 1.0, "vit_b12": 5.0
    },
    "Vet-Concept Care Renal (Dose)": {
        "kat": "Nassfutter", "hersteller": "Vet-Concept", "typ": "Alleinfutter",
        "kcal": 115, "feuchte": 72.0, "rf": 1.2, "ra": 1.6, "protein": 6.2, "fett": 8.5,
        "ca": 210, "p": 120, "mg": 18, "na": 110, "k": 240, "fe": 3.5, "cu": 0.25, "zn": 3.5, "mn": 0.3, "j": 0.03, "se": 0.035,
        "vit_a": 4000, "vit_d": 200, "vit_e": 20.0, "vit_b1": 0.8, "vit_b12": 4.0
    },
    "Terra Canis Rind mit Zucchini (Dose)": {
        "kat": "Nassfutter", "hersteller": "Terra Canis", "typ": "Alleinfutter",
        "kcal": 100, "feuchte": 77.0, "rf": 1.0, "ra": 1.4, "protein": 10.5, "fett": 6.5,
        "ca": 280, "p": 210, "mg": 22, "na": 130, "k": 250, "fe": 3.8, "cu": 0.3, "zn": 3.5, "mn": 0.35, "j": 0.03, "se": 0.035,
        "vit_a": 3500, "vit_d": 200, "vit_e": 7.5, "vit_b1": 0.6, "vit_b12": 4.0
    },
    "Josera Adult Geflügel (Trocken)": {
        "kat": "Trockenfutter", "hersteller": "Josera", "typ": "Alleinfutter",
        "kcal": 365, "feuchte": 9.0, "rf": 2.5, "ra": 6.5, "protein": 25.0, "fett": 12.0,
        "ca": 1200, "p": 900, "mg": 100, "na": 400, "k": 600, "fe": 18.0, "cu": 1.8, "zn": 16.0, "mn": 1.6, "j": 0.18, "se": 0.25,
        "vit_a": 16000, "vit_d": 1200, "vit_e": 130.0, "vit_b1": 10.0, "vit_b12": 70.0
    }
}

if "feed_db" not in st.session_state:
    st.session_state.feed_db = standard_datenbank

# ----------------- SIDEBAR: PATIENTENDATEN & ERKRANKUNGEN -----------------
with st.sidebar:
    st.markdown("### 🐾 Patientendaten")
    p_name = st.text_input("Name des Patienten", value="Balu")
    p_tierart = st.selectbox("Tierart", ["Hund", "Katze"])
    p_halter = st.text_input("Halter / Familie", value="Familie Schmidt")
    p_gewicht = st.number_input("Körpergewicht (kg)", min_value=0.5, max_value=120.0, value=25.0, step=0.5)
    
    st.markdown("### ⚡ Aktivität & Lebensphase")
    p_aktivitaet = st.select_slider(
        "Aktivitätsgrad",
        options=["Sehr gering / Senior", "Normal / Kastriert", "Aktiv / Intakt", "Sehr aktiv / Sportler"],
        value="Normal / Kastriert"
    )

    st.markdown("### 🏥 Klinische Befunde & Diätetik")
    erkrankung = st.multiselect(
        "Vorerkrankungen / Spezielle Ernährungsbedürfnisse:",
        [
            "Gesunder Erhaltungsbedarf",
            "Chronische Niereninsuffizienz (CNI)",
            "Lebererkrankung / Hepatitis",
            "Pankreatitis / EPI (Fettreduktion)",
            "Magen-Darm / Gastritis / IBD / IGOR",
            "Adipositas / Gewichtsreduktion",
            "Herzerkrankung (Natriumrestriktion)",
            "Allergie / Ausschlussdiät (Monoprotein)"
        ],
        default=["Gesunder Erhaltungsbedarf"]
    )

# ----------------- HAUPTBEREICH: TABS -----------------
tab_rechner, tab_datenbank = st.tabs([
    "🧮 Rationskalkulator & Plan",
    "📚 Futtermittel-Datenbank (Verwalten & Ergänzen)"
])

# ==========================================
# TAB 1: RATIONSKALKULATOR
# ==========================================
with tab_rechner:
    # 1. Energie- und Nährstoffbedarfsberechnung nach FEDIAF
    if p_tierart == "Hund":
        km = p_gewicht ** 0.75
        if p_aktivitaet == "Sehr gering / Senior":
            energie_kcal = 85 * km
        elif p_aktivitaet == "Normal / Kastriert":
            energie_kcal = 95 * km
        elif p_aktivitaet == "Aktiv / Intakt":
            energie_kcal = 110 * km
        else:
            energie_kcal = 135 * km
            
        bedarf_protein = round(2.5 * km, 1)  # g
        bedarf_ca = round(65 * km, 1)        # mg
        bedarf_p = round(50 * km, 1)         # mg
        bedarf_fe = round(0.7 * km, 2)       # mg
        bedarf_cu = round(0.08 * km, 2)      # mg
        bedarf_zn = round(0.9 * km, 2)       # mg
        bedarf_mn = round(0.06 * km, 2)      # mg
        bedarf_j = round(0.015 * km, 3)      # mg
        bedarf_se = round(0.0035 * km, 4)    # mg
        bedarf_vita = round(70 * km, 0)      # IE
        bedarf_vitd = round(7.0 * km, 1)     # IE
        bedarf_vite = round(1.2 * km, 1)     # mg
        bedarf_vitb1 = round(0.025 * km, 3)  # mg
        bedarf_vitb12 = round(0.4 * km, 2)   # µg
    else:
        km = p_gewicht ** 0.67
        energie_kcal = 75 * km
        bedarf_protein = round(4.5 * km, 1)
        bedarf_ca = round(50 * km, 1)
        bedarf_p = round(40 * km, 1)
        bedarf_fe = round(1.0 * km, 2)
        bedarf_cu = round(0.07 * km, 2)
        bedarf_zn = round(1.0 * km, 2)
        bedarf_mn = round(0.06 * km, 2)
        bedarf_j = round(0.02 * km, 3)
        bedarf_se = round(0.004 * km, 4)
        bedarf_vita = round(110 * km, 0)
        bedarf_vitd = round(6.0 * km, 1)
        bedarf_vite = round(1.5 * km, 1)
        bedarf_vitb1 = round(0.06 * km, 3)
        bedarf_vitb12 = round(0.3 * km, 2)

    # Erkrankungs-Spezifische Modifikationen
    therapie_hinweise = []
    if "Chronische Niereninsuffizienz (CNI)" in erkrankung:
        bedarf_p = round(bedarf_p * 0.55, 1)  # Strenge Phosphorrestriktion
        bedarf_protein = round(bedarf_protein * 0.85, 1)
        therapie_hinweise.append("⚠️ **CNI-Diät:** Phosphatgehalt strikt minimieren (< 0.25% i.Tr.). Knochen, Pansen und phosphorreiche Innereien meiden. Hochwertiges, hochverdauliches Muskelfleisch oder Diät-Alleinfutter verwenden.")
    if "Pankreatitis / EPI (Fettreduktion)" in erkrankung:
        therapie_hinweise.append("⚠️ **Pankreatitis:** Fettgehalt in der Trockensubstanz strikt unter 10–12 % halten! Fette Fleischsorten (Lamm, Ente, fettes Rind), Ölzusätze und Eigelb drastisch reduzieren.")
    if "Lebererkrankung / Hepatitis" in erkrankung:
        therapie_hinweise.append("⚠️ **Leber-Diät:** Moderater Kupfergehalt, Zink optimieren, hochverdauliche Proteinquellen (Geflügel, Quark/Hüttenkäse, Eiweiß) wählen. Rinderleber vermeiden.")
    if "Adipositas / Gewichtsreduktion" in erkrankung:
        energie_kcal = energie_kcal * 0.75
        therapie_hinweise.append("⚠️ **Reduktionsdiät:** Kalorienzufuhr um 25 % gedrosselt. Sättigung durch Aufwertung mit Zellulose oder kalorienarmem Gemüse (Zucchini/Kürbis) unterstützen.")
    if "Magen-Darm / Gastritis / IBD / IGOR" in erkrankung:
        therapie_hinweise.append("⚠️ **Gastro-Schonkost:** Hochverdauliche Komponenten (Huhn/Pute mit gekochtem Reis/Kartoffel), Fettgehalt moderat halten, Schleimhautschutz (Ulmenrinde, Flohsamenschalen) einsetzen.")

    # 2. Rationszusammenstellung
    st.markdown('<div class="section-title">🥣 Rationskomponenten zusammenstellen</div>', unsafe_allow_html=True)
    
    col_sel, col_val = st.columns([3, 1])
    with col_sel:
        verfuegbare_futter = list(st.session_state.feed_db.keys())
        gewaehlte_zutaten = st.multiselect(
            "Wählen Sie die Futterkomponenten & Zusätze für die Tagesration:",
            verfuegbare_futter,
            default=["Rindermuskelfleisch (mager)", "Kartoffeln (gekocht)", "Karotten (püriert)", "Vitamin Optimix Barf", "Lachsöl"]
        )

    st.markdown("#### Grammatur der einzelnen Zutaten (pro Tag):")
    mengen = {}
    cols = st.columns(4)
    for idx, zutat in enumerate(gewaehlte_zutaten):
        with cols[idx % 4]:
            default_g = 250 if "fleisch" in zutat.lower() or "dose" in zutat.lower() else (100 if "kartoffel" in zutat.lower() or "reis" in zutat.lower() else (50 if "karotte" in zutat.lower() else 5))
            mengen[zutat] = st.number_input(f"{zutat} (g)", min_value=0.0, max_value=2500.0, value=float(default_g), step=5.0)

    # 3. Summenberechnung
    sum_kcal = 0; sum_feuchte = 0; sum_prot = 0; sum_fett = 0
    sum_ca = 0; sum_p = 0; sum_mg = 0; sum_na = 0; sum_k = 0
    sum_fe = 0; sum_cu = 0; sum_zn = 0; sum_mn = 0; sum_j = 0; sum_se = 0
    sum_vita = 0; sum_vitd = 0; sum_vite = 0; sum_vitb1 = 0; sum_vitb12 = 0
    gesamt_gewicht_g = sum(mengen.values())

    ist_reines_alleinfutter = False
    if len(gewaehlte_zutaten) == 1 and st.session_state.feed_db[gewaehlte_zutaten[0]]["typ"] == "Alleinfutter":
        ist_reines_alleinfutter = True

    for zutat, gramm in mengen.items():
        if gramm > 0:
            faktor = gramm / 100.0
            z = st.session_state.feed_db[zutat]
            sum_kcal += z["kcal"] * faktor
            sum_feuchte += z.get("feuchte", 70.0) * faktor
            sum_prot += z["protein"] * faktor
            sum_fett += z["fett"] * faktor
            sum_ca += z["ca"] * faktor
            sum_p += z["p"] * faktor
            sum_mg += z.get("mg", 0) * faktor
            sum_na += z.get("na", 0) * faktor
            sum_k += z.get("k", 0) * faktor
            sum_fe += z["fe"] * faktor
            sum_cu += z["cu"] * faktor
            sum_zn += z["zn"] * faktor
            sum_mn += z["mn"] * faktor
            sum_j += z["j"] * faktor
            sum_se += z["se"] * faktor
            sum_vita += z["vit_a"] * faktor
            sum_vitd += z["vit_d"] * faktor
            sum_vite += z["vit_e"] * faktor
            sum_vitb1 += z["vit_b1"] * faktor
            sum_vitb12 += z["vit_b12"] * faktor

    # Trockensubstanz berechnen
    ts_g = gesamt_gewicht_g - sum_feuchte
    if ts_g <= 0: ts_g = 1.0
    fett_prozent_ts = round((sum_fett / ts_g) * 100, 1)

    # 4. Befund- & Rations-Auswertung
    st.markdown("---")
    st.markdown('<div class="section-title">📊 Rationsanalyse & FEDIAF-Vergleich</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Energie (Kcal)", f"{int(sum_kcal)} kcal", f"Soll: {int(energie_kcal)} kcal")
    c2.metric("Rohprotein", f"{round(sum_prot, 1)} g", f"Soll: {bedarf_protein} g")
    c3.metric("Rohfett", f"{round(sum_fett, 1)} g", f"{fett_prozent_ts}% i.Tr.")
    c4.metric("Ca/P-Verhältnis", f"{round(sum_ca / max(sum_p, 1), 2)} : 1", "Ideal: 1.2 - 1.4 : 1")

    # Nährstofftabelle
    naehrstoff_daten = [
        {"Parameter": "Calcium", "Einheit": "mg", "Ist": round(sum_ca, 1), "Bedarf": bedarf_ca, "Status": "Bedarfsdeckend" if sum_ca >= bedarf_ca * 0.95 else "Defizit"},
        {"Parameter": "Phosphor", "Einheit": "mg", "Ist": round(sum_p, 1), "Bedarf": bedarf_p, "Status": "Bedarfsdeckend" if sum_p >= bedarf_p * 0.95 else "Defizit"},
        {"Parameter": "Kupfer", "Einheit": "mg", "Ist": round(sum_cu, 2), "Bedarf": bedarf_cu, "Status": "Bedarfsdeckend" if sum_cu >= bedarf_cu * 0.95 else "Defizit"},
        {"Parameter": "Zink", "Einheit": "mg", "Ist": round(sum_zn, 2), "Bedarf": bedarf_zn, "Status": "Bedarfsdeckend" if sum_zn >= bedarf_zn * 0.95 else "Defizit"},
        {"Parameter": "Mangan", "Einheit": "mg", "Ist": round(sum_mn, 2), "Bedarf": bedarf_mn, "Status": "Bedarfsdeckend" if sum_mn >= bedarf_mn * 0.95 else "Defizit"},
        {"Parameter": "Jod", "Einheit": "mg", "Ist": round(sum_j, 3), "Bedarf": bedarf_j, "Status": "Bedarfsdeckend" if sum_j >= bedarf_j * 0.95 else "Defizit"},
        {"Parameter": "Vitamin A", "Einheit": "IE", "Ist": int(sum_vita), "Bedarf": int(bedarf_vita), "Status": "Bedarfsdeckend" if sum_vita >= bedarf_vita * 0.95 else "Defizit"},
        {"Parameter": "Vitamin D", "Einheit": "IE", "Ist": round(sum_vitd, 1), "Bedarf": bedarf_vitd, "Status": "Bedarfsdeckend" if sum_vitd >= bedarf_vitd * 0.95 else "Defizit"},
        {"Parameter": "Vitamin E", "Einheit": "mg", "Ist": round(sum_vite, 1), "Bedarf": bedarf_vite, "Status": "Bedarfsdeckend" if sum_vite >= bedarf_vite * 0.95 else "Defizit"},
        {"Parameter": "Vitamin B1", "Einheit": "mg", "Ist": round(sum_vitb1, 2), "Bedarf": bedarf_vitb1, "Status": "Bedarfsdeckend" if sum_vitb1 >= bedarf_vitb1 * 0.95 else "Defizit"},
        {"Parameter": "Vitamin B12", "Einheit": "µg", "Ist": round(sum_vitb12, 1), "Bedarf": bedarf_vitb12, "Status": "Bedarfsdeckend" if sum_vitb12 >= bedarf_vitb12 * 0.95 else "Defizit"}
    ]
    df_naehr = pd.DataFrame(naehrstoff_daten)
    
    col_t1, col_t2 = st.columns([3, 2])
    with col_t1:
        st.dataframe(df_naehr, use_container_width=True, hide_index=True)

    with col_t2:
        st.markdown("#### 🩺 Ganzheitliche Praxisbeurteilung:")
        if ist_reines_alleinfutter:
            st.markdown("""
            <div class="praxis-ok-box">
                ✅ <b>Geprüftes Alleinfuttermittel:</b><br>
                Bei ordnungsgemäß deklarierten Alleinfuttermitteln nach FEDIAF sind alle essenziellen Spurenelemente und Vitamine ab Werk vollumfänglich bedarfsdeckend zugesetzt.
            </div>
            """, unsafe_allow_html=True)
        else:
            defizite = [n["Parameter"] for n in naehrstoff_daten if n["Status"] == "Defizit"]
            if not defizite:
                st.markdown("""
                <div class="praxis-ok-box">
                    ✅ <b>Optimale Rationsbilanzierung:</b><br>
                    Alle essenziellen Mengenelemente, Spurenelemente und Vitamine decken den FEDIAF-Tagesbedarf vollumfänglich ab.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="praxis-warn-box">
                    ⚠️ <b>Ernährungsphysiologische Defizite festgestellt:</b><br>
                    Folgende Parameter erreichen nicht den Mindestbedarf: <b>{', '.join(defizite)}</b>.
                </div>
                """, unsafe_allow_html=True)
                
                # Lösungsvorschläge
                vorschlaege = []
                if "Calcium" in defizite: vorschlaege.append("Eierschalenpulver oder Algenkalk zur Calciumabsicherung ergänzen.")
                if "Jod" in defizite: vorschlaege.append("Seealgenmehl (exakt abgewogen) zur Jodversorgung ergänzen.")
                if "Vitamin D" in defizite: vorschlaege.append("Dorschlebertran oder Lachs zur Vitamin-D-Versorgung ergänzen.")
                if "Zink" in defizite or "Kupfer" in defizite: vorschlaege.append("Ein ausgleichendes Mineralfutter (z.B. Vitamin Optimix Barf) einsetzen.")
                
                if vorschlaege:
                    st.markdown(f"""
                    <div class="praxis-solution-box">
                        💡 <b>Praxisempfehlung zum Nährstoffausgleich:</b><br>
                        • {'<br>• '.join(vorschlaege)}
                    </div>
                    """, unsafe_allow_html=True)

        if therapie_hinweise:
            st.markdown("---")
            for hinweis in therapie_hinweise:
                st.markdown(hinweis)

    # 5. Druckbereich / PDF-Ausgabe
    st.markdown("---")
    
    # HTML & JavaScript für Druckdialog (im @media print vollkommen unsichtbar)
    druck_script = """
    <style>
        @media print {
            .druck-button-container { display: none !important; }
        }
    </style>
    <div class="druck-button-container" style="text-align: center; margin: 20px 0;">
        <button onclick="window.parent.print()" style="
            background-color: #16a085;
            color: white;
            font-size: 1.05rem;
            font-weight: bold;
            padding: 12px 28px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        ">
            🖨️ Diesen Plan drucken / als PDF speichern
        </button>
        <div style="color: #7f8c8d; font-size: 0.85rem; margin-top: 6px;">
            (Tipp: Im Druckfenster unter Drucker einfach <b>„Als PDF speichern“</b> wählen)
        </div>
    </div>
    """
    components.html(druck_script, height=75)


# ==========================================
# TAB 2: FUTTERMITTEL-DATENBANK VERWALTUNG
# ==========================================
with tab_datenbank:
    st.markdown('<div class="section-title">📚 Praxis-Futtermittel & Zusätze verwalten</div>', unsafe_allow_html=True)
    
    col_tab_view, col_tab_add = st.columns([3, 2])
    
    with col_tab_view:
        st.markdown("#### Aktuell gelistete Futtermittel:")
        db_liste = []
        for name, data in st.session_state.feed_db.items():
            db_liste.append({
                "Futtermittel": name,
                "Kategorie": data.get("kat", "-"),
                "Hersteller": data.get("hersteller", "-"),
                "Typ": data.get("typ", "-"),
                "Kcal/100g": data.get("kcal", 0),
                "Protein %": data.get("protein", 0),
                "Fett %": data.get("fett", 0),
                "Ca mg": data.get("ca", 0),
                "P mg": data.get("p", 0)
            })
        st.dataframe(pd.DataFrame(db_liste), use_container_width=True, hide_index=True)
        
        # Löschen von Futtermitteln
        st.markdown("#### Futtermittel aus Datenbank entfernen:")
        del_item = st.selectbox("Zu löschendes Futtermittel auswählen:", list(st.session_state.feed_db.keys()))
        if st.button("🗑️ Ausgewähltes Futtermittel löschen"):
            if len(st.session_state.feed_db) > 1:
                del st.session_state.feed_db[del_item]
                st.success(f"'{del_item}' wurde erfolgreich gelöscht.")
                st.rerun()
            else:
                st.warning("Die Datenbank kann nicht vollständig geleert werden.")

    with col_tab_add:
        st.markdown("#### ➕ Neues Futtermittel / Zusatz einspeisen:")
        with st.form("neu_futter_form"):
            neu_name = st.text_input("Bezeichnung des Futtermittels / Produkts *")
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                neu_kat = st.selectbox("Kategorie", ["Fleisch", "Innereien", "Fisch", "Nassfutter", "Trockenfutter", "Kohlenhydrate", "Gemüse", "Öl / Fett", "Zusatz / Mineral", "Komplettzusatz"])
                neu_typ = st.selectbox("Futtermittel-Typ", ["Einzelfutter", "Alleinfutter", "Ergänzungsfutter", "Mineralfutter"])
                neu_kcal = st.number_input("Energie (kcal/100g)", value=120.0, step=5.0)
                neu_feuchte = st.number_input("Feuchte (%)", value=75.0, step=1.0)
                neu_prot = st.number_input("Rohprotein (%)", value=18.0, step=0.5)
                neu_fett = st.number_input("Rohfett (%)", value=4.0, step=0.5)
            with col_f2:
                neu_herst = st.text_input("Hersteller / Marke", value="Eigenmischung / BARF")
                neu_ca = st.number_input("Calcium (mg/100g)", value=15.0, step=5.0)
                neu_p = st.number_input("Phosphor (mg/100g)", value=180.0, step=5.0)
                neu_zn = st.number_input("Zink (mg/100g)", value=3.0, step=0.5)
                neu_j = st.number_input("Jod (mg/100g)", value=0.005, step=0.001, format="%.4f")
                neu_vitd = st.number_input("Vitamin D (IE/100g)", value=5.0, step=1.0)
                neu_vita = st.number_input("Vitamin A (IE/100g)", value=30.0, step=10.0)

            submitted = st.form_submit_button("💾 Futtermittel in Praxis-Datenbank speichern")
            if submitted:
                if neu_name.strip() != "":
                    st.session_state.feed_db[neu_name.strip()] = {
                        "kat": neu_kat, "hersteller": neu_herst, "typ": neu_typ,
                        "kcal": neu_kcal, "feuchte": neu_feuchte, "rf": 0.0, "ra": 1.0,
                        "protein": neu_prot, "fett": neu_fett,
                        "ca": neu_ca, "p": neu_p, "mg": 20.0, "na": 50.0, "k": 300.0,
                        "fe": 2.0, "cu": 0.1, "zn": neu_zn, "mn": 0.05, "j": neu_j, "se": 0.02,
                        "vit_a": neu_vita, "vit_d": neu_vitd, "vit_e": 0.5, "vit_b1": 0.1, "vit_b12": 2.0
                    }
                    st.success(f"Futtermittel '{neu_name}' erfolgreich hinzugefügt!")
                    st.rerun()
                else:
                    st.error("Bitte geben Sie einen Namen für das Futtermittel ein.")
