import streamlit as st
import streamlit.components.v1 as components
from datetime import date

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung & Mikrobiom",
    page_icon="🦠",
    layout="wide"
)

# Styling: Praxis-Design & saubere Druckansicht (Druck-Button/Tabs/Sidebar unsichtbar)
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
        margin-top: 10px;
        color: #2c3e50;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }
    .phase-kasten {
        background-color: #f4faf8;
        border-left: 5px solid #16a085;
        padding: 12px 18px;
        margin: 10px 0;
        border-radius: 4px;
    }
    .warn-kasten {
        background-color: #fef9e7;
        border-left: 5px solid #f39c12;
        padding: 12px 18px;
        margin: 10px 0;
        border-radius: 4px;
    }

    /* DRUCKANSICHT: Nur der fertige Halter-Darmsanierungsplan wird gedruckt */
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
            margin: 15mm;
        }
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo (nur am Bildschirm sichtbar)
st.markdown('<div class="no-print">', unsafe_allow_html=True)
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Kotbefund-Dolmetscher & Darmsanierung Pro</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# ----------------- SIDEBAR: PATIENTENDATEN -----------------
with st.sidebar:
    st.markdown("### 🐾 Patientendaten")
    p_halter = st.text_input("Tierhalter / Familie", value="Familie Schmidt")
    p_name = st.text_input("Name des Tieres", value="Balu")
    p_art = st.selectbox("Tierart", ["Hund", "Katze"])
    p_rasse = st.text_input("Rasse", value="Golden Retriever")
    p_alter = st.number_input("Alter (Jahre)", min_value=0.1, max_value=30.0, value=7.5, step=0.5)
    p_gewicht = st.number_input("Gewicht (kg)", min_value=0.5, max_value=120.0, value=28.0, step=0.5)
    p_labor = st.selectbox("Labor", ["Laboklin", "Enterosan Vet", "Idexx Laboratories", "Vetscreen", "Inhouse"])
    p_datum = st.date_input("Befunddatum", value=date.today())

# ----------------- TABS -----------------
tab_kot, tab_sanierung, tab_plan = st.tabs([
    "🔬 Kotbefund & Mikrobiomanalyse",
    "💊 Darmsanierungs-Baukasten (3 Phasen)",
    "📄 Halter-Leitfaden & Ausdruck"
])

befunde_kot = []
empfehlungen_therapie = []

