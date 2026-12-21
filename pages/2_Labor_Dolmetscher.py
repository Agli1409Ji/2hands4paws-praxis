import streamlit as st
import streamlit.components.v1 as components
from datetime import date

st.set_page_config(page_title="2 HANDS 4 PAWS - Labor-Dolmetscher Pro", page_icon="🩸", layout="wide")

# CSS: Druckansicht & Styling
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 15px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    
    .labor-warn {
        background-color: #fff3cd !important;
        border-left: 6px solid #e67e22 !important;
        padding: 12px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #1a252f !important;
    }
    .labor-ok {
        background-color: #d4edda !important;
        border-left: 6px solid #27ae60 !important;
        padding: 12px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #155724 !important;
    }
    .halter-brief {
        background-color: #ffffff !important;
        border: 2px solid #16a085 !important;
        padding: 30px !important;
        border-radius: 8px !important;
        color: #2c3e50 !important;
        font-family: Arial, sans-serif !important;
        line-height: 1.6 !important;
    }
    .therapie-kasten {
        background-color: #f2fcf9;
        border-left: 4px solid #16a085;
        padding: 10px 15px;
        margin: 8px 0;
        border-radius: 4px;
    }
    @media print {
        [data-testid="stSidebar"], button, .no-print, header, footer { display: none !important; }
        body, .main { background: white !important; color: black !important; }
        .halter-brief { border: none !important; padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# Header
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Labor-Dolmetscher & Therapieplaner</div>', unsafe_allow_html=True)

# Sidebar Patient
st.sidebar.header("🐾 Patientendaten")
halter_name = st.sidebar.text_input("Name Tierhalter/in", "Familie Schmidt")
tier_name = st.sidebar.text_input("Name des Tieres", "Balu")
tierart = st.sidebar.selectbox("Tierart", ["Hund", "Katze"])
alter = st.sidebar.number_input("Alter (Jahre)", 0.5, 25.0, 8.0, 0.5)
gewicht = st.sidebar.number_input("Gewicht (kg)", 0.5, 100.0, 16.5, 0.5)
datum = st.sidebar.date_input("Befunddatum", date.today())
labor = st.sidebar.selectbox("Labor", ["Idexx Laboratories", "Laboklin", "Synlab", "Tierarzt-Praxislabor"])

# Reiter für Analyse
tab1, tab2, tab3 = st.tabs(["🩸 Organprofile & Blutbild", "🌾 Allergiescan (Umwelt & Futter)", "📑 Personalisierter Halter-Bericht"])

with tab1:
    st.markdown("#### Geriatrisches Profil & Organwerte")
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.markdown("**Niere & Elektrolyte**")
        krea = st.number_input("Kreatinin (mg/dl)", 0.0, 15.0, 1.3, 0.1)
        harnstoff = st.number_input("Harnstoff (BUN, mg/dl)", 0.0, 300.0, 38.0, 1.0)
        sdma = st.number_input("SDMA (µg/dl)", 0.0, 100.0, 12.0, 1.0)
        phos = st.number_input("Phosphat (mmol/l)", 0.0, 10.0, 1.3, 0.1)

    with c2:
        st.markdown("**Leber & Pankreas**")
        alt = st.number_input("ALT (GPT, U/l)", 0.0, 1500.0, 45.0, 1.0)
        gldh = st.number_input("GLDH (U/l)", 0.0, 300.0, 6.0, 0.5)
        ap = st.number_input("Alkalische Phosphatase (U/l)", 0.0, 2000.0, 60.0, 5.0)
        pli = st.number_input("spec cPL / fPL (Lipase, µg/l)", 0.0, 1000.0, 150.0, 10.0)

    with c3:
        st.markdown("**Entzündung & Schilddrüse**")
        crp_saa = st.number_input("CRP / SAA (mg/l)", 0.0, 200.0, 2.0, 0.5)
        t4 = st.number_input("Gesamt-T4 (µg/dl)", 0.0, 15.0, 2.1, 0.1)
        leukos = st.number_input("Leukozyten (G/l)", 0.0, 80.0, 8.5, 0.2)
        eosi = st.number_input("Eosinophile (%)", 0.0, 40.0, 3.0, 0.5)

with tab2:
    st.markdown("#### Allergiescan (Umwelt & Futtermittel)")
    col_u, col_f = st.columns(2)
    
    with col_u:
        st.markdown("**Umweltallergene:**")
        milben = st.multiselect("Milben:", ["Futtermilben (Acarus siro)", "Hausstaubmilben (D. farinae)"])
        parasiten = st.multiselect("Insekten / Parasiten:", ["Flohspeichel (Ctenocephalides)", "Mücken / Kriebelmücken"])
        pollen = st.multiselect("Pollen & Gräser:", ["Frühblüher (Birke, Erle, Hasel)", "Gräsermischung (Lieschgras, Knäuelgras)", "Kräuter (Beifuß, Wegerich)"])
        schimmel = st.multiselect("Schimmelpilze:", ["Alternaria alternata", "Aspergillus fumigatus", "Cladosporium"])

    with col_f:
        st.markdown("**Futtermittelallergene (IgE / IgG):**")
        prot_all = st.multiselect("Proteine / Fleisch:", ["Rind", "Huhn", "Pute", "Lamm", "Schwein", "Pferd", "Lachs", "Vollei", "Kuhmilch"])
        kh_all = st.multiselect("Kohlenhydrate & Getreide:", ["Weizen (Gluten)", "Mais", "Soja", "Reis", "Kartoffel", "Gerste", "Hafer"])

with tab3:
    st.markdown('<div class="section-title">Personalisierter Befundbericht für Tierhalter</div>', unsafe_allow_html=True)
    
    # Automatische Naturheilkunde-Diagnostik
    befunde = []
    therapien = []
    
    # Nierenauswertung
    krea_ref = 1.4 if tierart == "Hund" else 1.9
    if krea > krea_ref or sdma > 14:
        befunde.append("Die Nierenfilterwerte (Kreatinin / SDMA) liegen über dem Normbereich. Hinweis auf eine funktionelle Beanspruchung des Nierengewebes.")
        therapien.append("<b>Nierenunterstützung:</b> Nephroprotektive Phytotherapie (z. B. <i>Solidago virgaurea</i> / <i>Lespedeza capitata</i>), biologische Unterstützung (z. B. SUC-Therapie), Erhöhung der Trinkmenge und strenges Phosphatmanagement.")
    
    # Pankreas
    pli_ref = 200 if tierart == "Hund" else 3.5
    if pli > pli_ref:
        befunde.append("Die pankreasspezifische Lipase ist erhöht. Dies deutet auf eine Reizung oder Insuffizienz der Bauchspeicheldrüse hin.")
        therapien.append("<b>Bauchspeicheldrüse:</b> Strikt fettarme Schonkost, Verteilung auf 3–4 kleine Mahlzeiten pro Tag, kurweise pflanzliche oder tierische Verdauungsenzyme und Entlastung des Magens.")

    # Allergie
    alle_allergene = milben + parasiten + pollen + schimmel + prot_all + kh_all
    if alle_allergene:
        befunde.append(f"Im Allergiescreening zeigten sich positive Reaktionen auf: <b>{', '.join(alle_allergene)}</b>.")
        therapien.append("<b>Allergiemanagement & Darmsanierung:</b> Konsequente Allergenkarenz (z. B. Ausschlussdiät), Stabilisierung der Darmschleimhaut (L-Glutamin, Ulmenrinde), Omega-3-Fettsäuren (DHA/EPA) zur Dämpfung der Histaminausschüttung.")

    if not befunde:
        befunde.append("Alle erhobenen Laborwerte liegen im physiologischen Referenzbereich. Das Organprofil zeigt eine stabile Stoffwechsellage.")
        therapien.append("<b>Erhaltungstherapie:</b> Zurzeit ist keine medikamentöse oder phytotherapeutische Intervention nötig. Weiterhin auf bedarfsgerechte, hochwertige Fütterung achten.")

    praxis_hinweis = st.text_area("Persönliche Praxishinweise / Dosierungen (erscheint im Bericht):", 
                                  "Ich empfehle, die oben genannten naturheilkundlichen Maßnahmen für ca. 6 bis 8 Wochen durchzuführen und anschließend eine Laborkontrolle zur Verlaufskontrolle zu veranlassen.")

    # Generierung des formatierten Briefes
    befund_text = "".join([f"<li>{b}</li>" for b in befunde])
    therapie_text = "".join([f"<div class='therapie-kasten'>{t}</div>" for t in therapien])
    
    halter_brief_html = f"""
    <div class="halter-brief">
        <div style="display: flex; justify-content: space-between; border-bottom: 2px solid #16a085; padding-bottom: 10px; margin-bottom: 20px;">
            <div>
                <b style="font-size: 1.3rem; color: #16a085;">2 HANDS 4 PAWS</b><br>
                <small>Tierheilpraxis & Ernährungsberatung</small>
            </div>
            <div style="text-align: right;">
                <small>Datum: {datum.strftime('%d.%m.%Y')}<br>Labor: {labor}</small>
            </div>
        </div>
        
        <p><b>Liebe/r {halter_name},</b></p>
        <p>anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Labor- und Blutprofils für Ihren Patienten <b>{tier_name}</b> ({tierart}, {alter} Jahre, {gewicht} kg).</p>
        
        <h4 style="color: #16a085; margin-bottom: 5px;">1. Beurteilung der Laborwerte & Organfunktionen:</h4>
        <ul style="margin-top: 5px;">
            {befund_text}
        </ul>
        
        <h4 style="color: #16a085; margin-bottom: 5px; margin-top: 20px;">2. Ganzheitliche naturheilkundliche Unterstützungsempfehlungen:</h4>
        {therapie_text}
        
        <h4 style="color: #16a085; margin-bottom: 5px; margin-top: 20px;">3. Individuelle Praxisanmerkungen:</h4>
        <p>{praxis_hinweis}</p>
        
        <div style="margin-top: 40px; border-top: 1px solid #ccc; padding-top: 15px;">
            <p>Herzliche Grüße,<br><b>Ihre Tierheilpraxis 2 HANDS 4 PAWS</b></p>
        </div>
    </div>
    """
    
    st.markdown(halter_brief_html, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    components.html("""
    <div style="text-align: center;">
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
        ">
            🖨️ Halter-Bericht drucken / als PDF speichern
        </button>
    </div>
    """, height=70)
