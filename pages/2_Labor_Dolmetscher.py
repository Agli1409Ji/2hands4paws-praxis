import streamlit as st
import streamlit.components.v1 as components
from datetime import date

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Labor & Allergie-Dolmetscher Pro",
    page_icon="🩸",
    layout="wide"
)

# Styling: Praxis-Design und CSS für sauberen Ausdruck
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; font-weight: bold; font-size: 1.2rem; }
    
    .praxis-card {
        background-color: #ffffff;
        border: 2px solid #16a085;
        border-radius: 8px;
        padding: 30px;
        margin-top: 15px;
        color: #2c3e50;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }

    /* DRUCKANSICHT: Blendet Navigation, Tabs, Sidebar und Knöpfe aus */
    css
    /* DRUCKANSICHT: Blendet Navigation, Menüs, iFrames und Buttons komplett aus */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .stTabs [role="tablist"], .no-print, button, .stButton, textarea, 
        [data-testid="stTextArea"], iframe, div[data-testid="stCustomComponentV1"] {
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
        .halter-brief, .praxis-card {
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        @page {
            size: A4 portrait;
            margin: 15mm 15mm 15mm 15mm;
        }
    }

        }
        body, .main, .block-container {
            background: white !important;
            padding: 0 !important;
            margin: 0 !important;
            color: black !important;
        }
        .praxis-card {
            border: none !important;
            padding: 0 !important;
            box-shadow: none !important;
        }
        @page {
            size: A4 portrait;
            margin: 15mm;
        }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo (nur am Bildschirm)
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Labor- & Allergie-Dolmetscher Pro</div>', unsafe_allow_html=True)

# ----------------- SIDEBAR: PATIENTENDATEN -----------------
with st.sidebar:
    st.markdown("### 🐾 Patientendaten")
    p_name = st.text_input("Name des Tieres", value="Balu")
    p_art = st.selectbox("Tierart", ["Hund", "Katze"])
    p_rasse = st.text_input("Rasse", value="Golden Retriever")
    p_alter = st.number_input("Alter (Jahre)", min_value=0.1, max_value=30.0, value=9.0, step=0.5)
    p_gewicht = st.number_input("Gewicht (kg)", min_value=0.5, max_value=120.0, value=28.5, step=0.5)
    p_halter = st.text_input("Halter-Name", value="Familie Schmidt")
    labor_name = st.selectbox("Befundendes Labor", ["Idexx Laboratories", "Laboklin", "Synlab / Vetscreen", "Sonstiges"])
    befund_datum = st.date_input("Befunddatum", value=date.today())

tab_labor, tab_allergie, tab_bericht = st.tabs([
    "🩸 Geriatrisches Profil & Hormone", 
    "🌾 Allergiescan (Umwelt & Futter)", 
    "📑 Personalisierter Halter-Bericht"
])

# ----------------- TAB 1: GERIATRISCHES PROFIL & HORMONE -----------------
with tab_labor:
    st.markdown('<div class="section-title">1. Nierenprofil & Entzündungsmarker</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        c_krea = st.selectbox("Kreatinin", ["Normbereich", "Leicht erhöht", "Stark erhöht", "Erniedrigt"])
    with col2:
        c_sdma = st.selectbox("SDMA (Frühmarker)", ["Normbereich", "Erhöht (>14 µg/dl)", "Stark erhöht (>20 µg/dl)"])
    with col3:
        c_harn = st.selectbox("Harnstoff (BUN)", ["Normbereich", "Erhöht", "Stark erhöht", "Erniedrigt"])
    with col4:
        c_phos = st.selectbox("Phosphat", ["Normbereich", "Erhöht", "Erniedrigt"])

    col_e1, col_e2, col_e3, col_e4 = st.columns(4)
    with col_e1:
        c_crp = st.selectbox("CRP (Hund, Akute Phase)", ["Normbereich", "Leicht erhöht", "Stark erhöht (>50 mg/l)", "Nicht bestimmt"])
    with col_e2:
        c_saa = st.selectbox("SAA (Katze, Akute Phase)", ["Normbereich", "Leicht erhöht", "Stark erhöht", "Nicht bestimmt"])

    st.markdown('<div class="section-title">2. Leber, Galle & Fettstoffwechsel</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        c_alt = st.selectbox("ALT / GPT (Leber)", ["Normbereich", "Leicht erhöht", "Stark erhöht"])
    with col2:
        c_gldh = st.selectbox("GLDH (Gallengänge)", ["Normbereich", "Leicht erhöht", "Stark erhöht"])
    with col3:
        c_ap = st.selectbox("Alkalische Phosphatase (AP)", ["Normbereich", "Erhöht", "Stark erhöht"])
    with col4:
        c_bili = st.selectbox("Bilirubin", ["Normbereich", "Erhöht"])

    st.markdown('<div class="section-title">3. Pankreas, Magen-Darm & Resorption</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        c_pli = st.selectbox("spec cPL / fPL (Pankreas)", ["Normbereich", "Grenzwertig / Verdacht", "Erhöht (Pankreatitis)", "Nicht bestimmt"])
    with col2:
        c_tli = st.selectbox("TLI (Exokrine Pankreasinsuffizienz)", ["Normbereich", "Erniedrigt (< 5.0 µg/l)", "Erhöht", "Nicht bestimmt"])
    with col3:
        c_b12 = st.selectbox("Vitamin B12 (Cobalamin)", ["Normbereich", "Erniedrigt (Resorptionsstörung)", "Erhöht", "Nicht bestimmt"])
    with col4:
        c_fol = st.selectbox("Folsäure", ["Normbereich", "Erniedrigt", "Erhöht (Dysbiose / SIBO)", "Nicht bestimmt"])

    st.markdown('<div class="section-title">4. Hormonstatus & Schilddrüsenachse</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        c_t4 = st.selectbox("T4 (Gesamt-Thyroxin)", ["Normbereich", "Erniedrigt (Hypothyreose)", "Erhöht (Hyperthyreose)", "Graubereich"])
    with col2:
        c_ft4 = st.selectbox("Freies T4 (fT4)", ["Normbereich", "Erniedrigt", "Erhöht", "Nicht bestimmt"])
    with col3:
        c_tsh = st.selectbox("TSH (Thyreotropin)", ["Normbereich", "Erhöht (Unterfunktion)", "Erniedrigt", "Nicht bestimmt"])
    with col4:
        c_cort = st.selectbox("Basal-Cortisol", ["Normbereich", "Erniedrigt (Addison)", "Erhöht (Cushing-Verdacht)", "Nicht bestimmt"])

    st.markdown('<div class="section-title">5. Großes Blutbild / Hämatologie</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        c_ery = st.selectbox("Erythrozyten / Hämatokrit", ["Normbereich", "Erniedrigt (Anämie)", "Erhöht (Polyglobulie/Dehydratation)"])
    with col2:
        c_leuko = st.selectbox("Leukozyten (gesamt)", ["Normbereich", "Erhöht (Leukozytose)", "Erniedrigt (Leukopenie)"])
    with col3:
        c_eosi = st.selectbox("Eosinophile Granulozyten", ["Normbereich", "Erhöht (Allergie/Parasitose)", "Deutlich erhöht"])
    with col4:
        c_thromb = st.selectbox("Thrombozyten", ["Normbereich", "Erniedrigt (Thrombozytopenie)", "Erhöht"])

# ----------------- TAB 2: ALLERGIESCAN -----------------
with tab_allergie:
    st.markdown("#### 🔍 Allergiediagnostik – Reaktionsintensität:")
    st.caption("Skala: 0 = Negativ | + = Geringgradig | ++ = Mittelgradig | +++ = Hochgradig")
    
    st.markdown('<div class="section-title">Milben & Insekten</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_futter_milben = st.selectbox("Futtermilben (Acarus/Tyrophagus)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c2:
        a_staub_milben = st.selectbox("Hausstaubmilben (Dermatophagoides)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c3:
        a_floh = st.selectbox("Flohspeichel (Ctenocephalides)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c4:
        a_muecken = st.selectbox("Kriebelmücken / Stechmücken", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])

    st.markdown('<div class="section-title">Schimmelpilze & Sporen</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_asperg = st.selectbox("Aspergillus", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c2:
        a_altern = st.selectbox("Alternaria", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c3:
        a_clado = st.selectbox("Cladosporium", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c4:
        a_penic = st.selectbox("Penicillium", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])

    st.markdown('<div class="section-title">Baum-, Gräser- & Kräuterpollen</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        a_frueh = st.selectbox("Frühblühende Bäume (Birke, Erle, Hasel)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c2:
        a_spaet = st.selectbox("Spätblühende Bäume (Esche, Eiche, Buche)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c3:
        a_graeser = st.selectbox("Wiesengräser & Kräuter (Lieschgras, Beifuß)", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])

    st.markdown('<div class="section-title">Futtermittel – Proteinquellen</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_rind = st.selectbox("Rindfleisch", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_huhn = st.selectbox("Huhn / Geflügel", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_pute = st.selectbox("Pute", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c2:
        a_lamm = st.selectbox("Lamm / Schaf", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_schwein = st.selectbox("Schwein", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_pferd = st.selectbox("Pferdefleisch", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c3:
        a_ente = st.selectbox("Ente", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_kanin = st.selectbox("Kaninchen", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_wild = st.selectbox("Hirsch / Wild", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c4:
        a_fisch = st.selectbox("Lachs / Weißfisch", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_ei = st.selectbox("Hühnerei / Vollei", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_milch = st.selectbox("Kuhmilch / Kasein", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])

    st.markdown('<div class="section-title">Futtermittel – Kohlenhydrate & Saaten</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_weizen = st.selectbox("Weizen / Gluten", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_mais = st.selectbox("Mais", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c2:
        a_soja = st.selectbox("Soja", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_reis = st.selectbox("Reis", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
    with c3:
        a_kartoffel = st.selectbox("Kartoffel", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])
        a_hafer = st.selectbox("Hafer / Gerste", ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"])

# ----------------- TAB 3: PERSONALISIERTER HALTER-BERICHT -----------------
with tab_bericht:
    st.markdown("#### 📝 Individuelle Praxisnotizen & Therapiebegleitung:")
    praxis_hinweise = st.text_area(
        "Persönliche Empfehlungen / Dosierungen:",
        value="Ich empfehle, die naturheilkundliche Unterstützung für ca. 6 bis 8 Wochen konsequent durchzuführen und anschließend eine Laborkontrolle der veränderten Werte zu veranlassen.",
        height=90,
        help="Dieser Text wird direkt in den ausdruckbaren Briefbogen übernommen."
    )

    # Druck-Button (öffnet sofort den Druckdialog)
    druck_script = """
<style>
    @media print {
        .druck-button-container { display: none !important; }
    }
</style>
<div class="druck-button-container" style="margin: 15px 0;">
    <button onclick="window.parent.print()" style="
        background-color: #16a085;
        color: white;
        font-size: 1rem;
        font-weight: bold;
        padding: 10px 22px;
        border: none;
        border-radius: 6px;
        cursor: pointer;
    ">
        🖨️ Halter-Bericht drucken / als PDF speichern
    </button>
    <span style="margin-left: 15px; color: #7f8c8d; font-size: 0.9rem;">
        (Alternativ im Browser einfach Strg + P drücken)
    </span>
</div>
"""
components.html(druck_script, height=60)


    # Auswertung generieren
    befund_punkte = []
    therapie_punkte = []
    
    # Nierencheck
    if "erhöht" in c_krea.lower() or "erhöht" in c_sdma.lower() or "erhöht" in c_harn.lower():
        befund_punkte.append("• **Nierenprofil:** Kreatinin, SDMA oder Harnstoff liegen über dem Referenzbereich. Die glomeruläre Filtrationsleistung ist eingeschränkt.")
        therapie_punkte.append("• **Renale Unterstützung:** Phytotherapie (Solidago virgaurea / Lespedeza capitata), Renes/Equisetum Comp., ausreichende Flüssigkeitsversorgung und phosphorarme Fütterung.")

    # Entzündung
    if "erhöht" in c_crp.lower() or "erhöht" in c_saa.lower():
        befund_punkte.append("• **Akute-Phase-Proteine (CRP/SAA):** Signifikante Entzündungsaktivität im Organismus nachweisbar.")
        therapie_punkte.append("• **Entzündungsmodulation:** Weihrauch (Boswellia serrata), hochdosierte Omega-3-Fettsäuren (EPA/DHA) und Antioxidantien.")

    # Leber
    if "erhöht" in c_alt.lower() or "erhöht" in c_gldh.lower() or "erhöht" in c_ap.lower():
        befund_punkte.append("• **Leber- und Gallenwerte:** Zellschädigungs- oder Stauungsmarker der Leber weisen erhöhte Enzymaktivitäten auf.")
        therapie_punkte.append("• **Hepatoprotektion:** Mariendistel (Silymarin), Artischockenextrakt, S-Adenosylmethionin (SAMe) und Hepar comp.")

    # Pankreas
    if "erhöht" in c_pli.lower() or "verdacht" in c_pli.lower():
        befund_punkte.append("• **Bauchspeicheldrüse (Pankreas):** Erhöhte Pankreaslipase weist auf eine Entzündung (Pankreatitis) hin.")
        therapie_punkte.append("• **Pankreasschutz:** Konsequent fettarme Rationsgestaltung (< 10-12 % i.Tr.), Schleimhautschutz und Darmentlastung.")

    # Schilddrüse
    if "hypothyreose" in c_t4.lower() or "unterfunktion" in c_tsh.lower():
        befund_punkte.append("• **Schilddrüse:** Erniedrigtes T4 bei erhöhtem TSH spricht für eine Schilddrüsenunterfunktion (Hypothyreose).")
        therapie_punkte.append("• **Schilddrüsenunterstützung:** Gezielte Jod- und Selenversorgung sowie Überprüfung der Rationszusammensetzung (kein Schlund-/Kehlkopffleisch).")

    # Eosinophile / Allergieverdacht
    if "erhöht" in c_eosi.lower():
        befund_punkte.append("• **Eosinophile Granulozyten:** Eosinophilie im Differentialblutbild – hinweisend auf allergische Prozesse oder Endoparasiten.")

    if not befund_punkte:
        befund_punkte.append("• Alle untersuchten Laborparameter bewegen sich im physiologischen Referenzbereich.")
        therapie_punkte.append("• Zurzeit sind keine spezifischen therapeutischen Maßnahmen erforderlich. Weiterhin auf artgerechte Ernährung und Vitalität achten.")

    # Allergieauswertung sammeln
    allergie_funde = []
    allergen_liste = [
        ("Futtermilben", a_futter_milben), ("Hausstaubmilben", a_staub_milben),
        ("Flohspeichel", a_floh), ("Kriebelmücken", a_muecken),
        ("Aspergillus", a_asperg), ("Alternaria", a_altern), ("Cladosporium", a_clado), ("Penicillium", a_penic),
        ("Frühblüher (Birke/Hasel)", a_frueh), ("Spätblüher (Esche/Eiche)", a_spaet), ("Wiesengräser/Kräuter", a_graeser),
        ("Rindfleisch", a_rind), ("Huhn/Geflügel", a_huhn), ("Pute", a_pute),
        ("Lamm", a_lamm), ("Schwein", a_schwein), ("Pferd", a_pferd),
        ("Ente", a_ente), ("Kaninchen", a_kanin), ("Wild/Hirsch", a_wild),
        ("Fisch", a_fisch), ("Hühnerei", a_ei), ("Kuhmilch", a_milch),
        ("Weizen/Gluten", a_weizen), ("Mais", a_mais), ("Soja", a_soja),
        ("Reis", a_reis), ("Kartoffel", a_kartoffel), ("Hafer/Gerste", a_hafer)
    ]

    for name, stufe in allergen_liste:
        if "+++" in stufe:
            allergie_funde.append(f"• **{name}:** 🔴 **HOCHGRADIG (+++)** – Strikte Karenz / Allergenmeidung erforderlich!")
        elif "++" in stufe:
            allergie_funde.append(f"• **{name}:** 🟠 **MITTELGRADIG (++)** – Allergenkontakt möglichst vermeiden.")
        elif "+" in stufe:
            allergie_funde.append(f"• **{name}:** 🟡 Geringgradig (+) – Beobachten / Sensibilisierung vorhanden.")

    # ================= GESCHLOSSENER BRIEFBOGEN =================
    st.markdown('<div class="praxis-card">', unsafe_allow_html=True)
    
    # Briefkopf
    k1, k2 = st.columns([3, 2])
    with k1:
        st.markdown("### 🐾 2 HANDS 4 PAWS")
        st.markdown("**Tierheilpraxis & Ernährungsberatung**  \nBefundbesprechung & Ganzheitlicher Therapieplan")
    with k2:
        st.markdown(f"**Datum:** {befund_datum.strftime('%d.%m.%Y')}  \n**Labor:** {labor_name}")
    
    st.markdown("---")
    
    # Anrede & Patientendaten
    st.markdown(f"**Liebe/r {p_halter},**")
    st.write(f"anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Labor- und Blutbildes für Ihren Patienten **{p_name}** ({p_art}, {p_rasse}, {p_alter} Jahre, {p_gewicht} kg).")
    
    # 1. Laborauswertung
    st.markdown("#### 1. Beurteilung der Laborwerte & Organachsen:")
    for bp in befund_punkte:
        st.markdown(bp)
        
    # 2. Allergieprofil
    st.markdown("#### 2. Auswertung des Allergiescans:")
    if allergie_funde:
        for af in allergie_funde:
            st.markdown(af)
    else:
        st.markdown("• In allen getesteten Allergenkategorien (Milben, Pollen, Schimmelpilze und Futtermittel) liegen **keine Reaktionen vor (alle 0 / negativ)**.")

    # 3. Ganzheitliche Therapie
    st.markdown("#### 3. Ganzheitliche & naturheilkundliche Unterstützungsempfehlungen:")
    for tp in therapie_punkte:
        st.markdown(tp)

    # 4. Praxisnotizen
    st.markdown("#### 4. Individuelle Dosierungen & Praxishinweise:")
    st.write(praxis_hinweise)

    # Grußformel
    st.markdown("---")
    st.markdown("Herzliche Grüße  \n**Ihre Tierheilpraxis 2 HANDS 4 PAWS**")
    
    st.markdown('</div>', unsafe_allow_html=True)
