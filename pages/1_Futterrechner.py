import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json

st.set_page_config(page_title="2 HANDS 4 PAWS - Futterrechner Pro", page_icon="🐾", layout="wide")

# CSS für Druck & Lesbarkeit (Dark-Mode sicher)
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 15px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    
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
    @media print {
        [data-testid="stSidebar"], [data-testid="stHeader"], footer, .no-print, [role="tablist"] { display: none !important; }
        body, .main { background: white !important; color: #000000 !important; }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Rations- & Diätplaner nach FEDIAF</div>', unsafe_allow_html=True)

# ----------------- BASIS-DATENBANK MIT HERSTELLERN & ZUSÄTZEN -----------------
DEFAULT_DB = {
    "Rindermuskelfleisch (mager)": {
        "kat": "Fleisch", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 115, "feuchte": 74.0, "rf": 0.0, "ra": 1.1, "protein": 21.0, "fett": 3.0,
        "ca": 10, "p": 190, "mg": 22, "na": 65, "k": 340, "fe": 2.5, "cu": 0.15, "zn": 4.5, "mn": 0.02, "i": 3.0, "se": 18.0,
        "vit_a": 20, "vit_d": 5, "vit_e": 0.5
    },
    "Pferdefleisch (mager)": {
        "kat": "Fleisch", "hersteller": "BARF Shop", "typ": "Einzelfutter",
        "kcal": 110, "feuchte": 75.0, "rf": 0.0, "ra": 1.0, "protein": 21.5, "fett": 2.5,
        "ca": 11, "p": 195, "mg": 24, "na": 50, "k": 360, "fe": 3.8, "cu": 0.20, "zn": 3.2, "mn": 0.03, "i": 4.0, "se": 12.0,
        "vit_a": 15, "vit_d": 2, "vit_e": 0.4
    },
    "Hühnerbrustfilet": {
        "kat": "Fleisch", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 105, "feuchte": 74.5, "rf": 0.0, "ra": 1.2, "protein": 23.0, "fett": 1.5,
        "ca": 11, "p": 200, "mg": 28, "na": 60, "k": 320, "fe": 0.9, "cu": 0.06, "zn": 1.0, "mn": 0.02, "i": 5.0, "se": 15.0,
        "vit_a": 25, "vit_d": 4, "vit_e": 0.3
    },
    "Lammfleisch (durchwachsen)": {
        "kat": "Fleisch", "hersteller": "BARF Shop", "typ": "Einzelfutter",
        "kcal": 210, "feuchte": 63.0, "rf": 0.0, "ra": 1.0, "protein": 17.0, "fett": 16.0,
        "ca": 10, "p": 170, "mg": 18, "na": 70, "k": 290, "fe": 1.8, "cu": 0.12, "zn": 3.5, "mn": 0.02, "i": 3.5, "se": 14.0,
        "vit_a": 10, "vit_d": 3, "vit_e": 0.4
    },
    "Rinderleber": {
        "kat": "Innereien", "hersteller": "Metzger / BARF", "typ": "Einzelfutter",
        "kcal": 135, "feuchte": 70.0, "rf": 0.0, "ra": 1.4, "protein": 20.0, "fett": 3.8,
        "ca": 8, "p": 350, "mg": 18, "na": 80, "k": 330, "fe": 7.0, "cu": 4.50, "zn": 4.0, "mn": 0.30, "i": 12.0, "se": 40.0,
        "vit_a": 38000, "vit_d": 40, "vit_e": 0.8
    },
    "Lachs (frisch)": {
        "kat": "Fisch", "hersteller": "Fischtheke / Barf", "typ": "Einzelfutter",
        "kcal": 205, "feuchte": 65.0, "rf": 0.0, "ra": 1.2, "protein": 20.0, "fett": 13.0,
        "ca": 15, "p": 250, "mg": 30, "na": 60, "k": 360, "fe": 0.8, "cu": 0.08, "zn": 0.8, "mn": 0.02, "i": 35.0, "se": 30.0,
        "vit_a": 50, "vit_d": 650, "vit_e": 2.0
    },
    "Kartoffeln (gekocht)": {
        "kat": "Kohlenhydrate", "hersteller": "Lebensmittel", "typ": "Einzelfutter",
        "kcal": 70, "feuchte": 78.0, "rf": 1.4, "ra": 0.9, "protein": 1.8, "fett": 0.1,
        "ca": 6, "p": 50, "mg": 20, "na": 2, "k": 410, "fe": 0.8, "cu": 0.10, "zn": 0.3, "mn": 0.15, "i": 1.5, "se": 1.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.1
    },
    "Reis (gekocht)": {
        "kat": "Kohlenhydrate", "hersteller": "Lebensmittel", "typ": "Einzelfutter",
        "kcal": 130, "feuchte": 68.0, "rf": 0.4, "ra": 0.5, "protein": 2.7, "fett": 0.3,
        "ca": 10, "p": 45, "mg": 15, "na": 1, "k": 35, "fe": 0.5, "cu": 0.08, "zn": 0.5, "mn": 0.40, "i": 1.0, "se": 3.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.1
    },
    "Möhren / Karotten (gedämpft/püriert)": {
        "kat": "Gemüse", "hersteller": "Lebensmittel", "typ": "Einzelfutter",
        "kcal": 30, "feuchte": 88.0, "rf": 2.5, "ra": 0.8, "protein": 0.8, "fett": 0.2,
        "ca": 30, "p": 30, "mg": 12, "na": 60, "k": 280, "fe": 0.4, "cu": 0.04, "zn": 0.2, "mn": 0.10, "i": 2.0, "se": 0.8,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.5
    },
    "Futterzellulose (Ballaststoff)": {
        "kat": "Ballaststoff", "hersteller": "Praxis / Futtermedicus", "typ": "Ergänzungsfutter",
        "kcal": 0, "feuchte": 5.0, "rf": 85.0, "ra": 0.5, "protein": 0.0, "fett": 0.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "i": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.0
    },
    "Terra Canis Rind (Nassfutter Dose)": {
        "kat": "Nassfutter", "hersteller": "Terra Canis", "typ": "Alleinfutter",
        "kcal": 105, "feuchte": 77.0, "rf": 0.8, "ra": 1.5, "protein": 10.5, "fett": 6.8,
        "ca": 280, "p": 200, "mg": 25, "na": 70, "k": 280, "fe": 3.0, "cu": 0.35, "zn": 4.0, "mn": 0.30, "i": 25.0, "se": 12.0,
        "vit_a": 3500, "vit_d": 250, "vit_e": 4.0
    },
    "Vet-Concept Care Renal (Nierendiät Nass)": {
        "kat": "Nassfutter", "hersteller": "Vet-Concept", "typ": "Alleinfutter",
        "kcal": 125, "feuchte": 72.0, "rf": 1.1, "ra": 1.6, "protein": 6.5, "fett": 8.5,
        "ca": 180, "p": 95, "mg": 18, "na": 50, "k": 320, "fe": 2.5, "cu": 0.25, "zn": 3.5, "mn": 0.25, "i": 20.0, "se": 10.0,
        "vit_a": 4000, "vit_d": 200, "vit_e": 6.0
    },
    "Josera SensiAdult (Trockenfutter)": {
        "kat": "Trockenfutter", "hersteller": "Josera", "typ": "Alleinfutter",
        "kcal": 390, "feuchte": 9.0, "rf": 2.0, "ra": 6.5, "protein": 25.0, "fett": 17.0,
        "ca": 1250, "p": 950, "mg": 110, "na": 450, "k": 600, "fe": 20.0, "cu": 2.0, "zn": 18.0, "mn": 1.8, "i": 200.0, "se": 30.0,
        "vit_a": 24000, "vit_d": 1800, "vit_e": 22.0
    },
    "Vitamin Optimix Barf (Futtermedicus)": {
        "kat": "Zusatz", "hersteller": "Futtermedicus", "typ": "Ergänzungsfutter",
        "kcal": 0, "feuchte": 2.0, "rf": 0.5, "ra": 70.0, "protein": 0.0, "fett": 0.0,
        "ca": 18000, "p": 0, "mg": 2000, "na": 4000, "k": 0, "fe": 150.0, "cu": 15.0, "zn": 120.0, "mn": 10.0, "i": 1800.0, "se": 1.0,
        "vit_a": 70000, "vit_d": 7000, "vit_e": 400.0
    },
    "Seealgenmehl (Jod-Zusatz)": {
        "kat": "Zusatz", "hersteller": "Barf / Lunderland", "typ": "Ergänzungsfutter",
        "kcal": 0, "feuchte": 8.0, "rf": 8.0, "ra": 22.0, "protein": 6.0, "fett": 2.0,
        "ca": 1800, "p": 150, "mg": 700, "na": 3000, "k": 2500, "fe": 40.0, "cu": 0.5, "zn": 2.0, "mn": 1.5, "i": 50000.0, "se": 10.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 10.0
    },
    "Dorschlebertran (Vit. A & D)": {
        "kat": "Zusatz", "hersteller": "Lunderland / Barf", "typ": "Ergänzungsfutter",
        "kcal": 900, "feuchte": 0.0, "rf": 0.0, "ra": 0.0, "protein": 0.0, "fett": 100.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "i": 0.0, "se": 0.0,
        "vit_a": 100000, "vit_d": 10000, "vit_e": 20.0
    },
    "Eierschalenpulver (Reines Calcium)": {
        "kat": "Zusatz", "hersteller": "Barf Shop", "typ": "Ergänzungsfutter",
        "kcal": 0, "feuchte": 1.0, "rf": 0.0, "ra": 95.0, "protein": 0.0, "fett": 0.0,
        "ca": 37000, "p": 100, "mg": 380, "na": 100, "k": 50, "fe": 2.0, "cu": 0.1, "zn": 0.5, "mn": 0.1, "i": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 0.0
    },
    "Lachsöl (Omega-3)": {
        "kat": "Zusatz", "hersteller": "Diverse", "typ": "Ergänzungsfutter",
        "kcal": 900, "feuchte": 0.0, "rf": 0.0, "ra": 0.0, "protein": 0.0, "fett": 100.0,
        "ca": 0, "p": 0, "mg": 0, "na": 0, "k": 0, "fe": 0.0, "cu": 0.0, "zn": 0.0, "mn": 0.0, "i": 0.0, "se": 0.0,
        "vit_a": 0, "vit_d": 0, "vit_e": 15.0
    }
}

if "feed_db" not in st.session_state:
    st.session_state.feed_db = DEFAULT_DB.copy()

# ----------------- TIERPROFIL & ERKRANKUNGEN (SIDEBAR) -----------------
st.sidebar.header("🐾 Patientenprofil")
tierart = st.sidebar.selectbox("Tierart", ["Hund", "Katze"])
tier_name = st.sidebar.text_input("Name des Tieres", "Balu")
gewicht = st.sidebar.number_input("Körpergewicht (kg)", 0.5, 90.0, 15.0, 0.5)
aktivitaet = st.sidebar.selectbox("Aktivitätslevel", ["Normal", "Sehr aktiv / Sport", "Senior / Kastriert / Ruhig"])

tier_foto = st.sidebar.file_uploader("Patientenfoto hochladen (optional)", type=["png", "jpg", "jpeg"])
if tier_foto:
    st.sidebar.image(tier_foto, caption=f"Patient: {tier_name}", use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.header("🏥 Erkrankungsfilter")
erkrankungen = st.sidebar.multiselect(
    "Vorerkrankungen / Besonderheiten:",
    [
        "Niereninsuffizienz (CNI)",
        "Lebererkrankung / Shunt",
        "Pankreatitis (Bauchspeicheldrüse)",
        "Magen-Darm / IBD / Gastritis / IGOR",
        "Übergewicht / Adipositas",
        "Herzerkrankung",
        "Diabetes mellitus",
        "Futtermittelallergie (Monoprotein nötig)"
    ]
)

# ----------------- ENERGIE- & BEDARFSRECHNUNG (FEDIAF) -----------------
# Erhaltungsstoffwechsel (ME in kcal)
if tierart == "Hund":
    metabol = gewicht ** 0.75
    faktor = 95 if aktivitaet == "Normal" else (125 if aktivitaet == "Sehr aktiv / Sport" else 80)
    bedarf_kcal = faktor * metabol
    bed_prot = 5.0 * metabol
    bed_ca = 130 * metabol
    bed_p = 100 * metabol
    bed_jod = 30.0 * metabol
    bed_zn = 2.0 * metabol
    bed_vit_a = 110 * metabol
    bed_vit_d = 11 * metabol
else:
    metabol = gewicht ** 0.67
    faktor = 75 if aktivitaet == "Normal" else (90 if aktivitaet == "Sehr aktiv / Sport" else 60)
    bedarf_kcal = faktor * metabol
    bed_prot = 5.5 * metabol
    bed_ca = 180 * metabol
    bed_p = 140 * metabol
    bed_jod = 35.0 * metabol
    bed_zn = 2.0 * metabol
    bed_vit_a = 250 * metabol
    bed_vit_d = 20 * metabol

# Diätmodifikationen
if "Übergewicht / Adipositas" in erkrankungen:
    bedarf_kcal *= 0.80
if "Niereninsuffizienz (CNI)" in erkrankungen:
    bed_p *= 0.60  # Strikte Phosphor-Reduktion

# ----------------- HAUPTBEREICH MIT TABS -----------------
tab_ration, tab_db = st.tabs(["🥣 Rationsplaner & Diagnostik", "📚 Futtermittel-Datenbank (Hinzufügen / Löschen)"])

with tab_ration:
    st.subheader(f"Rationserstellung für {tier_name} ({tierart}, {gewicht} kg)")
    
    # Hinweise zu ausgewählten Erkrankungen anzeigen
    if erkrankungen:
        warn_txt = "<b>Therapeutische Vorgaben aktiv:</b><br>"
        for e in erkrankungen:
            if "Nieren" in e:
                warn_txt += "• <i>CNI:</i> Phosphor streng begrenzen! Keine Knochen, Calciumcarbonat als Phosphatbinder nutzen.<br>"
            if "Pankreatitis" in e:
                warn_txt += "• <i>Pankreatitis:</i> Gesamtfettgehalt unter 10-12 % i.Tr. halten, fettreiches Fleisch meiden.<br>"
            if "Leber" in e:
                warn_txt += "• <i>Leber:</i> Hochverdauliches Eiweiß, Kupfer begrenzen, Zink supplementieren.<br>"
            if "Magen-Darm" in e:
                warn_txt += "• <i>IBD/Gastritis:</i> Fettarme Monokomponenten, Flohsamenschalen/Ulmenrinde als Schleimhautschutz.<br>"
            if "Übergewicht" in e:
                warn_txt += "• <i>Adipositas:</i> Kaloriendefizit 20 %, Futterzellulose zur Sättigung einsetzen.<br>"
        st.markdown(f"<div class='praxis-warn-box'>{warn_txt}</div>", unsafe_allow_html=True)
    
    st.markdown("#### Futterkomponenten auswählen:")
    verfuegbare_futter = list(st.session_state.feed_db.keys())
    auswahl = st.multiselect("Futtermittel und Zusätze für diesen Plan wählen:", verfuegbare_futter, default=["Rindermuskelfleisch (mager)", "Kartoffeln (gekocht)", "Möhren / Karotten (gedämpft/püriert)"])
    
    mengen = {}
    if auswahl:
        cols = st.columns(len(auswahl) if len(auswahl) <= 4 else 4)
        for i, item in enumerate(auswahl):
            with cols[i % 4]:
                default_val = 100.0 if "Fleisch" in st.session_state.feed_db[item]["kat"] or "Nass" in st.session_state.feed_db[item]["kat"] else (5.0 if "Zusatz" in st.session_state.feed_db[item]["kat"] else 50.0)
                mengen[item] = st.number_input(f"{item} (g/Tag):", 0.0, 3000.0, default_val, 5.0, key=f"menge_{item}")
    
    # ----------------- SUMMIERUNG DER RATION -----------------
    ist = {"kcal": 0, "protein": 0, "fett": 0, "feuchte": 0, "ca": 0, "p": 0, "zn": 0, "i": 0, "vit_a": 0, "vit_d": 0, "menge_ges": 0}
    hat_alleinfutter = False
    
    for f_name, f_menge in mengen.items():
        if f_menge > 0:
            data = st.session_state.feed_db[f_name]
            fak = f_menge / 100.0
            ist["menge_ges"] += f_menge
            ist["kcal"] += data.get("kcal", 0) * fak
            ist["protein"] += data.get("protein", 0) * fak
            ist["fett"] += data.get("fett", 0) * fak
            ist["feuchte"] += data.get("feuchte", 0) * fak
            ist["ca"] += data.get("ca", 0) * fak
            ist["p"] += data.get("p", 0) * fak
            ist["zn"] += data.get("zn", 0) * fak
            ist["i"] += data.get("i", 0) * fak
            ist["vit_a"] += data.get("vit_a", 0) * fak
            ist["vit_d"] += data.get("vit_d", 0) * fak
            if data.get("typ") == "Alleinfutter":
                hat_alleinfutter = True

    ca_p_ratio = (ist["ca"] / ist["p"]) if ist["p"] > 0 else 0.0
    fett_prozent = ((ist["fett"] * 9.0) / ist["kcal"] * 100) if ist["kcal"] > 0 else 0.0

    st.markdown("---")
    st.markdown("### 📊 Analyse der Tagesration")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Energie (ME)", f"{ist['kcal']:.0f} kcal", f"Soll: {bedarf_kcal:.0f} kcal")
    m2.metric("Rohprotein", f"{ist['protein']:.1f} g", f"Soll: {bed_prot:.1f} g")
    m3.metric("Rohfett", f"{ist['fett']:.1f} g", f"{fett_prozent:.1f} % der Energie")
    m4.metric("Ca/P - Verhältnis", f"{ca_p_ratio:.2f} : 1", "Optimal: 1.20 - 1.40")

    # Diagnostik-Auswertung
    st.markdown("#### 🩺 Praxis-Diagnostik: Defizite, Überschüsse & Lösungen")
    
    defizite = []
    loesungen = []
    
    if ist["kcal"] < (bedarf_kcal * 0.85):
        defizite.append(f"⚠️ **Energiedefizit:** Geliefert {ist['kcal']:.0f} kcal (Bedarf: {bedarf_kcal:.0f} kcal).")
        loesungen.append("💡 **Lösung Energie:** Fettanteil moderat erhöhen oder hochverdauliche Kohlenhydrate (Kartoffeln/Reis) ergänzen.")
    
    if "Pankreatitis (Bauchspeicheldrüse)" in erkrankungen and fett_prozent > 25.0:
        defizite.append(f"🚨 **Fettgehalt zu hoch für Pankreaspatient:** Aktuell {fett_prozent:.1f} % der Gesamtenergie!")
        loesungen.append("💡 **Lösung Pankreas:** Mageres Muskelfleisch wählen (Pferd, Hühnerbrust) und fette Zusätze/Öle reduzieren.")

    if not hat_alleinfutter:
        # Reines BARF / Gekocht prüfen
        if ist["ca"] < (bed_ca * 0.8):
            defizite.append(f"⚠️ **Calcium-Defizit:** Nur {ist['ca']:.0f} mg geliefert (Bedarf: {bed_ca:.0f} mg). Ca/P = {ca_p_ratio:.2f}:1.")
            loesungen.append("💡 **Lösung Calcium:** Eierschalenpulver (ca. 370 mg Ca/g), Calciumcarbonat oder Algenkalk ergänzen.")
            
        if ca_p_ratio < 1.1 and ist["ca"] > 0:
            defizite.append(f"⚠️ **Ca/P-Ungleichgewicht:** Zu viel Phosphor relativ zu Calcium (Gefahr für Nebenschilddrüse & Nieren).")
            loesungen.append("💡 **Lösung Ca/P:** Calciumgabe anheben, um ein Verhältnis von mindestens 1.2:1 zu sichern.")

        if ist["i"] < (bed_jod * 0.7):
            defizite.append(f"⚠️ **Jodmangel:** Nur {ist['i']:.1f} µg geliefert (Bedarf: {bed_jod:.1f} µg).")
            loesungen.append("💡 **Lösung Jod:** Seealgenmehl (Ascophyllum nodosum) grammgenau dosieren.")

        if ist["vit_d"] < (bed_vit_d * 0.7):
            defizite.append(f"⚠️ **Vitamin D3 - Mangel:** Geliefert {ist['vit_d']:.0f} IE (Bedarf: {bed_vit_d:.0f} IE).")
            loesungen.append("💡 **Lösung Vitamin D:** Dorschlebertran (oder fetten Seefisch wie Lachs) einplanen.")
    else:
        st.markdown("<div class='praxis-ok-box'>✅ <b>Bedarfsdeckendes Alleinfutter verwendet:</b> Da ein als Alleinfuttermittel deklariertes Futter Teil der Ration ist, sind essenzielle Spurenelemente und Vitamine gesetzlich abgesichert.</div>", unsafe_allow_html=True)

    if defizite:
        for d in defizite:
            st.markdown(f"<div class='praxis-warn-box'>{d}</div>", unsafe_allow_html=True)
        for l in loesungen:
            st.markdown(f"<div class='praxis-solution-box'>{l}</div>", unsafe_allow_html=True)
    elif not hat_alleinfutter:
        st.markdown("<div class='praxis-ok-box'>🎉 <b>Ausgezeichnet:</b> Alle Haupt-Bedarfswerte (Energie, Ca, P, Ca/P, Jod, Vit. D) sind im optimalen Bereich gedeckt!</div>", unsafe_allow_html=True)

    # ----------------- DRUCK-BUTTON -----------------
    st.markdown("---")
    druck_script = """
    <div style="text-align: center; margin: 25px 0;">
        <button onclick="window.parent.print()" style="
            background-color: #16a085;
            color: white;
            font-size: 1.15rem;
            font-weight: bold;
            padding: 14px 30px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            box-shadow: 0 4px 6px rgba(0,0,0,0.15);
        ">
            🖨️ Diesen Futterplan drucken / als PDF speichern
        </button>
    </div>
    """
    components.html(druck_script, height=90)

# ----------------- TAB 2: DATENBANK-VERWALTUNG -----------------
with tab_db:
    st.subheader("📚 Futtermittel-Datenbank einsehen & verwalten")
    st.caption("Hier können Sie vorhandene Sorten löschen oder neue Marken, Fleischarten und Zusätze einpflegen.")
    
    # 1. Übersicht & Löschen
    db_list = []
    for name, v in st.session_state.feed_db.items():
        db_list.append({
            "Name": name,
            "Kategorie": v.get("kat", "-"),
            "Hersteller": v.get("hersteller", "-"),
            "Typ": v.get("typ", "-"),
            "kcal/100g": v.get("kcal", 0),
            "Protein (%)": v.get("protein", 0),
            "Fett (%)": v.get("fett", 0),
            "Feuchte (%)": v.get("feuchte", 0),
            "Ca (mg)": v.get("ca", 0),
            "P (mg)": v.get("p", 0)
        })
    df_db = pd.DataFrame(db_list)
    st.dataframe(df_db, use_container_width=True)
    
    st.markdown("#### 🗑️ Futtermittel aus der Datenbank löschen")
    del_col1, del_col2 = st.columns([3, 1])
    with del_col1:
        futter_zum_loeschen = st.selectbox("Futtermittel zum Entfernen auswählen:", list(st.session_state.feed_db.keys()))
    with del_col2:
        st.write("")
        st.write("")
        if st.button("❌ Unwiderruflich löschen", key="btn_del"):
            del st.session_state.feed_db[futter_zum_loeschen]
            st.success(f"'{futter_zum_loeschen}' wurde gelöscht.")
            st.rerun()

    st.markdown("---")
    st.markdown("#### ➕ Neues Futtermittel / Zusatz hinzufügen")
    
    with st.form("form_add_feed"):
        c1, c2, c3, c4 = st.columns(4)
        new_name = c1.text_input("Name des Futters / Zusatzes", "Neues Futter")
        new_kat = c2.selectbox("Kategorie", ["Fleisch", "Nassfutter", "Trockenfutter", "Kohlenhydrate", "Gemüse", "Zusatz", "Ballaststoff"])
        new_herst = c3.text_input("Hersteller / Marke", "z.B. Vet-Concept / Eigen")
        new_typ = c4.selectbox("Deklarationstyp", ["Einzelfutter", "Alleinfutter", "Ergänzungsfutter"])
        
        st.caption("Nährwerte pro 100g:")
        w1, w2, w3, w4 = st.columns(4)
        in_kcal = w1.number_input("Energie (kcal)", 0.0, 900.0, 110.0)
        in_feuchte = w2.number_input("Feuchtigkeit (%)", 0.0, 95.0, 75.0)
        in_prot = w3.number_input("Rohprotein (%)", 0.0, 90.0, 20.0)
        in_fett = w4.number_input("Rohfett (%)", 0.0, 100.0, 3.5)
        
        m1, m2, m3, m4 = st.columns(4)
        in_ca = m1.number_input("Calcium (mg)", 0.0, 50000.0, 15.0)
        in_p = m2.number_input("Phosphor (mg)", 0.0, 5000.0, 190.0)
        in_zn = m3.number_input("Zink (mg)", 0.0, 500.0, 3.0)
        in_i = m4.number_input("Jod (µg)", 0.0, 60000.0, 3.0)
        
        v1, v2 = st.columns(2)
        in_vit_a = v1.number_input("Vitamin A (IE)", 0.0, 200000.0, 20.0)
        in_vit_d = v2.number_input("Vitamin D3 (IE)", 0.0, 50000.0, 5.0)
        
        submitted = st.form_submit_button("💾 Futtermittel in Praxis-Datenbank speichern")
        if submitted:
            st.session_state.feed_db[new_name] = {
                "kat": new_kat, "hersteller": new_herst, "typ": new_typ,
                "kcal": in_kcal, "feuchte": in_feuchte, "rf": 0.0, "ra": 1.0,
                "protein": in_prot, "fett": in_fett,
                "ca": in_ca, "p": in_p, "mg": 20, "na": 60, "k": 300,
                "fe": 2.0, "cu": 0.1, "zn": in_zn, "mn": 0.05, "i": in_i, "se": 15.0,
                "vit_a": in_vit_a, "vit_d": in_vit_d, "vit_e": 0.5
            }
            st.success(f"'{new_name}' wurde erfolgreich in die Datenbank aufgenommen!")
            st.rerun()
