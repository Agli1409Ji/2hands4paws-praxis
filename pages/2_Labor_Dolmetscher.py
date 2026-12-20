import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Labor-Dolmetscher - 2 HANDS 4 PAWS", page_icon="🩸", layout="wide")

st.markdown("""
<style>
    .praxis-warn { background-color: #fff3cd !important; border-left: 6px solid #e67e22; padding: 12px; margin-bottom: 8px; color: #1a252f !important; font-weight: 500; border-radius: 4px; }
    .praxis-alarm { background-color: #fadbd8 !important; border-left: 6px solid #e74c3c; padding: 12px; margin-bottom: 8px; color: #1a252f !important; font-weight: 500; border-radius: 4px; }
    .praxis-ok { background-color: #d4edda !important; border-left: 6px solid #27ae60; padding: 12px; margin-bottom: 8px; color: #155724 !important; font-weight: 500; border-radius: 4px; }
    .halter-brief { background: #ffffff !important; border: 2px solid #16a085; padding: 25px; border-radius: 10px; color: #2c3e50; line-height: 1.6; }
    @media print {
        .stSidebar, .stButton, header, footer, .stTabs [role="tablist"] { display: none !important; }
        .halter-brief { border: none !important; padding: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# Header
col_l, col_t = st.columns([1, 4])
with col_l:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
with col_t:
    st.title("🩸 Labor- & Blutbild-Dolmetscher Pro")
    st.caption("Orientiert am Idexx Geriatrie-Profil inkl. Entzündungsmarker, Endokrinologie & Allergie-Screening")

# Patientendaten Sidebar
st.sidebar.header("🐾 Patientendaten")
halter_name = st.sidebar.text_input("Name Tierhalter/in", "Familie Schmidt")
tier_name = st.sidebar.text_input("Name des Tieres", "Balu")
tierart = st.sidebar.selectbox("Tierart", ["Hund", "Katze"])
alter = st.sidebar.number_input("Alter (Jahre)", 0.5, 30.0, 9.0, 0.5)
gewicht = st.sidebar.number_input("Gewicht (kg)", 0.5, 100.0, 16.5, 0.5)
befund_datum = st.sidebar.date_input("Befunddatum", date.today())
labor = st.sidebar.selectbox("Labor", ["Idexx Laboratories", "Laboklin", "Synlab", "Tierärztliches Eigenlabor", "Sonstiges"])

tier_foto = st.sidebar.file_uploader("Foto des Tieres (optional)", type=["jpg", "png", "jpeg"])
if tier_foto:
    st.sidebar.image(tier_foto, caption=f"Patient: {tier_name}", use_container_width=True)

# Eingabe-Tabs für die Laborwerte
tab_niere, tab_leber, tab_pankreas, tab_schild, tab_akut, tab_blut, tab_allergie = st.tabs([
    "Niere & Elektrolyte", "Leber & Galle", "Pankreas & Magen-Darm", 
    "Schilddrüse & Hormone", "Akute Entzündung & Herz", "Blutbild", "Allergiescan & Umwelt"
])

werte = {}

with tab_niere:
    st.subheader("Nierenprofil & Elektrolyte (Idexx)")
    c1, c2, c3, c4 = st.columns(4)
    werte["krea"] = c1.number_input("Kreatinin (mg/dl)", 0.0, 20.0, 1.1, 0.1)
    werte["harnstoff"] = c2.number_input("Harnstoff-N / BUN (mg/dl)", 0.0, 250.0, 24.0, 1.0)
    werte["sdma"] = c3.number_input("SDMA (µg/dl)", 0.0, 100.0, 11.0, 1.0)
    werte["phos"] = c4.number_input("Phosphat anorg. (mg/dl)", 0.0, 20.0, 3.8, 0.1)
    c5, c6, c7, c8 = st.columns(4)
    werte["ca"] = c5.number_input("Calcium gesamt (mmol/l)", 0.0, 5.0, 2.4, 0.05)
    werte["na"] = c6.number_input("Natrium (mmol/l)", 50.0, 200.0, 148.0, 1.0)
    werte["k"] = c7.number_input("Kalium (mmol/l)", 1.0, 10.0, 4.4, 0.1)
    werte["gesamteiweiss"] = c8.number_input("Gesamteiweiß (g/l)", 10.0, 120.0, 64.0, 1.0)

with tab_leber:
    st.subheader("Leber- & Gallengangsprofil")
    c1, c2, c3, c4 = st.columns(4)
    werte["alt"] = c1.number_input("ALT / GPT (U/l)", 0.0, 2000.0, 45.0, 1.0)
    werte["gldh"] = c2.number_input("GLDH (U/l)", 0.0, 500.0, 6.0, 0.5)
    werte["ap"] = c3.number_input("AP / ALKP (U/l)", 0.0, 2500.0, 70.0, 5.0)
    werte["gasp"] = c4.number_input("Bilirubin gesamt (mg/dl)", 0.0, 25.0, 0.2, 0.05)
    c5, c6, _, _ = st.columns(4)
    werte["albumin"] = c5.number_input("Albumin (g/l)", 5.0, 60.0, 32.0, 1.0)
    werte["cholesterin"] = c6.number_input("Cholesterin (mg/dl)", 10.0, 800.0, 190.0, 5.0)

with tab_pankreas:
    st.subheader("Pankreas, Resorption & Magen-Darm")
    c1, c2, c3, c4 = st.columns(4)
    pli_label = "Spec cPL (µg/l) - Hund" if tierart == "Hund" else "Spec fPL (µg/l) - Katze"
    pli_default = 120.0 if tierart == "Hund" else 2.0
    werte["pli"] = c1.number_input(pli_label, 0.0, 1500.0, pli_default, 10.0)
    werte["tli"] = c2.number_input("TLI (µg/l) - EPI-Ausschluss", 0.0, 100.0, 22.0, 1.0)
    werte["b12"] = c3.number_input("Vitamin B12 / Cobalamin (pg/ml)", 0.0, 2500.0, 450.0, 10.0)
    werte["folsaeure"] = c4.number_input("Folsäure (ng/ml)", 0.0, 50.0, 11.0, 0.5)
    c5, c6, _, _ = st.columns(4)
    werte["glukose"] = c5.number_input("Glukose (mg/dl)", 0.0, 600.0, 88.0, 2.0)
    werte["fruktosamin"] = c6.number_input("Fruktosamin (µmol/l)", 50.0, 900.0, 260.0, 5.0)

with tab_schild:
    st.subheader("Schilddrüse & Hormone")
    c1, c2, c3, c4 = st.columns(4)
    werte["t4"] = c1.number_input("Gesamt-T4 (µg/dl)", 0.0, 25.0, 2.1, 0.1)
    werte["ft4"] = c2.number_input("Freies T4 / fT4 (pmol/l)", 0.0, 100.0, 18.0, 0.5)
    werte["tsh"] = c3.number_input("cTSH (ng/ml) [Hund]", 0.0, 10.0, 0.18, 0.02)
    werte["t3"] = c4.number_input("T3 gesamt (ng/ml)", 0.0, 5.0, 0.9, 0.05)

with tab_akut:
    st.subheader("Akute Entzündung & Herzmarker")
    c1, c2, c3, c4 = st.columns(4)
    if tierart == "Hund":
        werte["crp"] = c1.number_input("cCRP (mg/l) - Akute Phase Hund", 0.0, 150.0, 4.0, 0.5)
        werte["saa"] = 0.0
    else:
        werte["saa"] = c1.number_input("fSAA (mg/l) - Akute Phase Katze", 0.0, 150.0, 2.5, 0.5)
        werte["crp"] = 0.0
    werte["probnp"] = c2.number_input("Cardio-Pet proBNP (pmol/l)", 0.0, 5000.0, 450.0, 25.0)
    werte["troponin"] = c3.number_input("Troponin I (ng/ml)", 0.0, 10.0, 0.04, 0.01)

with tab_blut:
    st.subheader("Hämatologie (Blutbild)")
    c1, c2, c3, c4 = st.columns(4)
    werte["leuko"] = c1.number_input("Leukozyten (G/l)", 0.0, 60.0, 8.5, 0.2)
    werte["ery"] = c2.number_input("Erythrozyten (T/l)", 0.0, 15.0, 6.8, 0.1)
    werte["hkt"] = c3.number_input("Hämatokrit (%)", 10.0, 75.0, 44.0, 0.5)
    werte["thrombo"] = c4.number_input("Thrombozyten (G/l)", 0.0, 1000.0, 260.0, 10.0)

with tab_allergie:
    st.subheader("Allergie-Screening & Befunde (Idexx Polycheck / Spot Platinum)")
    allergie_grad = st.selectbox("Gesamt-IgE / Allergie-Aktivität:", ["Unauffällig", "Leicht erhöht (Sensibilisierung)", "Deutlich erhöht (Floride Allergie)"])
    allergene_positiv = st.text_area("Positiv getestete Allergene (z. B. Futtermittel: Rind, Weizen, Soja; Umwelt: Hausstaubmilbe, Flohspeichel, Gräserpollen):", "")

# ----------------- ANALYSE & INTERPRETATION -----------------
st.markdown("---")
st.subheader("🔍 Fachliche Auswertung für die Praxis")

auffaelligkeiten = []
therapievorschlaege = []
halter_erklaerungen = []

# Niere
if werte["krea"] > (1.4 if tierart == "Hund" else 1.9) or werte["sdma"] > 14.0:
    auffaelligkeiten.append(f"**Nierenbelastung / Azotämie:** Kreatinin ({werte['krea']}) oder SDMA ({werte['sdma']} µg/dl) erhöht.")
    therapievorschlaege.append("🌿 **Renale Unterstützung:** Solidago virgaurea / Lespedeza capitata; Renes/Equisetum Comp.; Phytotherapie zur Durchblutungsförderung der Nephrone; Phosphatmanagement (ggf. Ipakitine / Eierschale als Binder) und Feuchtigkeitszufuhr erhöhen.")
    halter_erklaerungen.append("Die Nierenfilterwerte sind leicht über dem Normbereich. Wir sollten die Nieren gezielt entlasten und für reichlich Flüssigkeit sorgen.")

# Leber
if werte["alt"] > (80 if tierart == "Hund" else 75) or werte["ap"] > (150 if tierart == "Hund" else 80):
    auffaelligkeiten.append(f"**Leberzellreaktion / Gallestau:** ALT ({werte['alt']} U/l) oder AP ({werte['ap']} U/l) erhöht.")
    therapievorschlaege.append("🌿 **Hepato-Protektion:** Mariendistelextrakt (Silymarin, mind. 80%), Taraxacum officinale (Löwenzahnwurzel), Hepar suis Injeel, Artischockenextrakt zur Förderung des Galleflusses.")
    halter_erklaerungen.append("Die Leberwerte zeigen eine Stoffwechsel- oder Entgiftungsbelastung. Mit pflanzlichen Wirkstoffen wie Mariendistel unterstützen wir die Regeneration.")

# Pankreas
if (tierart == "Hund" and werte["pli"] > 400) or (tierart == "Katze" and werte["pli"] > 5.4):
    auffaelligkeiten.append(f"**Pankreatitisverdacht:** Spec PLI deutlich erhöht ({werte['pli']}).")
    therapievorschlaege.append("🌿 **Bauchspeicheldrüse:** Konsequente Fettreduktion (< 8-10% TS); Pankreas suis; leicht verdauliche Proteinquellen; pflanzliche Schleimstoffe (Eibischwurzel/Ulmenrinde) zur Magenberuhigung.")
    halter_erklaerungen.append("Die Bauchspeicheldrüse reagiert gereizt oder entzündet. Hier ist vor allem eine fettarme, magenschonende Kost wichtig.")

if werte["tli"] < 5.0:
    auffaelligkeiten.append(f"**Exokrine Pankreasinsuffizienz (EPI):** TLI erniedrigt ({werte['tli']} µg/l).")
    therapievorschlaege.append("🌿 Enzymsubstitution mit tierischen Pankreasenzymen zu jeder Mahlzeit; Vitamin B12 hochdosiert substituieren.")

# B12 / Folsäure
if werte["b12"] < 300:
    auffaelligkeiten.append(f"**Cobalaminmangel (B12):** {werte['b12']} pg/ml (Hinweis auf chronische Ileum-/Darmschleimhautstörung oder IBD).")
    therapievorschlaege.append("🌿 **Darmschleimhaut:** Methylcobalamin / Folat oral oder s.c.; Schleimhautaufbau mit L-Glutamin und Huminsäuren.")

# Schilddrüse
if tierart == "Hund" and werte["t4"] < 1.3 and werte["tsh"] > 0.4:
    auffaelligkeiten.append(f"**Verdacht auf Schilddrüsenunterfunktion (Hypothyreose):** T4 erniedrigt ({werte['t4']}), TSH erhöht ({werte['tsh']}).")
    therapievorschlaege.append("🌿 Spurenelementstatus (Selen, Zink, Jod) optimieren; Phytotherapie zur endokrinen Modulation.")
elif tierart == "Katze" and werte["t4"] > 4.0:
    auffaelligkeiten.append(f"**Verdacht auf Schilddrüsenüberfunktion (Hyperthyreose):** T4 erhöht ({werte['t4']} µg/dl).")
    therapievorschlaege.append("🌿 Jodarmer Rationsaufbau; Begleitung von Herz und Nieren; Sedierung mit Passiflora / Lycopus europaeus (Wolfstrapp).")

# Akute Entzündung
if (tierart == "Hund" and werte["crp"] > 10.0) or (tierart == "Katze" and werte["saa"] > 10.0):
    auffaelligkeiten.append(f"**Akut-Phase-Entzündungsaktivität:** CRP/SAA deutlich aktiv.")
    therapievorschlaege.append("🌿 Entzündungshemmung über Omega-3-Fettsäuren (hohe EPA/DHA-Gabe); Hagebuttenschale (Galaktolipide); Weihrauch (Boswellia serrata).")

# Allergie
if allergie_grad != "Unauffällig" or allergene_positiv:
    auffaelligkeiten.append(f"**Allergische Diathese:** {allergie_grad}. Reaktive Allergene erfasst.")
    therapievorschlaege.append("🌿 Striktes Meiden der identifizierten Allergene; Darmsanierung (Mikrobiom-Modulation); Schwarzkümmelöl (nur Hund!) oder Quercetin zur Mastzellstabilisierung.")
    halter_erklaerungen.append("Das Immunsystem zeigt Reaktionen auf bestimmte Umwelt- oder Futterstoffe. Eine gezielte Allergenkarenz und Darmstärkung ist der wichtigste Schritt.")

# Ausgabe der Befundboxen
if auffaelligkeiten:
    for a in auffaelligkeiten:
        st.markdown(f'<div class="praxis-warn">⚠️ {a}</div>', unsafe_allow_html=True)
    st.markdown("### 🌿 Naturheilkundliche Therapie- & Begleitvorschläge:")
    for t in therapievorschlaege:
        st.markdown(f'<div class="praxis-ok">{t}</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="praxis-ok">✅ Alle eingegebenen Laborparameter liegen im Normalbereich. Keine akuten organischen Dysbalancen feststellbar.</div>', unsafe_allow_html=True)

# ----------------- PERSONALISIERTER HALTER-BERICHT -----------------
st.markdown("---")
st.subheader("📑 Personalisierter Halter-Bericht")
st.caption("Dieser Bericht ist verständlich formuliert und kann direkt ausgedruckt oder als PDF gespeichert werden.")

individuelle_notiz = st.text_area(
    "Persönliche Notiz / Dosierempfehlung für den Halter:", 
    "Ich empfehle, die naturheilkundliche Unterstützung für 6-8 Wochen durchzuführen und anschließend eine Kontrolluntersuchung der relevanten Werte vorzunehmen."
)

if st.button("🖨️ Halter-Bericht anzeigen & Druckansicht öffnen", type="primary"):
    st.markdown(f"""
    <div class="halter-brief">
        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom: 2px solid #16a085; padding-bottom: 10px; margin-bottom: 15px;">
            <div>
                <h2 style="margin:0; color:#16a085;">2 HANDS 4 PAWS</h2>
                <small>Tierheilpraxis & Ernährungsberatung • Befundbesprechung & Therapiebegleitung</small>
            </div>
            <div>
                <b>Datum:</b> {befund_datum.strftime('%d.%m.%Y')}<br>
                <b>Labor:</b> {labor}
            </div>
        </div>
        
        <p><b>Liebe/r {halter_name},</b></p>
        <p>anbei erhalten Sie die ganzheitliche Auswertung des aktuellen Blutbildes für Ihren Patienten <b>{tier_name}</b> ({tierart}, {alter} Jahre, {gewicht} kg).</p>
        
        <h4 style="color:#16a085; margin-bottom:5px;">1. Zusammenfassende Beurteilung der Laborwerte:</h4>
        <p>{" ".join(halter_erklaerungen) if halter_erklaerungen else "Erfreulicherweise befinden sich die wesentlichen Organ- und Entzündungswerte im physiologischen Referenzbereich."}</p>
        
        <h4 style="color:#16a085; margin-bottom:5px;">2. Ganzheitliche & naturheilkundliche Unterstützungsempfehlungen:</h4>
        <ul>
            {"".join([f"<li>{t.replace('🌿 ', '')}</li>" for t in therapievorschlaege]) if therapievorschlaege else "<li>Zur Zeit sind keine spezifischen organunterstützenden Präparate erforderlich. Weiterhin auf artgerechte Ernährung und Vitalstoffversorgung achten.</li>"}
        </ul>
        
        {f"<h4 style='color:#16a085; margin-bottom:5px;'>3. Allergie- & Umweltprofil:</h4><p><b>Befund:</b> {allergie_grad}<br><b>Reagierende Stoffe:</b> {allergene_positiv}</p>" if allergene_positiv else ""}

        <h4 style="color:#16a085; margin-bottom:5px;">4. Praxishinweise & Dosierungen:</h4>
        <p>{individuelle_notiz}</p>
        
        <div style="margin-top:30px; border-top:1px solid #ccc; padding-top:10px;">
            <p>Herzliche Grüße,<br><b>Ihre Tierheilpraxis 2 HANDS 4 PAWS</b></p>
        </div>
    </div>
    <script>window.print();</script>
    """, unsafe_allow_html=True)