# =========================================================
# TAB 1: KOTBEFUND-EINGABE & ANALYSE
# =========================================================
with tab_kot:
    st.markdown("#### 1. Makroskopie & Verdauungsrückstände")
    c1, c2, c3 = st.columns(3)
    with c1:
        k_konsistenz = st.selectbox("Kotkonsistenz", ["Normal geformt", "Breiig / Weich", "Wässriger Durchfall", "Zu hart / Schafskotartig", "Schleimüberzug"])
    with c2:
        k_farbe = st.selectbox("Farbe", ["Normal braun", "Gelblich / Lehmfarben", "Dunkel / Teerstuhl", "Grünlich", "Mit Blutbeimengung"])
    with c3:
        k_ph = st.number_input("pH-Wert des Kotes", min_value=4.0, max_value=9.5, value=6.5, step=0.1, help="Hund normal: 6,0 - 7,2 | Katze normal: 6,2 - 7,2")

    c4, c5, c6 = st.columns(3)
    with c4:
        v_fett = st.selectbox("Fettausnutzung", ["Normal / Negativ", "Gering vermehrt (+)", "Deutlich erhöht (++)"])
    with c5:
        v_staerke = st.selectbox("Stärkeausnutzung", ["Normal / Negativ", "Gering vermehrt (+)", "Deutlich erhöht (++)"])
    with c6:
        v_muskel = st.selectbox("Muskelfasern / Eiweiß", ["Normal / Negativ", "Gering unverdaut (+)", "Deutlich vermehrt (++)"])

    st.markdown("---")
    st.markdown("#### 2. Mikrobiom-Flora & Fäulniskeime")
    c7, c8, c9 = st.columns(3)
    with c7:
        m_coli = st.selectbox("Escherichia coli (physiol.)", ["Normal / Ausgeglichen", "Vermindert (Dysbiose)", "Vermehrt"])
        m_lacto = st.selectbox("Laktobazillen / Milchsäurebakt.", ["Physiologisch vorhanden", "Stark vermindert (Mangel)", "Fehlt völlig"])
    with c8:
        m_entero = st.selectbox("Enterococcus faecalis", ["Normal", "Vermindert", "Vermehrt"])
        m_bifido = st.selectbox("Bifidobakterien", ["Physiologisch vorhanden", "Stark vermindert"])
    with c9:
        m_clostridien = st.selectbox("Clostridium perfringens", ["Physiologischer Bereich", "Vermehrt ohne Toxin", "Erhöht + Enterotoxin positiv!"])
        m_haem = st.selectbox("Hämolysierende E. coli / Fäulnis", ["Negativ", "Geringgradig", "Hochgradig nachgewiesen"])

    st.markdown("---")
    st.markdown("#### 3. Mykologie, Parasiten & Entzündungsmarker")
    c10, c11, c12 = st.columns(3)
    with c10:
        p_giardien = st.selectbox("Giardien (Koproantigen EIA)", ["Negativ", "Positiv (akuter Befall)", "Schwach positiv / Verlaufskontrolle"])
        p_parasiten = st.selectbox("Würmer / Kokzidien", ["Kein Nachweis von Parasitenstadien", "Spulwürmer / Hakenwürmer", "Kokzidien / Giardien-Zysten", "Bandwurmeier"])
    with c11:
        p_candida = st.selectbox("Candida albicans / Hefen", ["Kein Pilzwachstum", "Mäßiger Gehalt", "Hoher Gehalt (Dysbiose)"])
        m_salmonellen = st.selectbox("Salmonellen / Campylobacter", ["Negativ", "Campylobacter positiv", "Salmonellen positiv"])
    with c12:
        d_siga = st.selectbox("Sekretorisches IgA (sIgA / Schleimhautimmunität)", ["Normaler Referenzbereich", "Erniedrigt (Schleimhautschwäche)", "Erhöht (Aktive Reizung / Allergie)"])
        d_calpro = st.selectbox("Calprotectin (Mukosale Entzündung)", ["Im Normbereich", "Geringgradig erhöht", "Deutlich erhöht (IBD/Leaky-Gut-Verdacht)"])

# Logische Interpretation der Befunde
if k_ph > 7.3:
    befunde_kot.append(f"**Erhöhter Kot-pH-Wert ({k_ph}):** Verschiebung ins alkalische Milieu begünstigt Fäulnisbakterien und schwächt die physiologische Milchsäurebarriere.")
    empfehlungen_therapie.append("Ansäuerung des Darmmilieus und Verdrängung alkalischer Fäulniskeime (z. B. durch fermentierte Kräuter oder FOS).")
elif k_ph < 5.8:
    befunde_kot.append(f"**Niedriger Kot-pH-Wert ({k_ph}):** Saures Milieu, häufig assoziiert mit Kohlenhydrat-Gärungsprozessen oder gestörter Pufferung.")

if v_fett != "Normal / Negativ" or v_muskel != "Normal / Negativ":
    befunde_kot.append(f"**Verdauungsrückstände ({v_fett if v_fett != 'Normal / Negativ' else ''} {v_muskel if v_muskel != 'Normal / Negativ' else ''}):** Hinweis auf exokrine Pankreasschwäche oder beschleunigte Dünndarmpassage.")
    empfehlungen_therapie.append("Pankreasenzym-Unterstützung und leicht verdauliche, fettarme Schonkost zur Entlastung des oberen Verdauungstrakts.")

if m_lacto != "Physiologisch vorhanden" or m_bifido != "Physiologisch vorhanden" or m_coli == "Vermindert (Dysbiose)":
    befunde_kot.append("**Schwere Dysbiose des protektiven Mikrobioms:** Wesentliche aerobe und anaerobe Schutzkeime (Laktobazillen/Bifidos) sind verarmt.")
    empfehlungen_therapie.append("Gezielte Zufuhr synbiotischer Kulturen (z. B. *Enterococcus faecium*, Laktobazillen) kombiniert mit präbiotischen Ballaststoffen.")

if "Enterotoxin positiv" in m_clostridien or m_haem == "Hochgradig nachgewiesen":
    befunde_kot.append(f"**Fäulnisflora aktiv:** {m_clostridien}. Gefahr von Toxinresorption und Schleimhautreizung.")
    empfehlungen_therapie.append("Bindung mikrobieller Toxine (Huminsäuren, Moortränke oder Klinoptilolith/Zeolith) und Reduktion leicht fermentierbarer Eiweiße.")

