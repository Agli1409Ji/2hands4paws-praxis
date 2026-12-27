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
        h_name = c2.text_input("Tierhalter Name")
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
    
    # 1. pH-Wert & Flora
    if ph > 7.0: st.error(f"🔴 pH-Wert ({ph}): Alkalisch. Verdacht auf Eiweißfäulnis & Ammoniakbelastung (Leberbelastung).")
    elif ph < 5.8: st.warning(f"🟡 pH-Wert ({ph}): Sauer. Verdacht auf Kohlenhydrat-Gärungsprozesse.")
    
    if f_lakto != "Normal": st.info("🔵 Laktobazillen vermindert: Mangel schwächt die Kolonisationsresistenz und Ansäuerung.")
    if f_bifido != "Normal": st.info("🔵 Bifidobakterien vermindert: Reduzierte Butyrat-Produktion (Energie für Darmzellen).")
    if f_entero != "Normal": st.info("🔵 Enterokokken vermindert: Reduzierte Immunstimulation des sIgA.")
    
    if f_ecoli == "Erhöht": st.error("🔴 E. coli erhöht: Hinweis auf Dysbiose oder Belastung mit fäulnisaktiven Keimen.")
    elif f_ecoli == "Vermindert": st.info("🔵 E. coli vermindert: Schwächung der physiologischen Flora & Barriere.")
    
    if "Erhöht" in f_clost: st.error("🔴 Clostridien erhöht: Fäulnisflora. Toxinbildung & Gasbildung belasten den Organismus.")
    if f_hista == "Erhöht": st.warning("🟡 Histaminbildner erhöht: Risiko für Pseudoallergien und Histamin-Unverträglichkeit.")
    if f_pilz == "Positiv": st.error("🔴 Hefen/Pilze: Hinweis auf starkes Ungleichgewicht, oft nach AB-Gabe.")

    # 2. Verdauung
    if v_elast != "Normal (>200)": st.error(f"🔴 Pankreas-Elastase ({v_elast}): Verdacht auf exokrine Pankreasinsuffizienz.")
    if v_rueck: st.warning(f"🟡 Verdauungsrückstände ({', '.join(v_rueck)}): Malassimilation / ungenügende Aufspaltung.")
    if v_galle == "Erhöht (Verlustsyndrom)": st.error("🔴 Gallensäuren erhöht: Chologene Diarrhö durch Gallensäure-Verlustsyndrom.")

    # 3. Pathogene Keime
    for p in patho:
        st.error(f"🔴 {p}: Pathogener Keim nachgewiesen. Entzündliche Reaktion & Ansteckungsgefahr!")

    # 4. Parasitologie
    if p_giard == "Positiv": st.error("🔴 Giardien positiv: Einzellerbefall. Beeinträchtigt Nährstoffaufnahme & Fettverdauung.")
    if p_wurm: st.error(f"🔴 Wurmbefall ({', '.join(p_wurm)}): Parasitärer Reiz der Schleimhaut, Immunaktivierung.")
    if p_krypto == "Positiv": st.error("🔴 Cryptosporidien positiv: Einzeller. Hartnäckiger Durchfallerreger.")
    if p_tritri == "Positiv": st.error("🔴 Tritrichomonas foetus: Spezifischer Einzeller (Dickdarm-Symptomatik).")

    # 5. Immunität & Entzündung
    if "vermindert" in i_siga.lower(): st.error("🚨 sIgA vermindert: Erschöpfung der Schleimhautimmunität (Leaky-Gut Risiko).")
    elif i_siga == "Erhöht": st.info("🟡 sIgA erhöht: Aktive immunologische Auseinandersetzung (Infekt/Parasiten).")
    
    if e_calp == "Erhöht": st.error("🔴 Calprotectin erhöht: Aktive Entzündung in der Darmwand (IBD/CIE Verdacht).")
    if e_lyso == "Erhöht": st.error("🔴 Lysozym erhöht: Hinweis auf akutes Entzündungsgeschehen / Immunzellumsatz.")
    if e_pmn == "Erhöht": st.error("🔴 PMN-Elastase erhöht: Akuter Entzündungsmarker (Infektionsgeschehen).")
    
    if "erhöht" in l_zonu.lower(): st.error("🚨 Zonulin erhöht: Marker für 'Leaky Gut' (gesteigerte Permeabilität).")
    if l_alpha == "Erhöht": st.error("🔴 Alpha-1-Antitrypsin erhöht: Verlust von Serumproteinen in das Darmlumen.")

