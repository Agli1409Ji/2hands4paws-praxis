import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung & Mikrobiom",
    page_icon="🦠",
    layout="wide"
)

# ----------------- STYLING & DRUCK-FIX -----------------
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; font-weight: bold; }
    
    .praxis-card {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 30px;
        color: #2c3e50;
    }

    /* FIX FÜR DRUCKANSICHT (Bild 2) */
    @media print {
        /* Verberge alles außer dem Inhalt der Praxis-Card */
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .stTabs [role="tablist"], .no-print, button, .stButton, 
        .instruction-text, .print-button-container {
            display: none !important;
        }
        .main .block-container {
            padding: 0 !important;
            margin: 0 !important;
        }
        .praxis-card {
            border: none !important;
            padding: 0 !important;
            box-shadow: none !important;
        }
        /* Unterdrückt URL-Einblendungen vom Browser */
        a[href]:after { content: none !important; }
    }
</style>
""", unsafe_allow_html=True)

# ----------------- DATENBANK FUNKTIONEN (Mittel) -----------------
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid / Trinkmoor", "Phase": "Phase 1: Reinigung", "Dosierung": "1 TL pro 10kg LG", "Info": "Bindet Toxine"},
        {"Name": "Flohsamenschalen", "Phase": "Phase 1: Reinigung", "Dosierung": "1/2 TL (gequollen)", "Info": "Darmreinigung"},
        {"Name": "L-Glutamin", "Phase": "Phase 2: Schleimhaut", "Dosierung": "500mg pro 10kg LG", "Info": "Energie für Enterozyten"},
        {"Name": "Slippery Elm (Ulmenrinde)", "Phase": "Phase 2: Schleimhaut", "Dosierung": "Nach Packungsangabe", "Info": "Schleimhautschutz"},
        {"Name": "Bactisel / Symbiopet", "Phase": "Phase 3: Aufbau", "Dosierung": "1 Messlöffel tgl.", "Info": "Probiotikum"},
        {"Name": "Hagebuttenpulver", "Phase": "Phase 3: Aufbau", "Dosierung": "1 Prise", "Info": "Präbiotikum & Vit C"}
    ])

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=100)
    st.title("🐾 Patienten")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_art = st.selectbox("Tierart", ["Hund", "Katze"])
    p_gewicht = st.number_input("Gewicht (kg)", 0.1, 100.0, 28.0)
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    with st.expander("Mittel verwalten"):
        edit_name = st.text_input("Neues Mittel Name")
        edit_phase = st.selectbox("Phase", ["Phase 1: Reinigung", "Phase 2: Schleimhaut", "Phase 3: Aufbau"])
        edit_dose = st.text_input("Dosierungsempfehlung")
        if st.button("Hinzufügen"):
            new_row = {"Name": edit_name, "Phase": edit_phase, "Dosierung": edit_dose, "Info": ""}
            st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, pd.DataFrame([new_row])], ignore_index=True)
        
        st.write("Aktuelle Liste:")
        st.dataframe(st.session_state.mittel_db[["Name", "Phase"]], hide_index=True)
        if st.button("Datenbank leeren (Reset)"):
             del st.session_state.mittel_db
             st.rerun()

# ----------------- HAUPTBEREICH -----------------
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><div class="sub-header">Befund-Dolmetscher & Darmsanierung (Enterosan-Standard)</div></div>', unsafe_allow_html=True)

tabs = st.tabs(["📊 Befundeingabe (Enterosan)", "📝 Sanierungsplan", "🖨️ Druckansicht"])

with tabs[0]:
    st.info("Geben Sie hier die Werte laut Enterosan-Laborbericht ein.")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Basismikrobiom & pH**")
        ph_wert = st.number_input("pH-Wert", 5.0, 9.0, 6.5)
        coli = st.selectbox("E. coli", ["Normal", "Erhöht", "Vermindert"])
        enterok = st.selectbox("Enterococcus spp.", ["Normal", "Erhöht", "Vermindert"])
        lacto = st.selectbox("Milchsäurebakterien (Lacto/Bifido)", ["Normal", "Vermindert"])
        
        st.markdown("**Pathogene & Fäulnis**")
        clost = st.checkbox("Clostridium perfringens (Erhöht)")
        haem_coli = st.checkbox("Hämolysierende E. coli")
        histamin = st.checkbox("Histaminbildner nachgewiesen")
        
    with col2:
        st.markdown("**Entzündungs- & Leaky Gut Marker**")
        zonulin = st.selectbox("Zonulin (Leaky Gut)", ["Normal", "Erhöht", "Stark Erhöht"])
        siga = st.selectbox("sekretorisches IgA (Darmimmunität)", ["Normal", "Vermindert", "Erhöht"])
        elastase = st.selectbox("Pankreas-Elastase 1 (Hund)", ["Normal (>200)", "Grenzwertig", "Mangel (<100)"])
        gallen = st.selectbox("Gallensäuren", ["Normal", "Erhöht (Verlust)"])
        heliko = st.checkbox("Helicobacter pylori nachgewiesen")

with tabs[1]:
    st.subheader("Schrittweise Therapieplanung")
    
    # Automatische Empfehlung basierend auf Befund
    reinigungs_mittel = st.multiselect("Phase 1: Reinigung & Toxinbindung", 
                                       st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 1: Reinigung']['Name'].tolist())
    
    schleimhaut_mittel = st.multiselect("Phase 2: Schleimhautaufbau", 
                                        st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 2: Schleimhaut']['Name'].tolist())
    
    aufbau_mittel = st.multiselect("Phase 3: Mikrobiom-Aufbau", 
                                   st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 3: Aufbau']['Name'].tolist())

with tabs[2]:
    st.markdown('<div class="instruction-text">💡 <b>Anleitung:</b> Klicken Sie rechts auf die drei Punkte oder Strg+P, um das Dokument als PDF zu speichern.</div>', unsafe_allow_html=True)
    
    # DAS DRUCKDOKUMENT
    st.markdown(f"""
    <div class="praxis-card">
        <div style="text-align: center;">
            <img src="https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png" width="100">
            <h1 style="margin:0; color:#16a085;">2 HANDS 4 PAWS</h1>
            <p>Tierheilpraxis & Ernährungsberatung<br>Ganzheitliche Darmgesundheit</p>
        </div>
        <hr>
        <div style="display: flex; justify-content: space-between;">
            <div><strong>Patient:</strong> {p_name} ({p_art})<br><strong>Gewicht:</strong> {p_gewicht} kg</div>
            <div style="text-align: right;"><strong>Datum:</strong> {pd.to_datetime('today').strftime('%d.%m.%Y')}</div>
        </div>
        <h3 class="section-title">1. Zusammenfassung der Kotbefunde</h3>
        <ul>
            <li><strong>pH-Wert:</strong> {ph_wert} (Zielbereich Hund: 5.5 - 6.5)</li>
            <li><strong>Dysbiose-Status:</strong> {"Auffällig" if (coli != "Normal" or clost or histamin) else "Unauffällig"}</li>
            {"<li><strong>Leaky Gut:</strong> Zonulin ist erhöht - Hinweis auf gestörte Darmbarriere.</li>" if zonulin != "Normal" else ""}
            {"<li><strong>Immunsystem:</strong> sIgA vermindert - lokale Abwehrschwäche.</li>" if siga == "Vermindert" else ""}
            {"<li><strong>Bauchspeicheldrüse:</strong> Elastase-Mangel festgestellt.</li>" if elastase != "Normal" else ""}
        </ul>
        
        <h3 class="section-title">2. Ihr individueller Sanierungsplan</h3>
        <p>Wir bauen die Darmflora in drei aufeinanderfolgenden Schritten auf:</p>
        
        <h4>Phase 1: Entlastung & Reinigung</h4>
        <p><i>Ziel: Bindung von Stoffwechselgiften und Vorbereitung des Milieus.</i></p>
        {"".join([f"• {m}<br>" for m in reinigungs_mittel]) if reinigungs_mittel else "Keine Mittel gewählt."}
        
        <h4>Phase 2: Schleimhautregeneration</h4>
        <p><i>Ziel: Abdichtung der Darmbarriere (Schluss der Tight Junctions).</i></p>
        {"".join([f"• {m}<br>" for m in schleimhaut_mittel]) if schleimhaut_mittel else "Keine Mittel gewählt."}
        
        <h4>Phase 3: Mikrobiom-Aufbau</h4>
        <p><i>Ziel: Ansiedlung erwünschter Bakterienstämme.</i></p>
        {"".join([f"• {m}<br>" for m in aufbau_mittel]) if aufbau_mittel else "Keine Mittel gewählt."}
        
        <br><br>
        <p style="font-size: 0.8rem; color: gray;">Hinweis: Diese Auswertung ersetzt keine tierärztliche Diagnose. Bei Verschlechterung des Allgemeinbefindens bitte Rücksprache halten.</p>
    </div>
    """, unsafe_allow_html=True)
