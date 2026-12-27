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
        p_art = c3.selectbox("Tierart", ["Hund", "Katze"])
        labor = c2.selectbox("Labor", ["Enterosan Vet", "Laboklin", "Vetscreen", "Sonstiges"])
        p_gew = c4.number_input("Gewicht (kg)", min_value=0.0, step=0.1)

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
    if f_entero != "Normal": st.info("🔵 Enterokokken: Mangel reduziert die Stimulierung des sIgA.")
    if "Erhöht" in f_clost: st.error("🔴 Clostridien: Fäulnisflora erhöht. Toxinbildung möglich.")
    if f_pilz == "Positiv": st.error("🔴 Hefen/Pilze: Hinweis auf Dysbiose, oft nach AB-Gabe oder bei Immunschwäche.")
    
    # VERDAUUNG
    if v_elast != "Normal (>200)": st.error(f"🔴 Pankreas-Elastase ({v_elast}): Verdacht auf exokrine Pankreasinsuffizienz.")
    if v_rueck: st.warning(f"🟡 Rückstände ({', '.join(v_rueck)}): Malassimilation / Verdauungsschwäche.")
    
    # PARASITEN & KEIME
    if p_giard == "Positiv": st.error("🔴 Giardien: Dünndarmparasiten. Verursachen oft intermittierenden Durchfall.")
    if p_wurm: st.error(f"🔴 Wurmbefall ({', '.join(p_wurm)}): Entwurmung/Therapie dringend empfohlen.")
    if patho: st.error(f"🔴 Pathogene Keime ({', '.join(patho)}): Akutes Infektionsgeschehen möglich.")

    # IMMUN & LEAKY GUT
    if "vermindert" in i_siga.lower(): st.error("🚨 sIgA vermindert: Schleimhautimmunität erschöpft (Leaky Gut Risiko).")
    if e_calp == "Erhöht": st.error("🚨 Calprotectin: Hinweis auf aktive Entzündungsprozesse im Darm.")
    if "erhöht" in l_zonu.lower(): st.error("🚨 Zonulin erhöht: Marker für gesteigerte Durchlässigkeit (Leaky Gut).")

# --- TAB 2: THERAPIE-FAHRPLAN (GERÜST) ---
with tab2:
    st.subheader("🩺 Dynamisches Therapie-Gerüst")
    st.info("Dieses Gerüst basiert auf Ihren Eingaben in Tab 1 und stellt die klinische Priorisierung dar.")

    # PHASE 1: ELIMINATION
    if p_giard == "Positiv" or p_wurm or patho:
        with st.expander("🛡️ PHASE 1: Elimination (Priorität: Hoch)", expanded=True):
            st.markdown("**Fokus:** Bekämpfung von Parasiten und pathogenen Erregern.")
            st.markdown("**Vorschlag:** Gezielte Antibiose/Antiparasitika (Vet), Toxinbinder (Zeolith/Huminsäuren), Schonkost.")
            if p_giard == "Positiv": st.write("- *Spezial:* Giardien-Hygiene beachten, Kohlenhydrate reduzieren.")
    
    # PHASE 2: SCHLEIMHAUTSCHUTZ & ENTZÜNDUNG
    if "erhöht" in l_zonu.lower() or e_calp == "Erhöht" or "vermindert" in i_siga.lower():
        with st.expander("🩹 PHASE 2: Schleimhautschutz & Entzündungshemmung", expanded=True):
            st.markdown("**Fokus:** Abdichtung der Tight Junctions, Reduktion von Mukosa-Entzündungen.")
            st.markdown("**Vorschlag:** L-Glutamin, Ulmenrinde, Omega-3-Fettsäuren, Lecithin, Mykotherapie (z.B. Hericium).")
            if "vermindert" in i_siga.lower(): st.write("- *Zusatz:* Immunmodulation (z.B. Colostrum, Enterokokken).")

    # PHASE 3: MILIEU & VERDAUUNG
    if ph != 6.5 or v_rueck or v_elast != "Normal (>200)":
        with st.expander("🧪 PHASE 3: Milieu-Optimierung & Verdauungshilfe", expanded=True):
            st.markdown("**Fokus:** Korrektur des pH-Wertes, Unterstützung der Enzymleistung.")
            st.markdown("**Vorschlag:** Pankreasenzyme (bei Bedarf), Bitterstoffe, Apfelpektin, Ansäuerung (bei hohem pH).")
            if ph > 7.0: st.write("- *Maßnahme:* Reduktion der Proteinzufuhr, Milchsäurebakterien fördern.")

    # PHASE 4: MIKROBIOM-AUFBAU (REPOPULIERUNG)
    if f_lakto != "Normal" or f_bifido != "Normal" or f_clost != "Normal":
        with st.expander("🦠 PHASE 4: Mikrobiom-Aufbau (Symbioselenkung)", expanded=True):
            st.markdown("**Fokus:** Ansiedlung erwünschter Bakterienstämme, Verdrängung der Fäulnisflora.")
            st.markdown("**Vorschlag:** Probiotika (Laktobazillen, Bifidos), Präbiotika (FOS/GOS), Inulin (Vorsicht bei Blähungen).")

    st.divider()
    st.subheader("📝 Therapeutische Anmerkungen (Intern)")
    intern_notes = st.text_area("Hier können Sie eigene Notizen zum Fall speichern...", height=150)
    
    if st.button("💾 Analyse & Notizen für diesen Fall vormerken"):
        st.success("Analyse wurde lokal für die Sitzung zwischengespeichert.")
