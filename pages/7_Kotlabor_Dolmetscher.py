import streamlit as st

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labordolmetscher Pro", layout="wide")

st.title("🔬 Experten-Kotdolmetscher & Therapieplaner")
st.markdown("Kombinierte Analyse für Enterosan Vet, Laboklin und Vetscreen Befunde.")

# --- 1. VOLLSTÄNDIGES PATIENTENPROFIL (wie im Labordolmetscher) ---
with st.container(border=True):
    st.subheader("📋 Patienten-Stammdaten")
    c1, c2, c3, c4 = st.columns(4)
    p_name = c1.text_input("Tiername")
    h_name = c2.text_input("Haltername")
    p_art = c3.selectbox("Tierart", ["Hund", "Katze"])
    p_sex = c4.selectbox("Geschlecht", ["Weiblich", "Weiblich (kastr.)", "Männlich", "Männlich (kastr.)"])
    
    c1, c2, c3, c4 = st.columns(4)
    p_alter = c1.text_input("Alter")
    p_gew = c2.number_input("Gewicht (kg)", min_value=0.0, step=0.1)
    labor = c3.selectbox("Labor-Quelle", ["Enterosan Vet", "Laboklin", "Vetscreen", "Sonstiges/Fremdbefund"])
    datum = c4.date_input("Befund-Datum")

st.divider()

# --- 2. BEFUND-ERFASSUNG (Struktur nach Enterosan-Antrag) ---
st.subheader("📊 Befund-Parameter")
col_a, col_b = st.columns(2)

with col_a:
    with st.expander("🧫 Kotflora (Mikrobiom) & pH", expanded=True):
        ph_wert = st.number_input("pH-Wert", value=6.5, step=0.1, help="Hund normal: 6.0-6.8 | Katze normal: 6.0-7.0")
        f_lakto = st.selectbox("Laktobazillen", ["Normal", "Vermindert", "Stark vermindert"])
        f_bifido = st.selectbox("Bifidobakterien", ["Normal", "Vermindert"])
        f_entero = st.selectbox("Enterokokken", ["Normal", "Vermindert", "Stark vermindert"])
        f_ecoli = st.selectbox("E. coli (physiologisch)", ["Normal", "Erhöht", "Vermindert"])
        f_clost = st.selectbox("Clostridien (Gasbildner)", ["Normal", "Erhöht", "Stark erhöht"])
        f_pilze = st.selectbox("Pilze/Hefen", ["Negativ", "Positiv"])
        f_hista = st.selectbox("Histaminbildner", ["Normal", "Erhöht"])

    with st.expander("🥩 Verdauungsparameter & Malassimilation"):
        v_rueck = st.multiselect("Rückstände", ["Fett im Stuhl", "Eiweiß im Stuhl", "Stärke im Stuhl", "Zucker (red. Substanz)"])
        v_elast = st.selectbox("Pankreas-Elastase 1 (Hund)", ["Normal (>200)", "Grenzwertig (100-200)", "Mangel (<100)"])
        v_galle = st.selectbox("Gallensäuren", ["Normal", "Erhöht (Verlustsyndrom)"])

    with st.expander("🧬 Enteritiserreger (PCR/Antigen)"):
        st.info("Spezifische Erreger laut Laboklin/Enterosan")
        erreger = st.multiselect("Befund positiv für:", 
            ["Salmonellen/Shigellen", "Yersinia spp.", "Campylobacter spp.", "Clostridioides difficile Toxine", "Clostridium perfringens Enterotoxin", "Felines Coronavirus (PCR)"])