if "Positiv" in p_giardien:
    befunde_kot.append(f"**Giardiose nachgewiesen ({p_giardien}):** Belastung der Dünndarmschleimhaut durch Flagellaten.")
    empfehlungen_therapie.append("Konsequente kohlenhydratarme Schonkost, Kräuterzubereitungen (z. B. Oregano-/Thymianextrakte, MSM) und Hygienemaßnahmen im Haushalt.")

if d_calpro != "Im Normbereich" or d_siga == "Erniedrigt (Schleimhautschwäche)":
    befunde_kot.append(f"**Schleimhautbarriere / Leaky Gut:** sIgA {d_siga}, Calprotectin {d_calpro}. Hinweis auf entzündliche Schleimhautbeteiligung.")
    empfehlungen_therapie.append("Darmschleimhautregeneration mit L-Glutamin, Ulmenrinde (Slippery Elm) und Zink.")

# =========================================================
# TAB 2: BAUKASTEN FÜR DIE 3-PHASEN-DARMSANIERUNG
# =========================================================
with tab_sanierung:
    st.markdown("### 🛠️ Individueller 3-Phasen-Aufbauplan")
    st.info("Passen Sie die vorgeschlagenen Präparate und Dosierungen individuell an das Körpergewicht des Patienten an.")

    col_p1, col_p2, col_p3 = st.columns(3)

    with col_p1:
        st.markdown("#### Phase 1: Entlastung & Toxinbindung")
        st.caption("Dauer: ca. 10 - 14 Tage")
        p1_mittel = st.multiselect(
            "Präparate Phase 1",
            ["Moorliquid / Trinkmoor", "Natur-Klinoptilolith (Zeolith)", "Huminsäuren (z.B. Sobamin)", "Flohsamenschalen (gequollen)"],
            default=["Moorliquid / Trinkmoor", "Flohsamenschalen (gequollen)"]
        )
        p1_dosierung = st.text_area(
            "Dosierungsanweisung Phase 1",
            f"• Trinkmoor: 1x tgl. ca. {round(p_gewicht * 0.3, 1)} - {round(p_gewicht * 0.5, 1)} ml ins Futter mischen.\n"
            f"• Flohsamenschalen: 1/2 TL in reichlich lauwarmem Wasser 20 Min. vorquellen lassen."
        )

    with col_p2:
        st.markdown("#### Phase 2: Schleimhautregeneration")
        st.caption("Dauer: ca. 3 - 4 Wochen (überlappend)")
        p2_mittel = st.multiselect(
            "Präparate Phase 2",
            ["Amerikanische Rotulmenrinde (Slippery Elm Bark)", "L-Glutamin Reinsubstanz", "Eibischwurzel-Mazerat", "Zink-Bisglycinat", "Omega-3 Lachsöl / Algenöl"],
            default=["Amerikanische Rotulmenrinde (Slippery Elm Bark)", "L-Glutamin Reinsubstanz"]
        )
        p2_dosierung = st.text_area(
            "Dosierungsanweisung Phase 2",
            f"• Ulmenrindensirup (SEB): ca. 30 Min. vor den Hauptmahlzeiten mit einer Spritze ins Maul oder pur anbieten.\n"
            f"• L-Glutamin: ca. {round(p_gewicht * 20)} mg täglich zur Reparatur der Darmepithelzellen."
        )

    with col_p3:
        st.markdown("#### Phase 3: Mikrobiom & Probiotika")
        st.caption("Dauer: ca. 6 - 8 Wochen")
        p3_mittel = st.multiselect(
            "Präparate Phase 3",
            ["Multispezies-Probiotikum (Enterococcus, Lacto, Bifido)", "Topinambur / Inulin (Präbiotika)", "Fermentgetreide / EM-Ferment", "Resistente Stärke (Kartoffelmehl abgekühlt)"],
            default=["Multispezies-Probiotikum (Enterococcus, Lacto, Bifido)", "Topinambur / Inulin (Präbiotika)"]
        )
        p3_dosierung = st.text_area(
            "Dosierungsanweisung Phase 3",
            f"• Synbiotikum: Morgens und abends je nach Herstellerangabe über das handwarme Futter geben.\n"
            f"• Präbiotika (FOS/Inulin): Langsam einschleichend dosieren, um Blähungen zu vermeiden."
        )

    st.markdown("---")
    st.markdown("#### 🥗 Begleitende Fütterungsempfehlung während der Sanierung")
    diaet_hinweis = st.text_area(
        "Fütterungsempfehlung für den Halter",
        "• Leicht verdauliche Monoprotein-Kost (z. B. gedämpftes Huhn oder Pute mit Moroscher Karottensuppe).\n"
        "• Auf zuckerhaltige Leckerlis, Trockenkauartikel mit Bindegewebsüberschuss und Milchprodukte vorerst verzichten.\n"
        "• Futter stets zimmertemperiert anbieten und Fütterungszeiten ruhig gestalten."
    )