# --- TAB 2: THERAPIE-GERÜST ---
with tab2:
    st.subheader("🩺 Strategisches Therapie-Gerüst")
    st.info("Dieses Gerüst passt sich automatisch den Befunden aus Tab 1 an.")

    # Logik-Check für die Phasen
    has_parasiten = p_giard == "Positiv" or p_wurm or p_krypto == "Positiv" or p_tritri == "Positiv"
    has_patho = len(patho) > 0
    has_inflammation = e_calp == "Erhöht" or e_lyso == "Erhöht" or e_pmn == "Erhöht"
    has_leakygut = "erhöht" in l_zonu.lower() or l_alpha == "Erhöht"
    has_dysbiose = ph > 7.0 or f_lakto != "Normal" or "Erhöht" in f_clost

    # PHASE 1: Erregerbekämpfung
    if has_parasiten or has_patho:
        with st.expander("🚩 PHASE 1: Erreger- & Parasiten-Elimination", expanded=True):
            st.markdown("**Fokus:** Bekämpfung von Giardien, Würmern oder pathogenen Keimen.")
            st.write("**Vorschläge:** Gezielte Antibiose/Antiparasitika (Vet) ODER pflanzliche Alternativen (z.B. Kokosöl, Kräuterbuttermilch, spezielle Kräutermischungen).")
            st.warning("Erst nach Abschluss dieser Phase ist ein stabiler Aufbau sinnvoll!")

    # PHASE 2: Schleimhautschutz & Entzündungshemmung
    if has_inflammation or has_leakygut or has_parasiten:
        with st.expander("🛡️ PHASE 2: Schleimhaut-Management & Barriereschutz", expanded=True):
            st.markdown("**Fokus:** Entzündung lindern, Tight Junctions schließen, Muzinschicht stärken.")
            st.write("**Vorschläge:** Ulmenrinde (Slippery Elm), L-Glutamin, Zeolith/Bentonit (Toxinbindung), Omega-3-Fettsäuren.")

    # PHASE 3: Milieu-Optimierung
    if has_dysbiose:
        with st.expander("🧪 PHASE 3: Milieu-Anpassung & pH-Wert Regulation", expanded=True):
            st.markdown("**Fokus:** Ansäuerung des Milieus, Rückdrängung von Fäulnisflora.")
            st.write("**Vorschläge:** Präbiotika (FOS/GOS), Apfelpektin, saure Milieu-Regulatoren, Proteinreduktion in der Fütterung.")

    # PHASE 4: Mikrobiom-Aufbau (Probiotika)
    with st.expander("🦠 PHASE 4: Aktiver Mikrobiom-Aufbau (Re-Popolisierung)", expanded=True):
        st.markdown("**Fokus:** Ansiedlung erwünschter Keime (Laktobazillen, Bifidos, Enterokokken).")
        st.write("**Vorschläge:** Multistamm-Probiotika, gezielte Einzelsubstrate je nach Mangel im Befund.")

    st.divider()
    st.subheader("📝 Eigene therapeutische Anmerkungen")
    therapeut_notes = st.text_area("Hier können Sie individuelle Notizen zum Fall speichern...", height=150)
# --- DATENÜBERGABE AN MODUL 8 (Ganz am Ende der Datei einfügen) ---
st.divider()
if st.button("✅ BEFUND FÜR THERAPIEPLAN ÜBERNEHMEN", use_container_width=True):
    st.session_state['last_analysis'] = {
        "p_name": p_name,
        "h_name": h_name,
        "p_art": p_art,
        "p_gew": p_gew,
        "datum": str(datum),
        "labor": labor,
        "befunde": {
            "ph": ph,
            "giardien": p_giard,
            "wuermer": p_wurm,
            "siga": i_siga,
            "zonulin": l_zonu,
            "patho": patho,
            "clostridien": f_clost,
            "lakto": f_lakto,
            "bifido": f_bifido,
            "entero": f_entero,
            "elastase": v_elast
        },
        "therapeut_notizen": therapeut_notes
    }
    st.success(f"Daten für {p_name} wurden zwischengespeichert! Sie können nun zu Modul 8 wechseln.")
