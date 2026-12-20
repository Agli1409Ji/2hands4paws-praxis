import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import date

# Seitenkonfiguration
st.set_page_config(
    page_title="2 HANDS 4 PAWS - Labor & Allergie-Dolmetscher",
    page_icon="🩸",
    layout="wide"
)

# Praxis-Design & Druckoptimierung
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 15px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    
    .labor-warn {
        background-color: #fff3cd !important;
        border-left: 6px solid #e67e22 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 6px !important;
        color: #1a252f !important;
        font-size: 0.95rem !important;
    }
    .labor-alarm {
        background-color: #fadbd8 !important;
        border-left: 6px solid #e74c3c !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 6px !important;
        color: #1a252f !important;
        font-size: 0.95rem !important;
    }
    .labor-ok {
        background-color: #d4edda !important;
        border-left: 6px solid #27ae60 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 6px !important;
        color: #155724 !important;
        font-size: 0.95rem !important;
    }
    .halter-brief {
        background-color: #ffffff !important;
        border: 2px solid #16a085 !important;
        padding: 25px !important;
        border-radius: 8px !important;
        color: #2c3e50 !important;
        font-family: 'Segoe UI', Arial, sans-serif !important;
        line-height: 1.6 !important;
        margin-top: 15px;
    }
    .brief-empfehlung {
        background-color: #f2fcf9;
        border-left: 4px solid #16a085;
        padding: 10px 14px;
        margin: 8px 0;
        border-radius: 4px;
    }
    @media print {
        .stSidebar, .stButton, header, footer, .stTabs [role="tablist"], iframe { display: none !important; }
        .halter-brief { border: none !important; padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Labor-, Allergie- & Therapieplaner</div>', unsafe_allow_html=True)

# ----------------- PATIENTENDATEN (SIDEBAR) -----------------
st.sidebar.header("🐾 Patientendaten")
halter_name = st.sidebar.text_input("Name Tierhalter/in", "Familie Schmidt")
tier_name = st.sidebar.text_input("Name des Tieres", "Balu")
tierart = st.sidebar.selectbox("Tierart", ["Hund", "Katze"])
tier_alter = st.sidebar.number_input("Alter (Jahre)", 0.5, 25.0, 7.0, 0.5)
tier_gewicht = st.sidebar.number_input("Gewicht (kg)", 0.5, 100.0, 18.0, 0.5)
befund_datum = st.sidebar.date_input("Datum des Befunds", date.today())
labor_name = st.sidebar.selectbox("Labor", ["Idexx Laboratories", "Laboklin", "Synlab", "Tierärztliches Eigenlabor", "Sonstiges"])

tier_foto = st.sidebar.file_uploader("Foto des Tieres (optional)", type=["jpg", "png", "jpeg"])
if tier_foto:
    st.sidebar.image(tier_foto, caption=f"Patient: {tier_name}", use_container_width=True)

# ----------------- TABS FÜR DIE AUSWERTUNG -----------------
tab_blut, tab_allergie, tab_auswertung, tab_brief = st.tabs([
    "🩸 Blutbild & Organe (Idexx-Profil)",
    "🌿 Allergiescan (Umwelt & Futter)",
    "🔍 Praxis-Diagnostik & Organachsen",
    "📑 Halter-Bericht & Therapieplan"
])

# -------------------------------------------------------------
# TAB 1: BLUTBILD & GERIATRISCHES PROFIL
# -------------------------------------------------------------
with tab_blut:
    st.markdown("### 🧪 Geriatrisches Profil & Spezifische Organparameter")
    
    col_k1, col_k2, col_k3 = st.columns(3)
    
    with col_k1:
        st.markdown("#### 🫘 Nierenprofil")
        krea = st.number_input("Kreatinin (mg/dl)", 0.0, 15.0, 1.1, 0.1, help="Hund: 0.5-1.4 | Katze: 0.6-1.6")
        harnstoff = st.number_input("Harnstoff-N / BUN (mg/dl)", 0.0, 200.0, 22.0, 1.0, help="Hund: 20-50 | Katze: 30-65")
        sdma = st.number_input("SDMA (µg/dl)", 0.0, 60.0, 11.0, 1.0, help="Norm: 0 - 14 µg/dl")
        phos = st.number_input("Phosphat (mmol/l)", 0.0, 6.0, 1.2, 0.1, help="Norm: 0.8 - 1.6 mmol/l")
        
        st.markdown("#### 🛡️ Akute-Phase / Entzündung")
        if tierart == "Hund":
            crp = st.number_input("CRP - C-reaktives Protein (mg/l)", 0.0, 150.0, 4.0, 0.5, help="Norm: < 10 mg/l")
            saa = 0.0
        else:
            saa = st.number_input("SAA - Serum Amyloid A (mg/l)", 0.0, 150.0, 2.0, 0.5, help="Norm Katze: < 5 mg/l")
            crp = 0.0

    with col_k2:
        st.markdown("#### 🫁 Leber- & Gallenprofil")
        alt = st.number_input("ALT / GPT (U/l)", 0.0, 1000.0, 45.0, 5.0, help="Hund: 10-100 | Katze: 15-90")
        gldh = st.number_input("GLDH (U/l)", 0.0, 200.0, 6.0, 1.0, help="Norm: < 10 U/l")
        ap = st.number_input("AP - Alk. Phosphatase (U/l)", 0.0, 1500.0, 60.0, 5.0, help="Hund: < 110 | Katze: < 60")
        bili = st.number_input("Bilirubin gesamt (mg/dl)", 0.0, 10.0, 0.2, 0.05, help="Norm: < 0.3 mg/dl")

        st.markdown("#### 🦋 Schilddrüse (Endokrinologie)")
        t4 = st.number_input("Gesamt-T4 (µg/dl)", 0.0, 15.0, 2.1, 0.1, help="Hund: 1.5-4.0 | Katze: 1.0-4.0")
        tsh = st.number_input("TSH canin (ng/ml)", 0.0, 5.0, 0.2, 0.05, help="Norm Hund: < 0.5 ng/ml")

    with col_k3:
        st.markdown("#### 🥞 Pankreas & Verdauung")
        pli = st.number_input("Pankreaslipase (spec cPL/fPL) (µg/l)", 0.0, 1500.0, 120.0, 10.0, help="Hund: <200 Norm, >400 Pankreatitis | Katze: <3.5 Norm, >5.4 Pankreatitis")
        tli = st.number_input("TLI (µg/l)", 0.0, 100.0, 18.0, 1.0, help="Exokrine Pankreasinsuffizienz EPI: < 5.0")
        b12 = st.number_input("Vitamin B12 (pg/ml)", 0.0, 2000.0, 450.0, 20.0, help="Norm: 300 - 800 pg/ml")
        fol = st.number_input("Folsäure (ng/ml)", 0.0, 40.0, 9.0, 0.5, help="Norm: 5 - 15 ng/ml")

# -------------------------------------------------------------
# TAB 2: STRUKTURIERTER ALLERGIESCAN
# -------------------------------------------------------------
with tab_allergie:
    st.markdown("### 🌿 Allergiescan & Antikörper-Screening (IgE / IgG)")
    st.caption("Wählen Sie den Reaktionsgrad aus dem Laborbericht (0 = Keine Reaktion, 1 = Gering/Grenzbereich, 2 = Mäßig, 3 = Hoch/Stark allergisch).")

    r_options = ["0 (Keine Reaktion)", "1 (Gering / fraglich)", "2 (Mäßig positiv)", "3 (Hochgradig positiv)"]

    al_col1, al_col2 = st.columns(2)

    with al_col1:
        st.markdown("#### 🕷️ 1. Milben (Hausstaub & Vorrat)")
        al_futtermilben = st.selectbox("Futtermilben (Acarus siro / Tyrophagus)", r_options, index=0)
        al_hausstaub = st.selectbox("Hausstaubmilben (D. farinae / D. pteronyssinus)", r_options, index=0)

        st.markdown("#### 🦟 2. Flöhe & Insekten")
        al_floh = st.selectbox("Flohspeichel (Ctenocephalides)", r_options, index=0)
        al_muecke = st.selectbox("Mücken / Stechmücken", r_options, index=0)

        st.markdown("#### 🍄 3. Schimmelpilze")
        al_schimmel = st.selectbox("Schimmelpilz-Mix (Alternaria, Aspergillus, Cladosporium, Penicillium)", r_options, index=0)

        st.markdown("#### 🌾 4. Baum-, Gräser- & Kräuterpollen")
        al_frueh = st.selectbox("Frühblüher Baumpollen (Birke, Erle, Hasel)", r_options, index=0)
        al_spaet = st.selectbox("Spätblüher Baumpollen (Esche, Buche, Eiche)", r_options, index=0)
        al_graeser = st.selectbox("Gräser- & Wiesenpollen (Lieschgras, Knäuelgras, Roggen)", r_options, index=0)
        al_kraeuter = st.selectbox("Kräuterpollen (Beifuß, Spitzwegerich, Brennnessel, Ambrosia)", r_options, index=0)

    with al_col2:
        st.markdown("#### 🥩 5. Futtermittel: Proteinquellen")
        al_rind = st.selectbox("Rindfleisch", r_options, index=0)
        al_huhn = st.selectbox("Huhn / Hähnchen", r_options, index=0)
        al_pute = st.selectbox("Pute / Truthahn", r_options, index=0)
        al_lamm = st.selectbox("Lamm / Schaf", r_options, index=0)
        al_schwein = st.selectbox("Schwein", r_options, index=0)
        al_pferd = st.selectbox("Pferdefleisch", r_options, index=0)
        al_fisch = st.selectbox("Lachs / Weißfisch", r_options, index=0)
        al_milch = st.selectbox("Kuhmilchprodukte / Kasein", r_options, index=0)

        st.markdown("#### 🌾 6. Futtermittel: Kohlenhydrate & Saaten")
        al_weizen = st.selectbox("Weizen / Gluten", r_options, index=0)
        al_mais = st.selectbox("Mais", r_options, index=0)
        al_soja = st.selectbox("Soja", r_options, index=0)
        al_reis = st.selectbox("Reis", r_options, index=0)
        al_kartoffel = st.selectbox("Kartoffel", r_options, index=0)

# -------------------------------------------------------------
# TAB 3: DIAGNOSTIK & ORGANACHSEN
# -------------------------------------------------------------
with tab_auswertung:
    st.markdown("### 🔍 Befund-Dolmetscher & Organanalysen")
    
    auffaelligkeiten = []
    empfehlungen = []

    # Nierenanalyse
    if sdma > 14 or krea > 1.4:
        auffaelligkeiten.append(f"**Nierenbelastung / Azotämie:** SDMA ({sdma} µg/dl) oder Kreatinin ({krea} mg/dl) erhöht.")
        empfehlungen.append("• **Nierenunterstützung:** Phytotherapeutisch Solidago virgaurea (Echte Goldrute), Lespedeza capitata oder SUC-Komplex. Phosphatarmes Futter anstreben.")
    
    # Entzündung
    if tierart == "Hund" and crp >= 10:
        auffaelligkeiten.append(f"**Systemische Akut-Entzündung:** CRP erhöht ({crp} mg/l).")
        empfehlungen.append("• **Entzündungsmodulation:** Weihrauch (Boswellia serrata), Omega-3-Fettsäuren (EPA/DHA) hochdosiert, Hagebuttenpulver.")
    elif tierart == "Katze" and saa >= 5:
        auffaelligkeiten.append(f"**Akut-Entzündung Katze:** SAA erhöht ({saa} mg/l).")
        empfehlungen.append("• **Ganzheitliche Entzündungshemmung:** Krillöl / Algenöl, Sanierung von Zähnen (FORL) oder Darm abklären.")

    # Pankreas
    limit_pli = 400 if tierart == "Hund" else 5.4
    if pli >= limit_pli:
        auffaelligkeiten.append(f"**Pankreatitis-Verdacht:** Pankreaslipase deutlich erhöht ({pli} µg/l).")
        empfehlungen.append("• **Pankreasschonung:** Streng fettreduzierte Schonkost (< 8% Fett in TS), mehrere kleine Rationen, Pankreasenzym-Substitution bei Insuffizienz.")

    # Leber
    if alt > 100 or gldh > 10:
        auffaelligkeiten.append(f"**Leberzell-Belastung:** Erhöhung von ALT ({alt} U/l) oder GLDH ({gldh} U/l).")
        empfehlungen.append("• **Hepatoprotektion:** Mariendistelextrakt (Silymarin mind. 70-80%), Artischockenextrakt zur Förderung des Galleflusses, SAMe.")

    # Allergie-Auswertung
    reaktive_allergene = []
    all_dict = {
        "Futtermilben": al_futtermilben, "Hausstaubmilben": al_hausstaub, "Flohspeichel": al_floh,
        "Schimmelpilze": al_schimmel, "Frühblüher": al_frueh, "Gräser/Wiesen": al_graeser,
        "Kräuterpollen": al_kraeuter, "Rind": al_rind, "Huhn": al_huhn, "Pute": al_pute,
        "Lamm": al_lamm, "Weizen/Gluten": al_weizen, "Mais": al_mais, "Soja": al_soja
    }
    for k, v in all_dict.items():
        if "2" in v or "3" in v:
            reaktive_allergene.append(f"{k} ({v[:1]})")

    if reaktive_allergene:
        auffaelligkeiten.append(f"**Reaktive Allergene festgestellt:** {', '.join(reaktive_allergene)}")
        empfehlungen.append("• **Allergiemanagement:** Striktes Meiden der positiven Futtermittel (Reine Ausschlussdiät mit Monoprotein). Bei Milbenallergie: Futter luftdicht einfrieren oder Nassfutter bevorzugen; Schlafplätze heiß waschen.")

    if not auffaelligkeiten:
        st.markdown('<div class="labor-ok">✅ <b>Alle eingegebenen Organwerte und Allergietests liegen im physiologischen Normbereich.</b></div>', unsafe_allow_html=True)
    else:
        for auff in auffaelligkeiten:
            st.markdown(f'<div class="labor-alarm">⚠️ {auff}</div>', unsafe_allow_html=True)
            
        st.markdown("#### 🌿 Vorgeschlagene naturheilkundliche Therapieansätze:")
        for empf in empfehlungen:
            st.markdown(f'<div class="labor-warn">{empf}</div>', unsafe_allow_html=True)

# -------------------------------------------------------------
# TAB 4: HALTER-BERICHT & PDF-DRUCK
# -------------------------------------------------------------
with tab_brief:
    st.markdown("### 📑 Personalisierter Befundbericht für den Tierhalter")
    
    individueller_text = st.text_area(
        "Persönliche Praxishinweise & Dosierungen für diesen Patienten:",
        f"Für {tier_name} empfehle ich eine konsequente Umsetzung der genannten Maßnahmen über einen Zeitraum von 6-8 Wochen. Danach erfolgt eine kurze Verlaufskontrolle."
    )

    # Der druckbare Praxisbrief
    st.markdown(f"""
    <div class="halter-brief">
        <div style="display:flex; justify-content:space-between; border-bottom:2px solid #16a085; padding-bottom:10px; margin-bottom:15px;">
            <div>
                <h2 style="color:#16a085; margin:0;">2 HANDS 4 PAWS</h2>
                <span style="font-size:0.9rem; color:#7f8c8d;">Tierheilpraxis & Ernährungsberatung • Ganzheitliche Befundbesprechung</span>
            </div>
            <div style="text-align:right; font-size:0.85rem; color:#7f8c8d;">
                Datum: {befund_datum.strftime('%d.%m.%Y')}<br>
                Referenzlabor: {labor_name}
            </div>
        </div>

        <p><b>Liebe/r {halter_name},</b></p>
        <p>anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Befundes für Ihren Liebling <b>{tier_name}</b> ({tierart}, {tier_alter} Jahre, {tier_gewicht} kg).</p>
        
        <h4 style="color:#16a085; margin-bottom:5px;">1. Zusammenfassende Beurteilung der Befunde:</h4>
        <p>
            {"Die Laborwerte zeigen eine schöne physiologische Organbalance ohne akute Entgleisungen." if not auffaelligkeiten else "<br>".join(["• " + a.replace("**", "") for a in auffaelligkeiten])}
        </p>

        <h4 style="color:#16a085; margin-bottom:5px;">2. Ganzheitliche & naturheilkundliche Unterstützungsempfehlungen:</h4>
        <div>
            {"<div class='brief-empfehlung'>Zur Gesunderhaltung weiterhin auf eine hochwertige, artgerechte Fütterung und ein stabiles Immunsystem achten.</div>" if not empfehlungen else "".join([f"<div class='brief-empfehlung'>{e}</div>" for e in empfehlungen])}
        </div>

        <h4 style="color:#16a085; margin-bottom:5px;">3. Individuelle Praxisanmerkung & Dosierungsschema:</h4>
        <p style="background-color:#fafafa; border:1px solid #e0e0e0; padding:12px; border-radius:4px;">
            {individueller_text}
        </p>

        <div style="margin-top:40px; border-top:1px solid #bdc3c7; padding-top:10px;">
            Herzliche Grüße,<br>
            <b>Ihre Tierheilpraxis 2 HANDS 4 PAWS</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Funktionierender Druck-Button
    st.markdown("<br>", unsafe_allow_html=True)
    druck_script = """
    <div style="text-align: center;">
        <button onclick="window.print()" style="
            background-color: #16a085;
            color: white;
            font-size: 1.15rem;
            font-weight: bold;
            padding: 14px 28px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            box-shadow: 0 4px 6px rgba(0,0,0,0.15);
        ">
            🖨️ Halter-Bericht drucken / als PDF speichern
        </button>
    </div>
    """
    components.html(druck_script, height=80)
