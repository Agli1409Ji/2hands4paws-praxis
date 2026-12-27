import streamlit as st

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labordolmetscher", layout="wide")

st.title("🔬 Kotlabor-Dolmetscher (Mikrobiom & Analyse)")
st.markdown("Detaillierte Auswertung von Enterosan, Laboklin und Vetscreen Befunden.")

# --- 1. PATIENTENDATEN ---
with st.container(border=True):
    st.subheader("📋 Patientendaten")
    c1, c2, c3, c4 = st.columns(4)
    p_name = c1.text_input("Tiername", placeholder="z.B. Luna")
    h_name = c2.text_input("Haltername")
    p_art = c3.selectbox("Tierart", ["Hund", "Katze"])
    p_sex = c4.selectbox("Geschlecht", ["Weiblich", "Weiblich (kastriert)", "Männlich", "Männlich (kastriert)"])
    
    c1, c2, c3 = st.columns(3)
    p_alter = c1.text_input("Alter (z.B. 4 Jahre)")
    labor = c2.selectbox("Durchführendes Labor", ["Enterosan Vet", "Laboklin", "Vetscreen", "Sonstiges"])
    datum = c3.date_input("Untersuchungsdatum")

st.divider()

# --- 2. BEFUND-EINGABE & DOLMETSCHER ---

# Gruppe A: Obligates Mikrobiom
with st.expander("🦠 Darmmikrobiom (Obligate Flora)", expanded=True):
    st.write("**Aerobe Flora & Anaerobe Schlüsselkeime**")
    col1, col2, col3 = st.columns(3)
    
    ph_wert = col1.number_input("pH-Wert (Stuhl)", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
    if ph_wert > 7.0: st.warning("⚠️ **pH-Wert zu hoch:** Hinweis auf Proteinüberschuss, mangelnde Ansäuerung oder Dysbiose (Fäulnisflora).")
    if ph_wert < 5.5: st.warning("⚠️ **pH-Wert zu niedrig:** Hinweis auf Kohlenhydrat-Gärungsprozesse.")

    lakto = col2.selectbox("Lactobacillus spp.", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"])
    if "vermindert" in lakto.lower(): st.info("ℹ️ **Laktobazillen:** Wichtig für das saure Milieu. Mangel begünstigt Fehlbesiedlungen.")

    bifido = col3.selectbox("Bifidobacterium spp.", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"])
    
    enterok = col1.selectbox("Enterococcus spp.", ["Normal", "Erhöht", "Vermindert"])
    if enterok == "Vermindert": st.info("ℹ️ **Enterokokken:** Wichtig für die lokale Immunmodulation (sIgA-Stimulation).")
    
    ecoli = col2.selectbox("E. coli (physiologisch)", ["Normal", "Erhöht", "Vermindert"])
    clost = col3.selectbox("Clostridium spp. (Gasbildner)", ["Normal", "Erhöht", "Stark erhöht"])
    if "erhöht" in clost.lower(): st.warning("⚠️ **Clostridien:** Hinweis auf proteolytische Fäulnisprozesse oder mangelnde Proteinverdauung.")

# Gruppe B: Schleimhaut & Immunsystem (ENTEROSAN Spezial)
with st.expander("🧪 Schleimhautimmunität & Entzündungsparameter"):
    c1, c2, c3 = st.columns(3)
    
    siga = c1.selectbox("sekretorisches IgA (sIgA)", ["Normal", "Erhöht", "Stark erhöht", "Vermindert", "Stark vermindert"])
    if "vermindert" in siga.lower(): st.error("🚨 **sIgA Mangel:** Schleimhautimmunität erschöpft. Hohes Risiko für Infekte & Allergien.")
    if "erhöht" in siga.lower(): st.info("ℹ️ **sIgA Erhöht:** Aktive Auseinandersetzung des Immunsystems mit Erregern.")

    zonulin = c2.selectbox("Zonulin (Leaky Gut Marker)", ["Normal", "Erhöht", "Stark erhöht"])
    if "erhöht" in zonulin.lower(): st.error("🚨 **Zonulin Erhöht:** Verdacht auf 'Leaky Gut' (gesteigerte Durchlässigkeit der Darmbarriere).")

    calpro = c3.selectbox("Calprotectin / EPX", ["Normal", "Erhöht"])
    if calpro == "Erhöht": st.error("🚨 **Calprotectin:** Hinweis auf aktives, entzündliches Geschehen in der Mukosa.")

    a1a = c1.selectbox("Alpha-1-Antitrypsin", ["Normal", "Erhöht"])
    if a1a == "Erhöht": st.warning("⚠️ **Alpha-1-Antitrypsin:** Proteinverlust in das Darmlumen (Entzündung/Permeabilität).")

# Gruppe C: Verdauungsleistung
with st.expander("🥩 Verdauungsrückstände (Malassimilation)"):
    st.write("Rückstände im Stuhl geben Hinweise auf Pankreas oder Galle:")
    c1, c2, c3, c4 = st.columns(4)
    fett = c1.selectbox("Fett", ["Normal", "Erhöht"])
    prot = c2.selectbox("Protein", ["Normal", "Erhöht"])
    stae = c3.selectbox("Stärke", ["Normal", "Erhöht"])
    zuck = c4.selectbox("Zucker", ["Normal", "Erhöht"])
    
    pank = st.selectbox("Pankreas-Elastase", ["Normal (>200)", "Grenzwertig (100-200)", "Mangel (<100)"])
    if pank == "Mangel (<100)": st.error("🚨 **EPI:** Verdacht auf Exokrine Pankreasinsuffizienz.")

# Gruppe D: Pathogene & Parasiten
with st.expander("🚫 Pathogene Keime & Parasiten"):
    col1, col2 = st.columns(2)
    patho = col1.multiselect("Pathogene Erreger (Bakteriologie)", 
                            ["Salmonellen", "Campylobacter", "Yersinien", "Clostridium perfringens (Enterotoxin)", "Clostridium difficile (Toxin A/B)"])
    if patho: st.error(f"🚨 **ACHTUNG:** Nachweis von pathogenen Erregern: {', '.join(patho)}")
    
    para = col2.multiselect("Parasitologie / Einzeller", 
                           ["Giardien", "Kokzidien", "Kryptosporidien", "Wurmeier (Spulwurm)", "Wurmeier (Hakenwurm)", "Peitschenwürmer"])

# --- 3. ZUSAMMENFASSUNG & SPEICHERN ---
st.divider()
st.subheader("📝 Zusammenfassende Beurteilung")
beurteilung = st.text_area("Klinische Interpretation des Befundes für den Halter:")

if st.button("💾 Analyse lokal zwischenspeichern", use_container_width=True):
    # Hier könnte man die Daten in den st.session_state legen, damit Modul 8 darauf zugreifen kann
    st.session_state.letzter_befund = {
        "tier": p_name,
        "ph": ph_wert,
        "siga": siga,
        "zonulin": zonulin,
        "beurteilung": beurteilung
    }
    st.success(f"Analyse für {p_name} wurde für den Therapieplaner vorgemerkt!")
