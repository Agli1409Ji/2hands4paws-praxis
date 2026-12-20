import streamlit as st
import pandas as pd
from datetime import date

# Seitenkonfiguration
st.set_page_config(
    page_title="2 HANDS 4 PAWS - Praxisportal",
    page_icon="🐾",
    layout="wide"
)

# ----------------- PASSWORTSCHUTZ -----------------
PRAXIS_PASSWORT = "paws2026"  # Hier Ihr Wunschpasswort eintragen

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def check_password():
    if st.session_state.get("password_input") == PRAXIS_PASSWORT:
        st.session_state.authenticated = True
    else:
        st.error("Falsches Praxis-Passwort. Bitte erneut versuchen.")

if not st.session_state.authenticated:
    st.markdown("### 🐾 2 HANDS 4 PAWS - Geschützter Praxisbereich")
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.text_input("Bitte Praxis-Passwort eingeben:", type="password", key="password_input", on_change=check_password)
    st.stop()

# ----------------- PRAXIS-HEADER & DESIGN -----------------
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    .praxis-warn-box { background-color: #fff3cd !important; border-left: 6px solid #e67e22 !important; padding: 12px !important; margin-bottom: 10px !important; color: #1a252f !important; font-weight: 500 !important; border-radius: 4px; }
    .praxis-solution-box { background-color: #fbeee6 !important; border-left: 6px solid #d35400 !important; padding: 12px !important; margin-bottom: 10px !important; color: #1a252f !important; font-weight: 500 !important; border-radius: 4px; }
    .praxis-ok-box { background-color: #d4edda !important; border-left: 6px solid #27ae60 !important; padding: 12px !important; margin-bottom: 10px !important; color: #155724 !important; font-weight: 500 !important; border-radius: 4px; }
    .halter-brief { background-color: #ffffff !important; border: 1px solid #bdc3c7 !important; padding: 25px !important; border-radius: 8px !important; color: #2c3e50 !important; line-height: 1.6 !important; }
    @media print {
        .stSidebar, .stButton, header, footer, .stTabs [role="tablist"] { display: none !important; }
        .halter-brief { border: none !important; padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Digitales Praxisportal</div>', unsafe_allow_html=True)

# ----------------- MODUL-AUSWAHL IN DER SEITENLEISTE -----------------
st.sidebar.title("Navigation")
modul = st.sidebar.radio(
    "Modul auswählen:",
    [
        "🐾 Rations- & Futterrechner Pro",
        "🩸 Labor- & Blutbild-Dolmetscher",
        "🌿 Phyto-, Moor- & Mykotherapie (in Vorbereitung)",
        "⚖️ Kot- & Darmsanierung (in Vorbereitung)",
        "🦴 Gangbild-Analyse (in Vorbereitung)"
    ]
)

# ----------------- MODUL 1: FUTTERRECHNER PRO -----------------
if modul == "🐾 Rations- & Futterrechner Pro":
    st.markdown('<div class="section-title"><h3>🐾 Professionelle Rationsprüfung (FEDIAF / NRC)</h3></div>', unsafe_allow_html=True)
    
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        tierart = st.selectbox("Tierart", ["Hund", "Katze"], key="f_tierart")
        tier_name = st.text_input("Name des Tieres", "Balu", key="f_name")
        gewicht = st.number_input("Körpergewicht (kg)", 1.0, 90.0, 20.0, 0.5, key="f_gew")
    with col_t2:
        aktivitaet = st.selectbox("Aktivitätslevel", ["Normal aktiv", "Sehr aktiv / Sport", "Ruhig / Senior / Kastriert"], key="f_akt")
        tier_foto = st.file_uploader("Patientenfoto hochladen (optional)", type=["png", "jpg", "jpeg"], key="f_foto")
        if tier_foto:
            st.image(tier_foto, width=150, caption=f"Patient: {tier_name}")

    faktor = 95 if aktivitaet == "Normal aktiv" else (110 if "aktiv" in aktivitaet else 75)
    if tierart == "Katze":
        bed_energie = round(60 * (gewicht ** 0.67))
        bed_protein = round(5.0 * gewicht, 1)
    else:
        bed_energie = round(faktor * (gewicht ** 0.75))
        bed_protein = round(2.5 * gewicht, 1)
        
    bed_ca = round(bed_energie * 0.13)
    bed_p = round(bed_energie * 0.10)
    bed_fe = round(bed_energie * 0.0075, 2)
    bed_zn = round(bed_energie * 0.015, 2)
    bed_jod = round(bed_energie * 0.0029, 2)
    bed_vitd = round(bed_energie * 0.13)

    st.info(f"📊 **Tagesbedarf für {tier_name}:** Energie: ~{bed_energie} kcal | Rohprotein: ~{bed_protein} g | Calcium: ~{bed_ca} mg | Phosphor: ~{bed_p} mg")

    st.write("---")
    st.markdown("#### 🥣 Rationszusammenstellung")
    
    # Standardauswahl an Komponenten
    futter_liste = {
        "Rindfleisch mager (21% Prot, 3% Fett)": {"kcal": 1.15, "prot": 0.21, "fett": 0.03, "ca": 0.1, "p": 1.9, "zn": 0.045, "feuchte": 74.0},
        "Pferdefleisch mager (21.5% Prot, 2.5% Fett)": {"kcal": 1.10, "prot": 0.215, "fett": 0.025, "ca": 0.11, "p": 1.95, "zn": 0.032, "feuchte": 75.0},
        "Kartoffeln gekocht": {"kcal": 0.70, "prot": 0.018, "fett": 0.001, "ca": 0.06, "p": 0.5, "zn": 0.003, "feuchte": 78.0},
        "Möhren püriert": {"kcal": 0.30, "prot": 0.008, "fett": 0.002, "ca": 0.3, "p": 0.3, "zn": 0.002, "feuchte": 88.0},
        "Eierschalenpulver (Zusatz)": {"kcal": 0.0, "prot": 0.0, "fett": 0.0, "ca": 370.0, "p": 0.0, "zn": 0.0, "feuchte": 0.5},
        "Seealgenmehl (Jod-Zusatz)": {"kcal": 0.0, "prot": 0.06, "fett": 0.02, "ca": 18.0, "p": 1.5, "zn": 0.02, "feuchte": 10.0},
        "Dorschlebertran (Vit. D-Zusatz)": {"kcal": 9.0, "prot": 0.0, "fett": 1.0, "ca": 0.0, "p": 0.0, "zn": 0.0, "feuchte": 0.0}
    }

    menge_fleisch = st.slider("Mageres Muskelfleisch (g)", 0, 1000, int(gewicht * 15))
    menge_kh = st.slider("Kohlenhydrate (Kartoffeln gekocht) (g)", 0, 500, int(gewicht * 5))
    menge_gem = st.slider("Gemüse / Ballaststoffe (g)", 0, 300, int(gewicht * 3))
    menge_ca = st.slider("Eierschalenpulver (g)", 0.0, 10.0, 2.0, 0.5)

    ist_kcal = (menge_fleisch * 1.15) + (menge_kh * 0.7) + (menge_gem * 0.3)
    ist_prot = (menge_fleisch * 0.21) + (menge_kh * 0.018) + (menge_gem * 0.008)
    ist_ca = (menge_fleisch * 0.1) + (menge_ca * 370.0)
    ist_p = (menge_fleisch * 1.9) + (menge_kh * 0.5)
    ca_p_ratio = round(ist_ca / max(ist_p, 1), 2)

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Energie", f"{round(ist_kcal)} kcal", f"{round(ist_kcal - bed_energie)} kcal")
    col_m2.metric("Rohprotein", f"{round(ist_prot, 1)} g", f"{round(ist_prot - bed_protein, 1)} g")
    col_m3.metric("Calcium", f"{round(ist_ca)} mg", f"{round(ist_ca - bed_ca)} mg")
    col_m4.metric("Ca/P-Verhältnis", f"{ca_p_ratio} : 1", "Soll: 1.2 - 1.4 : 1")

    st.markdown('<div class="section-title"><h4>Praxis-Diagnostik: Defizite, Überschüsse & Ausgleich</h4></div>', unsafe_allow_html=True)
    if ist_ca < bed_ca * 0.8:
        st.markdown(f'<div class="praxis-warn-box">⚠️ <b>Calciumdefizit:</b> Es werden nur {round(ist_ca)} mg von benötigten {bed_ca} mg erreicht.</div>', unsafe_allow_html=True)
        st.markdown('<div class="praxis-solution-box">💡 <b>Lösung:</b> Eierschalenpulver (~370 mg Ca/g), Algenkalk oder Calciumcarbonat ergänzen.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="praxis-ok-box">✅ <b>Calciumversorgung:</b> Im bedarfsdeckenden Bereich.</div>', unsafe_allow_html=True)

    if ca_p_ratio < 1.1:
        st.markdown(f'<div class="praxis-warn-box">⚠️ <b>Ungünstiges Ca/P-Verhältnis ({ca_p_ratio}:1):</b> Zu viel Phosphor im Verhältnis zu Calcium (Gefahr für Nebenschilddrüse & Nieren).</div>', unsafe_allow_html=True)

# ----------------- MODUL 2: LABOR- & BLUTBILD-DOLMETSCHER -----------------
elif modul == "🩸 Labor- & Blutbild-Dolmetscher":
    st.markdown('<div class="section-title"><h3>🩸 Labor- & Blutbild-Dolmetscher Pro</h3></div>', unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        h_tierart = st.selectbox("Tierart", ["Hund", "Katze"], key="b_art")
        h_name = st.text_input("Name des Tieres", "Balu", key="b_name")
        h_halter = st.text_input("Name Halter/in", "Familie Schmidt", key="b_halter")
    with col_p2:
        h_datum = st.date_input("Befunddatum", date.today(), key="b_dat")
        h_labor = st.selectbox("Labor", ["Idexx", "Laboklin", "Synlab", "Praxiseigen"], key="b_lab")

    st.write("---")
    st.markdown("#### 🔬 Laborwerte eintragen")
    
    col_v1, col_v2, col_v3 = st.columns(3)
    with col_v1:
        st.markdown("<b>Niere & Elektrolyte</b>", unsafe_allow_html=True)
        val_krea = st.number_input("Kreatinin (mg/dl)", 0.1, 15.0, 1.1, 0.1)
        val_urea = st.number_input("Harnstoff (mg/dl)", 5.0, 250.0, 38.0, 1.0)
        val_sdma = st.number_input("SDMA (µg/dl)", 0.0, 80.0, 11.0, 1.0)
    with col_v2:
        st.markdown("<b>Leber & Galle</b>", unsafe_allow_html=True)
        val_alt = st.number_input("ALT / GPT (U/l)", 5.0, 1000.0, 45.0, 5.0)
        val_ap = st.number_input("AP (U/l)", 5.0, 1200.0, 60.0, 5.0)
        val_gldh = st.number_input("GLDH (U/l)", 1.0, 200.0, 4.0, 1.0)
    with col_v3:
        st.markdown("<b>Pankreas & Stoffwechsel</b>", unsafe_allow_html=True)
        val_lipase = st.number_input("DGGR-Lipase (U/l)", 10.0, 800.0, 65.0, 5.0)
        val_glu = st.number_input("Glukose (mg/dl)", 30.0, 500.0, 95.0, 5.0)

    st.write("---")
    st.markdown('<div class="section-title"><h3>📑 Personalisierter Halter-Bericht & Naturheilkundlicher Plan</h3></div>', unsafe_allow_html=True)
    
    auffaelligkeiten = []
    massnahmen = []

    if val_krea > (1.4 if h_tierart == "Hund" else 1.9) or val_sdma > 14.0:
        auffaelligkeiten.append(f"• <b>Nierenparameter erhöht:</b> Kreatinin ({val_krea} mg/dl) oder SDMA ({val_sdma} µg/dl) liegen über der Norm. Dies deutet auf eine verminderte Filtrationsleistung der Nieren hin.")
        massnahmen.append("• <b>Nierenunterstützung:</b> Nierenschonende Ernährung (phosphatreduziert, moderater Gehalt an hochwertigem Protein), Trinkmengensteigerung durch Brühe/Schonkostsuppe, naturheilkundliche Begleitung (z. B. Solidago, SUC-Therapie oder mikronisierte Huminsäuren zur Toxinbindung im Darm).")

    if val_alt > (90.0 if h_tierart == "Hund" else 85.0):
        auffaelligkeiten.append(f"• <b>Leberwert (ALT) erhöht:</b> Der Wert liegt bei {val_alt} U/l. ALT ist ein leberspezifisches Enzym, das bei Reizung oder Belastung der Leberzellen freigesetzt wird.")
        massnahmen.append("• <b>Leberunterstützung:</b> Gabe von Mariendistelsamenextrakt (Silymarin), Artischocke zur Förderung des Gallenflusses und B-Vitamin-Komplex zur Entlastung des Leberstoffwechsels.")

    if val_lipase > (120.0 if h_tierart == "Hund" else 60.0):
        auffaelligkeiten.append(f"• <b>Pankreas-Enzym (DGGR-Lipase) erhöht:</b> Wert von {val_lipase} U/l weist auf eine Überlastung oder Reizung der Bauchspeicheldrüse hin.")
        massnahmen.append("• <b>Pankreas-Schonkost:</b> Strikt fettarme Fütterung (< 10-12 % Fett in der Trockensubstanz), Aufteilung in mehrere kleine Mahlzeiten, ggf. Unterstützung mit Enzymen oder Mykotherapie (z. B. Hericium).")

    if not auffaelligkeiten:
        auffaelligkeiten.append("• <b>Alle geprüften Organwerte befinden sich im Referenzbereich.</b> Es liegen aktuell keine Hinweise auf akute Organbelastungen vor.")
        massnahmen.append("• Zur Gesunderhaltung wird die bisherige bedarfsdeckende Fütterung und ein jährlicher Routine-Check empfohlen.")

    notizen = st.text_area("Individuelle Praxis-Notizen & Dosierungsempfehlungen:", "Therapieplan für 4-6 Wochen; anschließende Kontrolluntersuchung vereinbart.")

    # Der druckbare Halterbrief
    st.markdown(f"""
    <div class="halter-brief">
        <h3 style="color:#16a085; margin-top:0;">Laborauswertung & Naturheilkundliche Empfehlungen</h3>
        <b>Patient:</b> {h_name} ({h_tierart}) | <b>Halter/in:</b> {h_halter} | <b>Datum:</b> {h_datum.strftime('%d.%m.%Y')}<br>
        <b>Labor:</b> {h_labor}
        <hr style="border: 0; border-top: 1px solid #eee; margin: 15px 0;">
        <p>Liebe/r {h_halter},</p>
        <p>wir haben das aktuelle Laborprofil von <b>{h_name}</b> ausgewertet. Nachfolgend finden Sie eine verständliche Zusammenfassung der wichtigsten Organwerte sowie unsere naturheilkundlichen Empfehlungen zur schonenden Unterstützung:</p>
        
        <h4 style="color:#2c3e50; margin-bottom: 5px;">1. Befundzusammenfassung:</h4>
        {'<br>'.join(auffaelligkeiten)}
        
        <h4 style="color:#2c3e50; margin-top: 15px; margin-bottom: 5px;">2. Empfohlene naturheilkundliche Maßnahmen:</h4>
        {'<br>'.join(massnahmen)}
        
        <h4 style="color:#2c3e50; margin-top: 15px; margin-bottom: 5px;">3. Praxisanmerkungen:</h4>
        <p>{notizen}</p>
        
        <br>
        <p>Herzliche Grüße,<br><b>Ihre Praxis 2 HANDS 4 PAWS</b></p>
    </div>
    """, unsafe_allow_html=True)

    st.button("🖨️ Diesen Halter-Bericht drucken / als PDF speichern")

else:
    st.info("Dieses Modul wird aktuell für die Praxis vorbereitet.")
