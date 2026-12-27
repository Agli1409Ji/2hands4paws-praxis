import streamlit as st

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labordolmetscher Pro", layout="wide")

st.title("🔬 Experten-Kotdolmetscher & Therapie-Manager")

# --- TAB-STRUKTUR ---
tab1, tab2 = st.tabs(["📊 Befund-Analyse (Eingabe)", "🩺 Therapeutisches Fahrplan-Gerüst"])

# --- TAB 1: BEFUND-ANALYSE ---
with tab1:
    with st.container(border=True):
        st.subheader("📋 Patienten-Stammdaten")
        c1, c2, c3, c4 = st.columns(4)
        p_name = c1.text_input("Tiername")
        h_name = c2.text_input("Tierhalter Name") # Neu hinzugefügt
        p_art = c3.selectbox("Tierart", ["Hund", "Katze"])
        labor = c4.selectbox("Labor", ["Enterosan Vet", "Laboklin", "Vetscreen", "Sonstiges"])
        
        c1, c2, c3, c4 = st.columns(4)
        p_alter = c1.text_input("Alter")
        p_gew = c2.number_input("Gewicht (kg)", min_value=0.0, step=0.1)
        datum = c3.date_input("Befund-Datum")

    st.divider()
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        with st.expander("🧫 Kotflora & pH-Wert", expanded=True):
            ph = st.number_input("pH-Wert", value=6.5, step=0.1)
            f_lakto = st.selectbox("Laktobazillen", ["Normal", "Vermindert", "Stark vermindert"])
            f_bifido = st.selectbox("Bifidobakterien", ["Normal", "Vermindert"])
            f_entero = st.selectbox("Enterokokken", ["Normal", "Vermindert"])
            f_ecoli = st.selectbox("E. coli (physiologisch)", ["Normal", "Erhöht", "Vermindert"])
            f_clost = st.selectbox("Clostridien (Gasbildner)", ["Normal", "Erhöht", "Stark erhöht"])
            f_hista = st.selectbox("Histaminbildner", ["Normal", "Erhöht"])
            f_pilz = st.selectbox("Hefen/Pilze", ["Negativ", "Positiv"])

        with st.expander("🥩 Verdauungsleistung"):
            v_elast = st.selectbox("Pankreas-Elastase 1", ["Normal (>200)", "Grenzwertig (100-200)", "Mangel (<100)"])
            v_rueck = st.multiselect("Rückstände", ["Fett", "Eiweiß", "Stärke", "Zucker"])
            v_galle = st.selectbox("Gallensäuren", ["Normal", "Erhöht (Verlustsyndrom)"])

        with st.expander("🧬 Pathogene Keime (Enteritiserreger)"):
            patho = st.multiselect("Positive Befunde (Keime)", 
                ["Salmonellen/Shigellen", "Yersinien", "Campylobacter", "C. difficile Toxine", "C. perfringens Enterotoxin", "Felines Coronavirus"])

    with col_b:
        with st.expander("🪱 Parasitologie", expanded=True):
            p_giard = st.selectbox("Giardien (Ag)", ["Negativ", "Positiv"])
            p_wurm = st.multiselect("Wurmbefund", ["Spulwürmer", "Hakenwürmer", "Peitschenwürmer", "Bandwürmer", "Lungenwürmer"])
            p_krypto = st.selectbox("Cryptosporidien", ["Negativ", "Positiv"])
            p_tritri = st.selectbox("Tritrichomonas foetus", ["Negativ", "Positiv"])

        with st.expander("🛡️ Immunität & Entzündung"):
            i_siga = st.selectbox("sIgA (sekretorisches IgA)", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"])
            e_calp = st.selectbox("Calprotectin / EPX", ["Normal", "Erhöht"])
            e_lyso = st.selectbox("Lysozym", ["Normal", "Erhöht"])
            e_pmn = st.selectbox("PMN-Elastase", ["Normal", "Erhöht"])

        with st.expander("🧱 Leaky Gut Marker"):
            l_zonu = st.selectbox("Zonulin", ["Normal", "Erhöht", "Stark erhöht"])
            l_alpha = st.selectbox("Alpha-1-Antitrypsin", ["Normal", "Erhöht"])

    st.subheader("💡 Klinische Interpretation")
    
    # pH-WERT
    if ph > 7.0: st.error(f"🔴 pH-Wert ({ph}): Alkalisch. Verdacht auf Eiweißfäulnis & Ammoniakbelastung.")
    elif ph < 5.8: st.warning(f"🟡 pH-Wert ({ph}): Sauer. Verdacht auf Kohlenhydrat-Gärungsprozesse.")
    
    # MIKROBIOM
    if f_lakto != "Normal": st.info("🔵 Laktobazillen: Mangel schwächt die Barrierefunktion und Milieuansäuerung.")
    if f_bifido != "Normal": st.info("🔵 Bifidobakterien: Mangel reduziert die Produktion kurzkettiger Fettsäuren (Butyrat) zur Kolonzyten-Versorgung.") # Neu hinzugefügt
    if f_entero != "Normal": st.info("🔵 Enterokokken: Mangel reduziert die Stimulierung des sIgA.")
    if "Erhöht" in f_clost: st.error("🔴 Clostridien: Fäulnisflora erhöht. Toxinbildung möglich.")
    if f_pilz == "Positiv": st.error("🔴 Hefen/Pilze: Hinweis auf Dysbiose, oft nach AB-Gabe oder bei Immunschwäche.")
    
    # VERDAUUNG
    if v_elast != "Normal (>200)": st.error(f"🔴 Pankreas-Elastase ({v_elast}): Verdacht auf exokrine Pankreasinsuffizienz.")
    if v_rueck: st.warning(f"🟡 Rückstände ({', '.join(v_rueck)}): Malassimilation / Verdauungsschwäche.")
    
    # IMMUN & DARM
    if "vermindert" in i_siga.lower(): st.error("🚨 sIgA vermindert: Erschöpfung der Schleimhautimmunität (hohe Infektanfälligkeit).")
    if "erhöht" in l_zonu.lower(): st.error("🚨 Zonulin erhöht: Starker Hinweis auf gestörte Darmbarriere (Leaky Gut).")
    if "erhöht" in l_alpha.lower(): st.warning("⚠️ Alpha-1-Antitrypsin erhöht: Hinweis auf Entzündungen oder Proteinverlust.")

# --- TAB 2: THERAPIE-GERÜST ---
with tab2:
    st.subheader("🩺 Strategisches Therapie-Gerüst")
    st.info("Dieses Gerüst passt sich automatisch den Befunden aus Tab 1 an.")

    # Phase 1: Erregerbekämpfung
    if p_giard == "Positiv" or p_wurm or patho:
        with st.expander("📍 PHASE 1: Erregerbekämpfung & Hygiene", expanded=True):
            st.markdown("**Fokus:** Beseitigung von Parasiten und pathogenen Keimen.")
            st.write("- **Therapeutika:** Gezielte Antiparastika oder Kräuter (z.B. Kokosöl, Wermut), ggf. Schonkost.")
            st.write("- **Hygiene:** Liegeplätze heiß waschen, Näpfe abkochen.")

    # Phase 2: Schleimhautschutz & Entzündungshemmung
    if "Erhöht" in [e_calp, l_zonu, l_alpha] or i_siga != "Normal":
        with st.expander("📍 PHASE 2: Schleimhautschutz & Barriere"):
            st.markdown("**Fokus:** Beruhigung der Mukosa, Leaky Gut Management.")
            st.write("- **Therapeutika:** Ulmenrinde, L-Glutamin, Zeolith/Huminsäuren (Toxinbindung).")
            st.write("- **Ziel:** Entzündungswerte senken, Barriere schließen.")

    # Phase 3: Milieu-Optimierung (pH-Wert)
    if ph > 7.0 or ph < 5.8:
        with st.expander("📍 PHASE 3: Milieu-Regulierung"):
            st.markdown("**Fokus:** pH-Wert Korrektur für physiologische Flora.")
            st.write("- **Bei alkalischem pH:** Reduktion von tierischem Protein, Einsatz von Laktulose oder Apfelpektin.")
            st.write("- **Bei saurem pH:** Überprüfung der Kohlenhydrat-Verdaulichkeit.")

    # Phase 4: Mikrobiom-Aufbau (Symbiose)
    with st.expander("📍 PHASE 4: Mikrobiom-Restaurierung (Symbiose-Lenkung)"):
        st.markdown("**Fokus:** Ansiedlung der Zielkeime (Laktos, Bifidos, Enterokokken).")
        st.write("- **Therapeutika:** Probiotika (z.B. Enterococcus faecium) & Präbiotika (Inulin, FOS).")
        st.write("- **Hinweis:** Erst sinnvoll, wenn Milieu (Ph3) und Schleimhaut (Ph2) stabil sind.")

    st.divider()
    therapeutin_notes = st.text_area("🗒️ Eigene Anmerkungen für den Darmaufbau-Plan", placeholder="Hier können Sie Details notieren, die später in den Halter-Plan fließen...")
