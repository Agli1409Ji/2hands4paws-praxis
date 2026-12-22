import streamlit as st
import streamlit.components.v1 as components
from datetime import date

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Labor & Allergie-Dolmetscher Pro",
    page_icon="🩸",
    layout="wide"
)

# Sauberes CSS: Verhindert Code-Fragmente und isoliert den Ausdruck perfekt
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    
    .praxis-card {
        background-color: #ffffff;
        border: 2px solid #16a085;
        border-radius: 8px;
        padding: 30px;
        margin-top: 10px;
        color: #2c3e50;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }
    .therapie-kasten {
        background-color: #f2fcf9;
        border-left: 5px solid #16a085;
        padding: 10px 15px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .hinweis-kasten {
        background-color: #f9fbfb;
        border-left: 4px solid #7f8c8d;
        padding: 12px;
        border-radius: 4px;
        font-style: italic;
    }

    /* DRUCKANSICHT: Blendet alles rigoros aus, AUSSER dem reinen Praxisbrief */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .stTabs [role="tablist"], .no-print, button, .stButton, textarea, 
        [data-testid="stTextArea"], iframe, div[data-testid="stCustomComponentV1"],
        div.element-container:has(iframe), .main-header, .sub-header {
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
        .praxis-card {
            border: none !important;
            padding: 0 !important;
            margin: 0 !important;
            box-shadow: none !important;
        }
        @page {
            size: A4 portrait;
            margin: 15mm 15mm 15mm 15mm;
        }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo (nur am Bildschirm)
st.markdown('<div class="no-print">', unsafe_allow_html=True)
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Labor- & Allergie-Dolmetscher Pro</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# ----------------- SIDEBAR: PATIENTENDATEN -----------------
with st.sidebar:
    st.markdown("### 🐾 Patientendaten")
    p_halter = st.text_input("Tierhalter / Familie", value="Familie Schmidt")
    p_name = st.text_input("Name des Tieres", value="Balu")
    p_art = st.selectbox("Tierart", ["Hund", "Katze"])
    p_rasse = st.text_input("Rasse", value="Golden Retriever")
    p_alter = st.number_input("Alter (Jahre)", min_value=0.1, max_value=30.0, value=9.0, step=0.5)
    p_gewicht = st.number_input("Gewicht (kg)", min_value=0.5, max_value=120.0, value=28.5, step=0.5)
    p_labor = st.selectbox("Labor-Dienstleister", ["Idexx Laboratories", "Laboklin", "Synlab / Antech", "Inhouse / Sonstiges"])
    p_datum = st.date_input("Befunddatum", value=date.today())

# ----------------- TABS -----------------
tab_organ, tab_allergie, tab_bericht = st.tabs([
    "🩸 Organprofile, Hormone & Blutbild",
    "🔬 Allergiescan (Umwelt & Futter)",
    "📄 Personalisierter Halter-Bericht"
])

befunde_organ = []
therapien_organ = []

# =========================================================================
# TAB 1: ORGANPROFILE, HORMONE & BLUTBILD
# =========================================================================
with tab_organ:
    st.markdown("### 🧪 Laborwerte eingeben & bewerten")
    
    # 1. Niere
    st.markdown("#### 1. Nierenprofil & Elektrolyte")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st_rea = st.selectbox("Kreatinin", ["Normal", "Erhöht (Azotämie)", "Erniedrigt"])
        if "Erhöht" in st_rea:
            befunde_organ.append("Kreatinin erhöht: Verdacht auf Niereninsuffizienz (CNI/AKI) oder Dehydration.")
            therapien_organ.append("Nierenunterstützung: Phosphatarmes Futter, hochwertige Proteine, SUC (Solidago/Ubichinon/Coenzyme), Nierentee.")
    with col2:
        st_sdma = st.selectbox("SDMA (Frühmarker)", ["Normal", "Erhöht (> 14 µg/dl)", "Stark erhöht (> 20 µg/dl)"])
        if "Erhöht" in st_sdma:
            befunde_organ.append("SDMA erhöht: Früher Indikator für verminderte glomeruläre Filtrationsrate.")
            therapien_organ.append("Frühe Nierendiätetik: Ausreichende Hydratation, Omega-3-Fettsäuren (Lachsöl) zur Entzündungshemmung.")
    with col3:
        st_bun = st.selectbox("Harnstoff (BUN)", ["Normal", "Erhöht", "Erniedrigt"])
        if "Erhöht" in st_bun:
            befunde_organ.append("Harnstoff erhöht: Renale Dysfunktion oder proteinreiche Fütterung / Magenblutung.")
    with col4:
        st_phos = st.selectbox("Phosphat", ["Normal", "Erhöht (Hyperphosphatämie)", "Erniedrigt"])
        if "Erhöht" in st_phos:
            befunde_organ.append("Phosphat erhöht: Mangelnde renale Ausscheidung.")
            therapien_organ.append("Phosphatbinder einsetzen (z. B. Ipakitine, Calciumcarbonat zum Futter).")

    # 2. Leber & Galle
    st.markdown("#### 2. Leber- & Gallenprofil")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st_alt = st.selectbox("ALT / GPT", ["Normal", "Erhöht (Hepatozellulär)", "Stark erhöht"])
        if "Erhöht" in st_alt:
            befunde_organ.append("ALT erhöht: Hinweis auf Leberzellschädigung / Hepatitis.")
            therapien_organ.append("Leberschutz: Mariendistel (Silymarin), Artischocke, Vitamin-B-Komplex.")
    with col2:
        st_gldh = st.selectbox("GLDH", ["Normal", "Erhöht"])
        if "Erhöht" in st_gldh:
            befunde_organ.append("GLDH erhöht: Schwerere Leberzellnekrose.")
            therapien_organ.append("Hepatoprotektiva, hochverdauliche Proteine, fettreduzierte Schonkost.")
    with col3:
        st_ap = st.selectbox("Alkalische Phosphatase (AP)", ["Normal", "Erhöht (Cholestase / Cushing)", "Stark erhöht"])
        if "Erhöht" in st_ap:
            befunde_organ.append("AP erhöht: Hinweis auf Cholestase, Knochenstoffwechsel oder Hyperadrenokortizismus.")
    with col4:
        st_bili = st.selectbox("Bilirubin", ["Normal", "Erhöht (Ikterus)", "Stark erhöht"])
        if "Erhöht" in st_bili:
            befunde_organ.append("Bilirubin erhöht: Gallengangsstauung oder Hämolyse.")

    # 3. Pankreas & Magen-Darm
    st.markdown("#### 3. Bauchspeicheldrüse & Magen-Darm")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st_pli = st.selectbox("spec cPL / fPL (PLI)", ["Normal", "Grenzwertig", "Erhöht (Pankreatitis)"])
        if "Erhöht" in st_pli:
            befunde_organ.append("Spezifische Pankreaslipase erhöht: Akute oder chronische Pankreatitis.")
            therapien_organ.append("Pankreatitis-Management: Strenge Fettrestriktion (< 10-12 % i.Tr.), leicht verdauliche Schonkost, Pankreas-Enzyme bei Bedarf.")
    with col2:
        st_tli = st.selectbox("TLI (Trypsin-Like)", ["Normal", "Erniedrigt (EPI)", "Erhöht"])
        if "Erniedrigt" in st_tli:
            befunde_organ.append("TLI erniedrigt: Exokrine Pankreasinsuffizienz (EPI).")
            therapien_organ.append("Substitution mit Verdauungsenzymen (Almazyme o.ä.) zu jeder Mahlzeit.")
    with col3:
        st_b12 = st.selectbox("Vitamin B12", ["Normal", "Erniedrigt", "Erhöht"])
        if "Erniedrigt" in st_b12:
            befunde_organ.append("Vitamin B12 erniedrigt: Hinweis auf Resorptionsstörung im Ileum oder Dysbiose.")
            therapien_organ.append("Vitamin B12 hochdosiert oral oder subkutan substituieren (z. B. Methylcobalamin).")
    with col4:
        st_fols = st.selectbox("Folsäure", ["Normal", "Erniedrigt", "Erhöht (SIBO/Dysbiose)"])
        if "Erhöht" in st_fols:
            befunde_organ.append("Folsäure erhöht: Hinweis auf bakterielle Fehlbesiedlung des Dünndarms (SIBO/Dysbiose).")
            therapien_organ.append("Darmsanierung: Prä- und Probiotika, mikrobiologische Darmanalyse.")

    # 4. Akute Entzündung
    st.markdown("#### 4. Akute-Phase-Proteine / Entzündung")
    col1, col2 = st.columns(2)
    with col1:
        st_crp = st.selectbox("CRP (Hund)", ["Normal (< 10 mg/l)", "Mäßig erhöht (10-40 mg/l)", "Hochgradig erhöht (> 40 mg/l)"])
        if "erhöht" in st_crp:
            befunde_organ.append("C-reaktives Protein (CRP) erhöht: Signifikante systemische Entzündungsreaktion.")
            therapien_organ.append("Ganzheitliche Entzündungshemmung: Weihrauch (Boswellia), Kurkuma, Omega-3-Fettsäuren.")
    with col2:
        st_saa = st.selectbox("SAA (Katze)", ["Normal", "Erhöht (Akute Entzündung)", "Stark erhöht"])
        if "Erhöht" in st_saa:
            befunde_organ.append("Serum-Amyloid A (SAA) erhöht: Akute Phase-Reaktion bei der Katze.")
            therapien_organ.append("Fokus auf Schmerzfreiheit, Infektions- & Entzündungsmanagement.")

    # 5. Hormone
    st.markdown("#### 5. Endokrinologie & Hormone")
    col1, col2, col3 = st.columns(3)
    with col1:
        st_t4 = st.selectbox("Gesamt-T4", ["Normal", "Erniedrigt (Schilddrüsenunterfunktion?)", "Erhöht (Hyperthyreose Katze)"])
        if "Erniedrigt" in st_t4:
            befunde_organ.append("Gesamt-T4 erniedrigt: Hinweis auf Hypothyreose oder Non-Thyroidal Illness.")
        elif "Erhöht" in st_t4:
            befunde_organ.append("Gesamt-T4 erhöht: Verdacht auf feline Hyperthyreose.")
            therapien_organ.append("Hyperthyreose: Jodarme Fütterung, L-Carnitin, tierärztliche Thyreostatika-Abklärung.")
    with col2:
        st_ft4 = st.selectbox("Freies T4 (fT4) / TSH", ["Normal", "fT4 erniedrigt / TSH erhöht", "fT4 erhöht"])
        if "erniedrigt" in st_ft4:
            befunde_organ.append("fT4 erniedrigt / TSH erhöht: Bestätigung einer primären Hypothyreose beim Hund.")
            therapien_organ.append("Schilddrüsensupport: Selen, Zink, L-Tyrosin; ggf. tierärztliche Substitution mit Levothyroxin.")
    with col3:
        st_cort = st.selectbox("Basal-Cortisol", ["Normal", "Erniedrigt (< 2 µg/dl - V.a. Morbus Addison)", "Erhöht (Stress / Cushing)"])
        if "Erniedrigt" in st_cort:
            befunde_organ.append("Basal-Cortisol erniedrigt: Verdacht auf Hypoadrenokortizismus (Morbus Addison) - ACTH-Stimulationstest ratsam.")
            therapien_organ.append("Addison-Abklärung: Elektrolyte strikt überwachen (Na/K-Quotient).")

    # 6. Hämatologie (Großes Blutbild)
    st.markdown("#### 6. Großes Blutbild (Hämatologie)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st_ery = st.selectbox("Erythrozyten / Hämatokrit", ["Normal", "Erniedrigt (Anämie)", "Erhöht (Polyglobulie / Exsikkose)"])
        if "Anämie" in st_ery:
            befunde_organ.append("Erythrozyten/Hämatokrit erniedrigt: Anämie (regenerativ oder nicht-regenerativ abklären).")
            therapien_organ.append("Blutbildungsunterstützung: Eisen (Chelatform), B-Vitamine (B12, Folsäure), Kupfer.")
    with col2:
        st_leuko = st.selectbox("Leukozyten", ["Normal", "Erhöht (Leukozytose / Entzündung)", "Erniedrigt (Leukopenie)"])
        if "Erhöht" in st_leuko:
            befunde_organ.append("Leukozytose: Immunantwort auf bakterielle Infektion, Entzündung oder Stressleukogramm.")
            therapien_organ.append("Immunmodulation: Propolis, Echinacea, Vitalpilze (z. B. Coriolus).")
    with col3:
        st_thrombo = st.selectbox("Thrombozyten", ["Normal", "Erniedrigt (Thrombozytopenie)", "Erhöht"])
        if "Erniedrigt" in st_thrombo:
            befunde_organ.append("Thrombozytopenie: Blutungsrisiko beachten, Ursachenklärung (immunmediiert, Zeckenerkrankung).")

# =========================================================================
# TAB 2: ALLERGIESCAN
# =========================================================================
allergie_stufen = ["0 (negativ)", "+ (geringgradig)", "++ (mittelgradig)", "+++ (hochgradig)"]
reaktionen_allergie = []

with tab_allergie:
    st.markdown("### 🔬 Umfassender Allergiescan (IgE / IgG)")
    st.caption("Veterinärmedizinische Bewertung: 0 = negativ, + = geringgradig, ++ = mittelgradig, +++ = hochgradig")
    
    st.markdown("#### A. Milben & Insekten")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        a_fumi = st.selectbox("Futtermilben (Tyroglyphus)", allergie_stufen)
        if a_fumi != "0 (negativ)": reaktionen_allergie.append(("Futtermilben", a_fumi, "Trockenfutter strikt meiden, Nassfutter oder Frischfütterung bevorzugen."))
    with col2:
        a_hdmi = st.selectbox("Hausstaubmilben (Dermatophagoides)", allergie_stufen)
        if a_hdmi != "0 (negativ)": reaktionen_allergie.append(("Hausstaubmilben", a_hdmi, "Schlafplätze bei min. 60°C waschen, Milbenspray auf Neemölbasis nutzen."))
    with col3:
        a_floh = st.selectbox("Flohspeichel", allergie_stufen)
        if a_floh != "0 (negativ)": reaktionen_allergie.append(("Flohspeichel", a_floh, "Konsequente Flohprophylaxe unabdingbar."))
    with col4:
        a_muecke = st.selectbox("Mücken / Kriebelmücken", allergie_stufen)
        if a_muecke != "0 (negativ)": reaktionen_allergie.append(("Mückenstiche", a_muecke, "Repellentien auf pflanzlicher Basis anwenden."))

    st.markdown("#### B. Pollen & Schimmelpilze")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        a_graes = st.selectbox("Gräser- & Wiesenpollen", allergie_stufen)
        if a_graes != "0 (negativ)": reaktionen_allergie.append(("Gräserpollen", a_graes, "Nach Spaziergängen Pfoten mit lauwarmem Wasser abspülen."))
    with col2:
        a_baeum = st.selectbox("Baumpollen (Birke/Hasel)", allergie_stufen)
        if a_baeum != "0 (negativ)": reaktionen_allergie.append(("Baumpollen", a_baeum, "Saisonale Unterstützung mit Quercetin und Schwarzkümmelöl."))
    with col3:
        a_kraeut = st.selectbox("Kräuterpollen (Beifuß/Wegerich)", allergie_stufen)
        if a_kraeut != "0 (negativ)": reaktionen_allergie.append(("Kräuterpollen", a_kraeut, "Hautbarriere mit Omega-3 und Zink stärken."))
    with col4:
        a_schimm = st.selectbox("Schimmelpilze (Alternaria/Aspergillus)", allergie_stufen)
        if a_schimm != "0 (negativ)": reaktionen_allergie.append(("Schimmelpilze", a_schimm, "Feuchte Waldgebiete im Herbst meiden, Wohnräume lüften."))

    st.markdown("#### C. Futterproteine (Fleisch & Fisch)")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        a_rind = st.selectbox("Rindfleisch", allergie_stufen)
        if a_rind != "0 (negativ)": reaktionen_allergie.append(("Rindfleisch", a_rind, "Rind komplett aus dem Speiseplan eliminieren."))
    with col2:
        a_huhn = st.selectbox("Huhn / Geflügel", allergie_stufen)
        if a_huhn != "0 (negativ)": reaktionen_allergie.append(("Geflügel/Huhn", a_huhn, "Geflügel und Geflügelfett meiden."))
    with col3:
        a_lamm = st.selectbox("Lammfleisch", allergie_stufen)
        if a_lamm != "0 (negativ)": reaktionen_allergie.append(("Lamm", a_lamm, "Lammprotein eliminieren."))
    with col4:
        a_fisch = st.selectbox("Lachs / Meeresfisch", allergie_stufen)
        if a_fisch != "0 (negativ)": reaktionen_allergie.append(("Fisch (Lachs)", a_fisch, "Fischöle durch Algenöl ersetzen."))

    st.markdown("#### D. Kohlenhydrate & Beilagen")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        a_weiz = st.selectbox("Weizen / Gluten", allergie_stufen)
        if a_weiz != "0 (negativ)": reaktionen_allergie.append(("Weizen/Gluten", a_weiz, "Strikte glutenfreie Kost einhalten."))
    with col2:
        a_soja = st.selectbox("Soja", allergie_stufen)
        if a_soja != "0 (negativ)": reaktionen_allergie.append(("Soja", a_soja, "Verstecktes Soja in Fertigfuttermitteln meiden."))
    with col3:
        a_mais = st.selectbox("Mais", allergie_stufen)
        if a_mais != "0 (negativ)": reaktionen_allergie.append(("Mais", a_mais, "Maisfreie Rationen wählen."))
    with col4:
        a_milch = st.selectbox("Kuhmilchprodukte", allergie_stufen)
        if a_milch != "0 (negativ)": reaktionen_allergie.append(("Milchprodukte", a_milch, "Keinen Hüttenkäse, Joghurt oder Quark füttern."))

# =========================================================================
# TAB 3: PERSONALISIERTER HALTER-BERICHT
# =========================================================================
with tab_bericht:
    # Notizfeld & Druck-Knopf NUR am Bildschirm anzeigen (Klasse: no-print)
    st.markdown('<div class="no-print">', unsafe_allow_html=True)
    st.markdown("### 📝 Individuelle Praxisnotizen & Therapiebegleitung:")
    praxis_hinweise = st.text_area(
        "Persönliche Empfehlungen der Therapeutin:",
        value="Ich empfehle, die oben genannten naturheilkundlichen Maßnahmen für ca. 6 bis 8 Wochen durchzuführen und anschließend eine Laborkontrolle zur Verlaufskontrolle zu veranlassen.",
        height=80
    )
    
    # Drucken-Button mit window.print()
    druck_html = """
    <div style="margin: 15px 0;">
        <button onclick="window.parent.print()" style="
            background-color: #16a085;
            color: white;
            font-size: 1rem;
            font-weight: bold;
            padding: 10px 24px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            box-shadow: 0 2px 4px rgba(0,0,0,0.15);
        ">
            🖨️ Halter-Bericht drucken / als PDF speichern
        </button>
        <span style="margin-left: 15px; color: #7f8c8d; font-size: 0.9rem;">
            (Tipp: Im Druckfenster 'Als PDF speichern' wählen)
        </span>
    </div>
    """
    components.html(druck_html, height=55)
    st.markdown('</div>', unsafe_allow_html=True)

    # DER REINE PRAXIS-BEFUNDBRIEF (Wird gedruckt)
    st.markdown('<div class="praxis-card">', unsafe_allow_html=True)

    # Praxis-Briefkopf
    k1, k2 = st.columns([3, 2])
    with k1:
        st.markdown("### 🐾 2 HANDS 4 PAWS")
        st.markdown("**Tierheilpraxis & Ernährungsberatung**  \nBefundbesprechung & Ganzheitlicher Therapieplan")
    with k2:
        st.markdown(f"**Datum:** {p_datum.strftime('%d.%m.%Y')}  \n**Labor:** {p_labor}")

    st.markdown("---")
    st.markdown(f"**Liebe/r {p_halter},**")
    st.markdown(f"anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Labor- und Blutbildes für Ihren Patienten **{p_name}** ({p_art}, {p_rasse}, {p_alter} Jahre, {p_gewicht} kg).")

    # 1. Laborwerte
    st.markdown("### 1. Beurteilung der Laborwerte & Organachsen:")
    if befunde_organ:
        for b in befunde_organ:
            st.markdown(f"- {b}")
    else:
        st.markdown("- Alle untersuchten Laborparameter bewegen sich im physiologischen Referenzbereich.")

    # 2. Allergiescan
    st.markdown("### 2. Auswertung des Allergiescans:")
    if reaktionen_allergie:
        for item, stufe, massnahme in reaktionen_allergie:
            st.markdown(f"- **{item}**: Reaktion **{stufe}** → *Empfehlung: {massnahme}*")
    else:
        st.markdown("- In allen getesteten Allergenkategorien (Milben, Pollen, Schimmelpilze und Futtermittel) liegen keine Reaktionen vor (alle 0 / negativ).")

    # 3. Therapien
    st.markdown("### 3. Ganzheitliche & naturheilkundliche Unterstützungsempfehlungen:")
    if therapien_organ:
        for t in list(set(therapien_organ)):
            st.markdown(f'<div class="therapie-kasten">• {t}</div>', unsafe_allow_html=True)
    else:
        st.markdown("- Zurzeit sind keine speziellen therapeutischen Maßnahmen erforderlich. Weiterhin auf artgerechte Fütterung achten.")

    # 4. Praxisnotizen
    st.markdown("### 4. Individuelle Praxishinweise & Dosierungen:")
    st.markdown(f'<div class="hinweis-kasten">{praxis_hinweise}</div>', unsafe_allow_html=True)

    # Unterschrift
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("Herzliche Grüße,<br>**Ihre Tierheilpraxis 2 HANDS 4 PAWS**", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