with col_b:
    with st.expander("🪱 Parasitologie", expanded=True):
        st.write("**Parasiten & Einzeller**")
        p_wurm = st.multiselect("Wurmbefund", ["Spulwürmer", "Hakenwürmer", "Peitschenwürmer", "Bandwürmer", "Lungenwürmer"])
        p_giard = st.selectbox("Giardia duodenalis", ["Negativ", "Positiv"])
        p_krypto = st.selectbox("Cryptosporidien", ["Negativ", "Positiv"])
        p_tritri = st.selectbox("Tritrichomonas foetus", ["Negativ", "Positiv"])

    with st.expander("🛡️ Lokale Immunität & Entzündung"):
        i_siga = st.selectbox("sekretorisches IgA (sIgA)", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"])
        e_calpro = st.selectbox("Calprotectin / EPX", ["Normal", "Erhöht"])
        e_pmn = st.selectbox("PMN-Elastase", ["Normal", "Erhöht"])
        e_lyso = st.selectbox("Lysozym", ["Normal", "Erhöht"])

    with st.expander("🧱 Leaky Gut / Barriere"):
        l_zonulin = st.selectbox("Zonulin", ["Normal", "Erhöht", "Stark erhöht"])
        l_alpha = st.selectbox("Alpha-1-Antitrypsin", ["Normal", "Erhöht"])

st.divider()

# --- 3. KLINISCHE INTERPRETATION & LOGIK ---
st.subheader("💡 Klinische Auswertung")

tips = []
prio_1_parasiten = False
prio_2_leaky = False

# Logik-Prüfung
if p_giard == "Positiv" or p_wurm or p_krypto == "Positiv":
    prio_1_parasiten = True
    tips.append("🚨 **PRIORITÄT 1:** Akuter Parasitenbefall festgestellt. Erstbehandlung der Erreger zwingend erforderlich vor vollem Mikrobiom-Aufbau.")

if "Erhöht" in [l_zonulin, l_alpha]:
    prio_2_leaky = True
    tips.append("🧱 **Leaky Gut Verdacht:** Barrierestörung nachgewiesen. Schleimhautschutz (z.B. Ulmenrinde, Huminstoffe) priorisieren.")

if ph_wert > 7.0:
    tips.append("🧪 **pH-Wert alkalisch:** Verdacht auf Proteinüberschuss oder Fäulnisflora. Ggf. Proteinzufuhr prüfen.")

if f_lakto != "Normal" or f_bifido != "Normal":
    tips.append("🦠 **Dysbiose:** Mangel an Ansäuerungsflora. Milieuregulation erforderlich.")

if i_siga == "Stark vermindert":
    tips.append("🛡️ **Immunerschöpfung:** sIgA Mangel weist auf chronische Überlastung der Darmschleimhaut hin.")

for tip in tips:
    st.write(tip)

st.divider()

# --- 4. ZUSAMMENFASSENDE BEURTEILUNG & THERAPIEGERÜST ---
st.subheader("📋 Zusammenfassende Beurteilung & Therapie-Fahrplan")

# Dynamisches Gerüst basierend auf Befund
st.write("### Empfohlener Phasenplan (Vorschlag)")

if prio_1_parasiten:
    st.info("**Phase 1: Erregerbekämpfung & Milieu**\n- Gezielte Therapie gegen Parasiten\n- Parallel: Huminstoffe zur Toxinbindung\n- Schonkost")
    st.info("**Phase 2: Schleimhaut & Barriere**\n- Fokus auf Leaky Gut (Zonulin-Korrektur)\n- sIgA Stimulation")
else:
    st.info("**Phase 1: Milieuregulation & Barriere**\n- pH-Wert Korrektur\n- Schleimhautschutz")

st.info("**Phase 3: Mikrobiom-Aufbau (Re-Popolierung)**\n- Gabe von Pro- und Präbiotika nach Befund")

# --- 5. THERAPEUTEN-NOTIZEN ---
st.divider()
therapeuten_notiz = st.text_area("🗒️ Eigene Anmerkungen zum Darmaufbau-Plan", 
    placeholder="Hier können Sie individuelle Dosierungen, Zeitpläne (z.B. 4 Wochen Ulmenrinde, danach Symbiopet) oder Rückfragen an den Halter notieren...",
    height=200)

if st.button("📄 Auswertung für Druckansicht aufbereiten"):
    st.success("Befund wurde für die Druckansicht generiert (Funktion in Arbeit).")
