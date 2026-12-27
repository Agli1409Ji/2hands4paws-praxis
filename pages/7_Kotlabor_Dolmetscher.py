import streamlit as st

# --- Hilfsfunktion für Farbanzeige ---
def status_box(label, status):
    colors = {
        "Normal": "#d4edda", "Negativ": "#d4edda", # Grün
        "Erhöht": "#fff3cd", "Grenzwertig (100-200)": "#fff3cd", # Gelb
        "Stark erhöht": "#f8d7da", "Positiv": "#f8d7da", "Mangel (<100)": "#f8d7da", "Stark vermindert": "#f8d7da", # Rot
        "Vermindert": "#cce5ff" # Blau
    }
    color = colors.get(status, "#f8f9fa")
    st.markdown(f"""<div style="background-color:{color}; padding:8px; border-radius:5px; border:1px solid #ddd; margin-bottom:5px; color:#333; font-weight:bold;">{label}: {status}</div>""", unsafe_allow_html=True)

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Labordolmetscher Pro", layout="wide")
st.title("🔬 Experten-Kotdolmetscher & Therapieplaner")

tab1, tab2 = st.tabs(["📊 Befund-Analyse", "📋 Beurteilung & Therapieplan"])

# --- TAB 1: BEFUNDE ---
with tab1:
    with st.container(border=True):
        st.subheader("📋 Patienten-Stammdaten")
        c1, c2, c3, c4 = st.columns(4)
        p_name = c1.text_input("Tiername")
        h_name = c2.text_input("Haltername")
        p_art = c3.selectbox("Tierart", ["Hund", "Katze"])
        labor = c4.selectbox("Labor-Quelle", ["Enterosan Vet", "Laboklin", "Vetscreen", "Sonstige"])

    col_a, col_b = st.columns(2)

    with col_a:
        with st.expander("🧫 Kotflora & pH", expanded=True):
            ph_wert = st.number_input("pH-Wert", value=6.5, step=0.1, help="Hund: 6.0-6.8 | Katze: 6.0-7.0. Erhöht = Fäulnisflora/Proteinüberschuss.")
            f_lakto = st.selectbox("Laktobazillen", ["Normal", "Vermindert", "Stark vermindert"], help="Produzieren Milchsäure zur Ansäuerung und Erregerabwehr.")
            status_box("Status Laktobazillen", f_lakto)
            
            f_clost = st.selectbox("Clostridien (Gasbildner)", ["Normal", "Erhöht", "Stark erhöht"], help="Erhöht deutet auf proteolytische Dysbiose (Fäulnis) hin.")
            status_box("Status Clostridien", f_clost)

        with st.expander("🥩 Verdauungsparameter"):
            v_elast = st.selectbox("Pankreas-Elastase 1 (Hund)", ["Normal (>200)", "Grenzwertig (100-200)", "Mangel (<100)"], help="Marker für die exokrine Pankreasleistung.")
            status_box("Pankreasleistung", v_elast)
            v_rueck = st.multiselect("Rückstände", ["Fett im Stuhl", "Eiweiß im Stuhl", "Stärke im Stuhl"], help="Erhöhte Werte zeigen ungenügende Aufspaltung der Nahrung.")

    with col_b:
        with st.expander("🪱 Parasitologie", expanded=True):
            p_giard = st.selectbox("Giardia duodenalis", ["Negativ", "Positiv"], help="Einzeller, verursachen oft intermittierenden Durchfall.")
            status_box("Giardien", p_giard)
            p_wurm = st.multiselect("Wurmbefund", ["Spulwürmer", "Hakenwürmer", "Peitschenwürmer", "Bandwürmer"])
            if p_wurm: status_box("Wurmbefall", "Positiv")

        with st.expander("🧱 Leaky Gut / Barriere"):
            l_zonulin = st.selectbox("Zonulin", ["Normal", "Erhöht", "Stark erhöht"], help="Marker für die Öffnung der Tight Junctions (Darmdurchlässigkeit).")
            status_box("Zonulin-Status", l_zonulin)
            i_siga = st.selectbox("sekretorisches IgA (sIgA)", ["Normal", "Erhöht", "Vermindert", "Stark vermindert"], help="Marker für die lokale Schleimhautimmunität.")
            status_box("sIgA Immunstatus", i_siga)

# --- TAB 2: THERAPIEPLAN ---
with tab2:
    st.subheader("📝 Zusammenfassende Beurteilung")
    
    # Dynamische Logik für die Beurteilung
    beurteilung = ""
    if p_giard == "Positiv" or p_wurm:
        beurteilung += "🚨 AKUTER PARASITENBEFALL: Vorrangige Behandlung der Parasiten erforderlich.\n"
    if "Erhöht" in l_zonulin or "Stark erhöht" in l_zonulin:
        beurteilung += "🧱 LEAKY GUT SYNDROM: Darmschleimhaut ist durchlässig. Fokus auf Mukosaschutz.\n"
    if f_lakto != "Normal" or f_clost != "Normal":
        beurteilung += "🦠 DYSBIOSE: Mikrobiom ist im Ungleichgewicht.\n"
    
    st.text_area("Klinische Zusammenfassung", value=beurteilung, height=150)

    st.subheader("🏗️ Therapie-Fahrplan (Phasen)")
    
    # Phasen-Gerüst je nach Befund
    if p_giard == "Positiv":
        st.markdown("### 1️⃣ Phase 1: Erregerbekämpfung & Hygiene")
        st.write("- Spezifische Behandlung (z.B. nach Rücksprache Arzt/THP)\n- Kohlenhydratarme Fütterung\n- Dampfreinigen der Liegeplätze")
        st.markdown("### 2️⃣ Phase 2: Mukosaschutz & Milieu")
        st.write("- Ulmenrinde oder Huminsäuren\n- Enterococcus faecium zur Milieustabilisierung")
    else:
        st.markdown("### 1️⃣ Phase 1: Mukosaschutz & Entzündungshemmung")
        st.write("- Flohsamenschalen oder Huminsäuren\n- L-Glutamin (bei Leaky Gut)")
        st.markdown("### 2️⃣ Phase 2: Probiotischer Aufbau")
        st.write("- Laktobazillen & Bifidobakterien")

    st.divider()
    anmerkungen_plan = st.text_area("📓 Eigene Anmerkungen zum Darmaufbau-Plan", placeholder="Hier können Sie individuelle Notizen für den Halter oder sich selbst eintragen...")

    if st.button("🖨️ Plan für Druckansicht vorbereiten"):
        st.info("Nutzen Sie die Druckfunktion Ihres Browsers (Strg+P), um diesen Tab als PDF zu speichern.")
