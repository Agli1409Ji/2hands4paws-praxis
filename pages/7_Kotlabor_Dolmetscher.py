import streamlit as st

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labordolmetscher Pro", layout="wide")

st.title("🔬 Experten-Kotdolmetscher & Therapie-Logik")

# --- TAB-STRUKTUR ---
tab1, tab2 = st.tabs(["📊 Befund-Analyse (Eingabe)", "🩺 Therapeutischer Fahrplan (Logik)"])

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
            f_clost = st.selectbox("Clostridien (Gasbildner)", ["Normal", "Erhöht", "Stark erhöht"])
            f_hista = st.selectbox("Histaminbildner", ["Normal", "Erhöht"])
            f_pilz = st.selectbox("Hefen/Pilze", ["Negativ", "Positiv"])

        with st.expander("🥩 Verdauungsleistung"):
            v_elast = st.selectbox("Pankreas-Elastase 1", ["Normal (>200)", "Grenzwertig (100-200)", "Mangel (<100)"])
            v_rueck = st.multiselect("Rückstände", ["Fett", "Eiweiß", "Stärke", "Zucker"])
            v_galle = st.selectbox("Gallensäuren", ["Normal", "Erhöht (Verlustsyndrom)"])

        with st.expander("🧬 Pathogene Keime (Enteritiserreger)"):
            patho = st.multiselect("Positive Befunde", 
                ["Salmonellen/Shigellen", "Yersinien", "Campylobacter", "C. difficile Toxine", "C. perfringens Enterotoxin", "Felines Coronavirus"])

    with col_b:
        with st.expander("🪱 Parasitologie", expanded=True):
            p_giard = st.selectbox("Giardien (Ag)", ["Negativ", "Positiv"])
            p_wurm = st.multiselect("Wurmbefund", ["Spulwürmer", "Hakenwürmer", "Peitschenwürmer", "Bandwürmer", "Lungenwürmer"])
            p_krypto = st.selectbox("Cryptosporidien", ["Negativ", "Positiv"])
            p_tritri = st.selectbox("Tritrichomonas foetus", ["Negativ", "Positiv"])

        with st.expander("🛡️ Immunität & Entzündung"):
            i_siga = st.selectbox("sIgA (sekretorisches IgA)", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"])
            e_calp = st.selectbox("Calprotectin", ["Normal", "Erhöht"])
            e_lyso = st.selectbox("Lysozym", ["Normal", "Erhöht"])
            e_pmn = st.selectbox("PMN-Elastase", ["Normal", "Erhöht"])

        with st.expander("🧱 Leaky Gut Marker"):
            l_zonu = st.selectbox("Zonulin", ["Normal", "Erhöht", "Stark erhöht"])
            l_alpha = st.selectbox("Alpha-1-Antitrypsin", ["Normal", "Erhöht"])

    st.subheader("💡 Klinische Interpretation der Befunde")
    
    # pH-WERT
    if ph > 7.0: st.error(f"🔴 pH-Wert ({ph}): Milieu zu alkalisch. Ammoniakbelastung, Eiweißfäulnis, begünstigt Clostridien.")
    elif ph < 5.8: st.warning(f"🟡 pH-Wert ({ph}): Milieu zu sauer. Verdacht auf Kohlenhydrat-Gärungsprozesse.")
    
    # MIKROBIOM
    if f_lakto != "Normal": st.info("🔵 Laktobazillen: Mangel schwächt die Barrierefunktion und Milieuansäuerung.")
    if f_entero != "Normal": st.info("🔵 Enterokokken: Wichtige Modulatoren für das lokale Immunsystem (sIgA).")
    if f_clost != "Normal": st.error("🔴 Clostridien: Erhöhung weist auf proteolytische Dysbiose (Fäulnis) hin.")
    
    # IMMUN & DARM
    if "vermindert" in i_siga.lower(): st.error("🚨 sIgA vermindert: Erschöpfung der Schleimhautimmunität (hohe Infektanfälligkeit).")
    if "erhöht" in l_zonu.lower(): st.error("🚨 Zonulin erhöht: Starker Hinweis auf gestörte Tight Junctions (Leaky Gut).")
    if p_giard == "Positiv" or p_wurm: st.error("🚨 Parasitenbefall: Primäre Ursache für Entzündungen und Dysbiosen.")

# --- TAB 2: THERAPEUTISCHER FAHRPLAN (LOGIK) ---
with tab2:
    st.subheader("🛠️ Dynamisches Therapie-Gerüst")
    st.info("Dieses Gerüst passt sich automatisch Ihren Eingaben aus der Befund-Analyse an.")

    # 1. PHASE: ERREGER-ELIMINATION
    if p_giard == "Positiv" or p_wurm or patho:
        with st.container(border=True):
            st.markdown("### 1️⃣ Phase 1: Erreger-Elimination")
            st.write("**Fokus:** Beseitigung von Parasiten / pathogenen Keimen.")
            st.write("*Vorschlag:* Gezielte Antibiose/Antiparasitika ODER naturheilkundlich (z.B. Kräuterbuttermilch, Kokosöl, Artemisia, kolloidales Silber).")
            st.warning("⚠️ Erst nach dieser Phase ist ein nachhaltiger Mikrobiom-Aufbau sinnvoll.")
    
    # 2. PHASE: SCHLEIMHAUTSCHUTZ & ENTZÜNDUNGSHEMMUNG
    if "erhöht" in l_zonu.lower() or e_calp == "Erhöht" or "vermindert" in i_siga.lower():
        with st.container(border=True):
            st.markdown("### 2️⃣ Phase 2: Schleimhautschutz & Entzündungshemmung")
            st.write("**Fokus:** Leaky Gut schließen, Mukosaschicht regenerieren.")
            st.write("*Vorschlag:* Ulmenrinde (Slippery Elm), L-Glutamin, Huminsäuren (z.B. Sobamin), Lecithin, Omega-3-Fettsäuren.")

    # 3. PHASE: DARMMILIEU & VERDAUUNG
    if ph > 7.0 or v_rueck or v_elast != "Normal (>200)":
        with st.container(border=True):
            st.markdown("### 3️⃣ Phase 3: Milieu-Optimierung & Verdauung")
            st.write("**Fokus:** pH-Wert korrigieren, enzymatische Unterstützung.")
            st.write("*Vorschlag:* Apfelpektin, Zellulose, Pankreasenzyme (bei Bedarf), Mariendistel (Galleunterstützung).")

    # 4. PHASE: MIKROBIOM-REHABILITATION
    if f_lakto != "Normal" or f_bifido != "Normal":
        with st.container(border=True):
            st.markdown("### 4️⃣ Phase 4: Mikrobiom-Aufbau (Symbioselenkung)")
            st.write("**Fokus:** Ansiedlung erwünschter Keime.")
            st.write("*Vorschlag:* Probiotika (Laktobazillen, Bifidobakterien, Enterokokken), Präbiotika (Inulin, FOS).")

    st.divider()
    
    # PERSÖNLICHE ANMERKUNGEN FÜR DIE THERAPEUTIN
    st.subheader("📝 Meine therapeutischen Anmerkungen")
    therapeutin_notiz = st.text_area("Hier können Sie Notizen speichern, die für Ihre spätere Strategie wichtig sind:", 
                                     height=200, 
                                     placeholder="Z.B.: Start mit 2 Wochen Ulmenrinde, dann erst Giardien-Nachkontrolle...")

    if st.button("Anmerkungen für diese Session merken"):
        st.success("Notizen wurden temporär für diese Sitzung zwischengespeichert.")