# =========================================================
# TAB 3: HALTER-LEITFADEN & AUSDRUCK
# =========================================================
with tab_plan:
    st.markdown('<div class="no-print">', unsafe_allow_html=True)
    st.markdown("### 🖨️ Druckfertiger Sanierungsplan für den Tierhalter")
    st.caption("Klicken Sie auf den Button, um den Leitfaden direkt auszudrucken oder als PDF abzuspeichern.")
    
    # Eleganter Druck-Button über HTML/JS
    components.html("""
    <button onclick="window.parent.print();" style="
        background-color: #16a085;
        color: white;
        border: none;
        padding: 10px 22px;
        font-size: 15px;
        font-weight: bold;
        border-radius: 6px;
        cursor: pointer;
        box-shadow: 0 2px 4px rgba(0,0,0,0.15);
    ">🖨️ Diesen Sanierungsplan drucken / als PDF speichern</button>
    """, height=45)
    st.markdown('</div>', unsafe_allow_html=True)

    # Zusammenstellung des reinen Praxisbriefs
    st.markdown('<div class="praxis-card">', unsafe_allow_html=True)
    
    # Kopfzeile
    col_b1, col_b2 = st.columns([3, 2])
    with col_b1:
        st.markdown("### 🐾 2 HANDS 4 PAWS")
        st.markdown("**Tierheilpraxis & Ernährungsberatung**  \n*Ganzheitliche Darmgesundheit & Mikrobiomtherapie*")
    with col_b2:
        st.markdown(f"**Datum:** {p_datum.strftime('%d.%m.%Y')}  \n**Labor:** {p_labor}")
    
    st.markdown("---")
    st.markdown(f"**Liebe/r {p_halter},**")
    st.write(f"anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Kot- und Mikrobiomprofils für **{p_name}** ({p_art}, {p_rasse}, {p_alter} Jahre, {p_gewicht} kg) sowie den darauf abgestimmten, schrittweisen Darmsanierungsplan.")

    st.markdown("#### 1. Zusammenfassung der Kotbefunde & Dysbiose")
    if befunde_kot:
        for b in befunde_kot:
            st.markdown(f"- {b}")
    else:
        st.markdown("- Es liegen keine gravierenden Abweichungen der physiologischen Darmflora vor. Die Darmflora zeigt sich weitgehend stabil.")

    st.markdown("#### 2. Der 3-Phasen-Sanierungsplan für zu Hause")
    
    st.markdown('<div class="phase-kasten">', unsafe_allow_html=True)
    st.markdown("**🌱 Phase 1: Bindung von Stoffwechselendprodukten & Entlastung**")
    st.markdown(f"**Ausgewählte Präparate:** {', '.join(p1_mittel) if p1_mittel else 'Keine'}")
    st.write(p1_dosierung)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="phase-kasten">', unsafe_allow_html=True)
    st.markdown("**🛡️ Phase 2: Regeneration der Schleimhaut & Epithelschutz**")
    st.markdown(f"**Ausgewählte Präparate:** {', '.join(p2_mittel) if p2_mittel else 'Keine'}")
    st.write(p2_dosierung)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="phase-kasten">', unsafe_allow_html=True)
    st.markdown("**🦠 Phase 3: Wiederaufbau der physiologischen Darmflora (Mikrobiom)**")
    st.markdown(f"**Ausgewählte Präparate:** {', '.join(p3_mittel) if p3_mittel else 'Keine'}")
    st.write(p3_dosierung)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("#### 3. Begleitende Fütterung & Praxisnotizen")
    st.write(diaet_hinweis)

    st.markdown("---")
    st.markdown(f"Herzliche Grüße,  \n**Ihre Tierheilpraxis 2 HANDS 4 PAWS**")
    st.markdown('</div>', unsafe_allow_html=True)
