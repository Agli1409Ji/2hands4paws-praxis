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
    .therapie-box {
        background-color: #f2fcf9;
        border-left: 5px solid #16a085;
        padding: 10px 15px;
        margin: 8px 0;
        border-radius: 4px;
    }

    /* DRUCKANSICHT: Blendet alles aus, AUSSER dem Halter-Brief */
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

# ----------------- HAUPTBEREICH (TABS) -----------------
tab_organ, tab_allergie, tab_bericht = st.tabs([
    "🩸 Organprofile, Hormone & Blutbild",
    "🔬 Allergiescan (Umwelt & Futter)",
    "📄 Personalisierter Halter-Bericht"
])

# SPEICHER FÜR DIAGNOSEN & THERAPIEN
befunde_organ = []
therapie_empfehlungen = []

# =========================================================
# TAB 1: ORGANPROFILE, HORMONE & BLUTBILD
# =========================================================
with tab_organ:
    st.markdown('<div class="section-title">1. Nierenprofil & Elektrolyte</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        krea = st.number_input("Kreatinin (mg/dl)", min_value=0.0, max_value=15.0, value=1.2, step=0.1)
    with col2:
        harnstoff = st.number_input("Harnstoff / BUN (mg/dl)", min_value=0.0, max_value=250.0, value=22.0, step=1.0)
    with col3:
        sdma = st.number_input("SDMA (µg/dl)", min_value=0.0, max_value=100.0, value=11.0, step=0.5)
    with col4:
        phos = st.number_input("Phosphat (mmol/l)", min_value=0.0, max_value=10.0, value=1.1, step=0.1)

    # Nieren-Grenzwerte
    krea_max = 1.4 if p_art == "Hund" else 1.9
    harn_max = 30.0 if p_art == "Hund" else 35.0
    if sdma > 14.0 or krea > krea_max or harnstoff > harn_max:
        befunde_organ.append(f"**Nierenfunktion auffällig:** SDMA ({sdma} µg/dl), Kreatinin ({krea} mg/dl) oder Harnstoff ({harnstoff} mg/dl) liegen über der Labornorm.")
        therapie_empfehlungen.append("Renale Entlastung: Phytotherapie zur Nephronförderung (Solidago virgaurea, Lespedeza capitata), Feuchtigkeitszufuhr optimieren, Phosphatgehalt der Ration streng überwachen.")

    st.markdown('<div class="section-title">2. Leber- & Gallenprofil</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        alt = st.number_input("ALT / GPT (U/l)", min_value=0.0, max_value=2000.0, value=45.0, step=1.0)
    with col2:
        gldh = st.number_input("GLDH (U/l)", min_value=0.0, max_value=200.0, value=4.5, step=0.5)
    with col3:
        ap = st.number_input("Alkalische Phosphatase (U/l)", min_value=0.0, max_value=2000.0, value=55.0, step=1.0)
    with col4:
        bili = st.number_input("Bilirubin gesamt (mg/dl)", min_value=0.0, max_value=15.0, value=0.2, step=0.05)

    alt_max = 110.0 if p_art == "Hund" else 130.0
    if alt > alt_max or gldh > 12.0 or ap > 150.0:
        befunde_organ.append(f"**Leberzellbelastung:** Erhöhung von ALT ({alt} U/l), GLDH ({gldh} U/l) oder AP ({ap} U/l).")
        therapie_empfehlungen.append("Hepatische Unterstützung: Mariendistel-Extrakt (Silymarin zur Membranstabilisierung), Artischocke zur Cholerese, Zink-Supplementierung, leicht verdauliches Protein.")

    st.markdown('<div class="section-title">3. Pankreas, Magen-Darm & Entzündungsparameter</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        pli = st.number_input("spec cPL / fPL (µg/l)", min_value=0.0, max_value=1500.0, value=120.0, step=10.0)
    with col2:
        tli = st.number_input("TLI (µg/l)", min_value=0.0, max_value=100.0, value=25.0, step=1.0)
    with col3:
        if p_art == "Hund":
            crp = st.number_input("CRP (mg/l) - Hund", min_value=0.0, max_value=100.0, value=4.0, step=0.5)
            if crp > 10.0:
                befunde_organ.append(f"**Akute/Subakute Entzündung:** CRP erhöht mit {crp} mg/l.")
                therapie_empfehlungen.append("Antientzündliche Begleitung: Omega-3-Fettsäuren (EPA/DHA), Weihrauch (Boswellia), Darmschleimhaut-Regeneration.")
        else:
            saa = st.number_input("SAA (mg/l) - Katze", min_value=0.0, max_value=200.0, value=2.0, step=0.5)
            if saa > 5.0:
                befunde_organ.append(f"**Akute Phase-Reaktion:** SAA erhöht mit {saa} mg/l.")
                therapie_empfehlungen.append("Entzündungshemmung und Ursachenabklärung (Katze).")
    with col4:
        b12 = st.number_input("Vitamin B12 (pg/ml)", min_value=0.0, max_value=2000.0, value=450.0, step=20.0)

    pli_cut = 200.0 if p_art == "Hund" else 3.5
    if pli > pli_cut:
        befunde_organ.append(f"**Pankreasspezifische Belastung:** spec PL mit {pli} µg/l über dem Grenzwert.")
        therapie_empfehlungen.append("Pankreas-Management: Strenge Fettbegrenzung der Ration (< 10-12% i.Tr.), Verteilung auf mehrere kleine Mahlzeiten, B-Vitamin-Substitution.")

    st.markdown('<div class="section-title">4. Schilddrüsen- & Hormonprofil</div>', unsafe_allow_html=True)
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        t4 = st.number_input("T4 gesamt (µg/dl)", min_value=0.0, max_value=15.0, value=2.1, step=0.1)
    with col2:
        ft4 = st.number_input("Freies T4 (pmol/l)", min_value=0.0, max_value=60.0, value=18.0, step=0.5)
    with col3:
        t3 = st.number_input("T3 gesamt (ng/ml)", min_value=0.0, max_value=5.0, value=0.9, step=0.05)
    with col4:
        tsh = st.number_input("cTSH (ng/ml)", min_value=0.0, max_value=5.0, value=0.18, step=0.02)
    with col5:
        cortisol = st.number_input("Basal-Cortisol (µg/dl)", min_value=0.0, max_value=15.0, value=2.5, step=0.2)

    if p_art == "Hund" and (t4 < 1.3 or (t4 < 1.5 and tsh > 0.4)):
        befunde_organ.append(f"**Schilddrüsenunterfunktion (Verdacht SDU / Euthyroid Sick):** T4 liegt bei {t4} µg/dl (TSH: {tsh} ng/ml).")
        therapie_empfehlungen.append("Schilddrüsen-Support: Ausreichende Selen- und Zinkversorgung für die T4-T3-Konversion, Jodstatus über Seealgenmehl exakt einstellen, ggf. tierärztliche Hormonsubstitution prüfen.")
    elif p_art == "Katze" and t4 > 3.9:
        befunde_organ.append(f"**Schilddrüsenüberfunktion (Verdacht Feline Hyperthyreose):** T4 erhöht mit {t4} µg/dl.")
        therapie_empfehlungen.append("Feline Schilddrüsenbegleitung: Strikt jodarme Fütterung, Herz- und Nierenmonitoring.")

    st.markdown('<div class="section-title">5. Großes Blutbild (Hämatologie)</div>', unsafe_allow_html=True)
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        ery = st.number_input("Erythrozyten (T/l)", min_value=0.0, max_value=15.0, value=6.8, step=0.1)
    with col2:
        hkt = st.number_input("Hämatokrit (%)", min_value=0.0, max_value=75.0, value=44.0, step=1.0)
    with col3:
        hb = st.number_input("Hämoglobin (g/dl)", min_value=0.0, max_value=25.0, value=15.5, step=0.2)
    with col4:
        leuko = st.number_input("Leukozyten (G/l)", min_value=0.0, max_value=50.0, value=8.5, step=0.2)
    with col5:
        thrombo = st.number_input("Thrombozyten (G/l)", min_value=0.0, max_value=900.0, value=280.0, step=10.0)

    if hkt < 35.0 or ery < 5.0:
        befunde_organ.append(f"**Anämie-Anzeichen:** Hämatokrit ({hkt} %) und/oder Erythrozyten ({ery} T/l) erniedrigt.")
        therapie_empfehlungen.append("Blutbildungsförderung: Vitamin B-Komplex, Eisen, hochwertige Proteinquellen, Nierenfunktion überprüfen.")

# =========================================================
# TAB 2: ALLERGIESCAN (UMWELT & FUTTERMITTEL)
# =========================================================
with tab_allergie:
    st.markdown("Bewertungsskala: **0** = negativ | **+** = geringgradig | **++** = mittelgradig | **+++** = hochgradig")
    reaktions_skala = ["0", "+", "++", "+++"]
    allergie_funde = []

    st.markdown('<div class="section-title">1. Milben & Parasiten</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_futt = st.selectbox("Futtermilben (Acarus/Tyrophagus)", reaktions_skala, index=0)
    with c2:
        a_haus = st.selectbox("Hausstaubmilben (Dermatophagoides)", reaktions_skala, index=0)
    with c3:
        a_floh = st.selectbox("Flohspeichel (Ctenocephalides)", reaktions_skala, index=0)
    with c4:
        a_muecke = st.selectbox("Mücken / Kriebelmücken", reaktions_skala, index=0)

    st.markdown('<div class="section-title">2. Schimmelpilze & Sporen</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        a_alt = st.selectbox("Alternaria alternata", reaktions_skala, index=0)
    with c2:
        a_asp = st.selectbox("Aspergillus fumigatus", reaktions_skala, index=0)
    with c3:
        a_clad = st.selectbox("Cladosporium", reaktions_skala, index=0)
    with c4:
        a_pen = st.selectbox("Penicillium", reaktions_skala, index=0)

    st.markdown('<div class="section-title">3. Baum- & Gräserpollen</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        a_frueh = st.selectbox("Frühblüher (Birke, Hasel, Erle)", reaktions_skala, index=0)
    with c2:
        a_spaet = st.selectbox("Spätblüher (Esche, Eiche, Buche)", reaktions_skala, index=0)
    with c3:
        a_graes = st.selectbox("Gräser & Kräuter (Wiese, Wegerich, Beifuß)", reaktions_skala, index=0)

    st.markdown('<div class="section-title">4. Futtermittel-Proteine</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        f_rind = st.selectbox("Rindfleisch", reaktions_skala, index=0)
        f_huhn = st.selectbox("Huhn / Geflügel", reaktions_skala, index=0)
        f_pute = st.selectbox("Pute", reaktions_skala, index=0)
    with c2:
        f_lamm = st.selectbox("Lamm / Schaf", reaktions_skala, index=0)
        f_schwein = st.selectbox("Schwein", reaktions_skala, index=0)
        f_pferd = st.selectbox("Pferd", reaktions_skala, index=0)
    with c3:
        f_ente = st.selectbox("Ente", reaktions_skala, index=0)
        f_kanin = st.selectbox("Kaninchen", reaktions_skala, index=0)
        f_wild = st.selectbox("Hirsch / Wild", reaktions_skala, index=0)
    with c4:
        f_fisch = st.selectbox("Lachs / Fisch", reaktions_skala, index=0)
        f_ei = st.selectbox("Hühnerei", reaktions_skala, index=0)
        f_milch = st.selectbox("Kuhmilch / Kasein", reaktions_skala, index=0)

    st.markdown('<div class="section-title">5. Futtermittel-Kohlenhydrate & Saaten</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        f_weiz = st.selectbox("Weizen / Gluten", reaktions_skala, index=0)
        f_mais = st.selectbox("Mais", reaktions_skala, index=0)
    with c2:
        f_soja = st.selectbox("Soja", reaktions_skala, index=0)
        f_reis = st.selectbox("Reis", reaktions_skala, index=0)
    with c3:
        f_kart = st.selectbox("Kartoffel", reaktions_skala, index=0)
        f_gerste = st.selectbox("Gerste", reaktions_skala, index=0)
    with c4:
        f_hafer = st.selectbox("Hafer", reaktions_skala, index=0)

    # Allergien auswerten
    allergie_liste = [
        ("Futtermilben", a_futt), ("Hausstaubmilben", a_haus), ("Flohspeichel", a_floh), ("Mücken", a_muecke),
        ("Alternaria", a_alt), ("Aspergillus", a_asp), ("Cladosporium", a_clad), ("Penicillium", a_pen),
        ("Frühblüher-Pollen", a_frueh), ("Spätblüher-Pollen", a_spaet), ("Gräser & Kräuter", a_graes),
        ("Rind", f_rind), ("Huhn", f_huhn), ("Pute", f_pute), ("Lamm", f_lamm), ("Schwein", f_schwein),
        ("Pferd", f_pferd), ("Ente", f_ente), ("Kaninchen", f_kanin), ("Wild/Hirsch", f_wild),
        ("Lachs/Fisch", f_fisch), ("Vollei", f_ei), ("Kuhmilch", f_milch), ("Weizen/Gluten", f_weiz),
        ("Mais", f_mais), ("Soja", f_soja), ("Reis", f_reis), ("Kartoffel", f_kart), ("Gerste", f_gerste), ("Hafer", f_hafer)
    ]

    reaktive_allergene = [f"{item} ({reakt})" for item, reakt in allergie_liste if reakt != "0"]
    if reaktive_allergene:
        allergie_funde = reaktive_allergene
        therapie_empfehlungen.append("Allergie-Management: Striktes Allergenmeiden der positiv getesteten Komponenten. Darmsanierung zur Senkung der Durchlässigkeit (Leaky-Gut), Schwarzkümmelöl/Quercetin bei Umweltallergien.")

# =========================================================
# TAB 3: PERSONALISIERTER HALTER-BERICHT
# =========================================================
with tab_bericht:
    # Notizen-Eingabefeld (nur am Bildschirm sichtbar)
    st.markdown('<div class="no-print">', unsafe_allow_html=True)
    st.markdown("### 📝 Individuelle Praxisnotizen & Therapiebegleitung:")
    praxis_hinweise = st.text_area(
        "Persönliche Anmerkung (erscheint im ausgedruckten Befundbericht):",
        value="Ich empfehle, die oben genannten naturheilkundlichen Maßnahmen für ca. 6 bis 8 Wochen durchzuführen und anschließend eine Laborkontrolle zur Verlaufskontrolle zu veranlassen.",
        height=85
    )
    
    # Druck-Button (nur am Bildschirm sichtbar)
    druck_script = """
    <div style="text-align: left; margin: 15px 0 25px 0;">
        <button onclick="window.parent.print()" style="
            background-color: #16a085;
            color: white;
            font-size: 1.05rem;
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
            (Tipp: Im Druckfenster als Drucker einfach „Als PDF speichern“ wählen)
        </span>
    </div>
    """
    components.html(druck_script, height=60)
    st.markdown('</div>', unsafe_allow_html=True)

    # DER REINE PRAXIS-BRIEFBOGEN (WIRD GEDRUCKT)
    st.markdown(f"""
    <div class="praxis-card">
        <table style="width: 100%; border-bottom: 2px solid #16a085; padding-bottom: 12px; margin-bottom: 20px;">
            <tr>
                <td style="vertical-align: top;">
                    <div style="font-size: 1.8rem; font-weight: bold; color: #16a085;">🐾 2 HANDS 4 PAWS</div>
                    <div style="font-size: 0.95rem; color: #2c3e50; margin-top: 4px;">Tierheilpraxis & Ernährungsberatung</div>
                    <div style="font-size: 0.85rem; color: #7f8c8d;">Befundbesprechung & Ganzheitlicher Therapieplan</div>
                </td>
                <td style="vertical-align: top; text-align: right; font-size: 0.95rem; color: #2c3e50;">
                    <b>Datum:</b> {p_datum.strftime('%d.%m.%Y')}<br>
                    <b>Labor:</b> {p_labor}
                </td>
            </tr>
        </table>

        <p style="margin-top: 15px; font-size: 1rem;">
            <b>Liebe/r {p_halter},</b><br>
            anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Labor- und Blutbildes für Ihren Patienten 
            <b>{p_name}</b> ({p_art}, {p_rasse}, {p_alter} Jahre, {p_gewicht} kg).
        </p>

        <h4 style="color: #16a085; border-bottom: 1px solid #16a085; padding-bottom: 4px; margin-top: 25px;">
            1. Beurteilung der Laborwerte & Organachsen:
        </h4>
    """, unsafe_allow_html=True)

    if befunde_organ:
        for b in befunde_organ:
            st.markdown(f"- {b}")
    else:
        st.markdown("- Alle untersuchten Laborparameter bewegen sich im physiologischen Referenzbereich.")

    st.markdown("""
        <h4 style="color: #16a085; border-bottom: 1px solid #16a085; padding-bottom: 4px; margin-top: 25px;">
            2. Auswertung des Allergiescans:
        </h4>
    """, unsafe_allow_html=True)

    if allergie_funde:
        st.markdown(f"**Folgende Reaktionen wurden ermittelt:** {', '.join(allergie_funde)}")
    else:
        st.markdown("- In allen getesteten Allergenkategorien (Milben, Pollen, Schimmelpilze und Futtermittel) liegen keine Reaktionen vor (alle 0 / negativ).")

    st.markdown("""
        <h4 style="color: #16a085; border-bottom: 1px solid #16a085; padding-bottom: 4px; margin-top: 25px;">
            3. Ganzheitliche & naturheilkundliche Unterstützungsempfehlungen:
        </h4>
    """, unsafe_allow_html=True)

    if therapie_empfehlungen:
        for t in list(set(therapie_empfehlungen)):
            st.markdown(f"""
            <div class="therapie-box">
                🌿 {t}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("- Zurzeit sind keine speziellen therapeutischen Maßnahmen erforderlich. Weiterhin auf artgerechte Fütterung achten.")

    st.markdown(f"""
        <h4 style="color: #16a085; border-bottom: 1px solid #16a085; padding-bottom: 4px; margin-top: 25px;">
            4. Individuelle Praxishinweise & Dosierungen:
        </h4>
        <p style="background-color: #fcfcfc; padding: 12px; border-left: 3px solid #2c3e50; font-style: italic;">
            {praxis_hinweise}
        </p>

        <div style="margin-top: 45px; border-top: 1px solid #ccc; padding-top: 15px;">
            <p>Herzliche Grüße,<br><b>Ihre Tierheilpraxis 2 HANDS 4 PAWS</b></p>
        </div>
    </div>
    """, unsafe_allow_html=True)
