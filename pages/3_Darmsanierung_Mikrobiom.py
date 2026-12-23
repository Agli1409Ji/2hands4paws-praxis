import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung", 
    page_icon="🦠", 
    layout="wide"
)

# --- CSS FÜR DESIGN UND DRUCKSTEUERUNG ---
st.markdown("""
<style>
    /* Bildschirm-Styling */
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
    
    /* DRUCKSTEUERUNG: Alles außer dem Bericht ausblenden */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .no-print, .stButton, button, .stTabs [role="tablist"], 
        [data-testid="stDecoration"], .instruction-text {
            display: none !important;
        }
        .main .block-container {
            padding: 0 !important;
            margin: 0 !important;
        }
        .print-container {
            display: block !important;
            font-family: Arial, sans-serif;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK INITIALISIERUNG ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid / Trinkmoor", "Phase": "Phase 1: Reinigung", "Dosis": "1 TL pro 10kg", "Info": "Bindet Toxine & beruhigt die Schleimhaut"},
        {"Name": "Slippery Elm (Ulmenrinde)", "Phase": "Phase 2: Schleimhaut", "Dosis": "5ml Sirup", "Info": "Schutzfilm für die Darmwand"},
        {"Name": "L-Glutamin", "Phase": "Phase 2: Schleimhaut", "Dosis": "1 Messerspitze", "Info": "Nährstoff für die Darmzellen"},
        {"Name": "SymbioPet", "Phase": "Phase 3: Aufbau", "Dosis": "1 ML tgl.", "Info": "Probiotische Bakterienkulturen"}
    ])

# --- SIDEBAR: PATIENT & DB ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patientendaten")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter", "Familie Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    with st.expander("Mittel hinzufügen"):
        n_name = st.text_input("Name")
        n_phase = st.selectbox("Phase", ["Phase 1: Reinigung", "Phase 2: Schleimhaut", "Phase 3: Aufbau"])
        n_dos = st.text_input("Dosis")
        n_info = st.text_area("Wirkung")
        if st.button("Hinzufügen"):
            st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, pd.DataFrame([{"Name": n_name, "Phase": n_phase, "Dosis": n_dos, "Info": n_info}])], ignore_index=True)

# --- HAUPTBEREICH ---
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><p>Ganzheitliches Darmsanierungs-System</p></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Kotbefunde eingeben", "📄 Sanierungsplan drucken"])

with tab1:
    st.markdown("### 🧬 Analyse der Kotparameter (Enterosan Standard)")
    c1, c2 = st.columns(2)
    
    with c1:
        st.write("**Mikrobiom & Milieu**")
        ph = st.slider("pH-Wert", 5.0, 9.0, 6.5, help="Soll: 6.0 - 6.5. Erhöht deutet auf Fäulnisflora hin.")
        ecoli = st.selectbox("E. coli", ["Normal", "Erhöht", "Vermindert"], help="Leitkeim der Flora.")
        lacto = st.selectbox("Laktobazillen / Bifidos", ["Normal", "Vermindert"], help="Schutzflora. Wichtig für das Immunsystem.")
        clost = st.selectbox("Clostridien", ["Normal", "Erhöht (Gasbildner)"], help="Können Blähungen verursachen.")
        histamin = st.checkbox("Histaminbildner nachweisbar", help="Kann allergische Symptome verstärken.")
        pilze = st.checkbox("Hefen/Pilze (Candida) nachweisbar")

    with c2:
        st.write("**Darmbarriere & Organe**")
        zonulin = st.checkbox("Zonulin erhöht", help="Marker für Leaky Gut (durchlässiger Darm).")
        siga = st.selectbox("sekretorisches IgA (sIgA)", ["Normal", "Vermindert (Abwehrschwäche)", "Erhöht (Entzündung)"])
        elastase = st.selectbox("Pankreas-Elastase 1", ["Normal", "Vermindert (Insuffizienz)"], help="Prüft die Funktion der Bauchspeicheldrüse.")
        galle = st.checkbox("Gallensäuren erhöht", help="Hinweis auf Resorptionsstörung.")
        rückstände = st.multiselect("Verdauungsrückstände", ["Stärke", "Fett", "Muskelfasern"], help="Deutet auf unzureichende Verdauung hin.")
    
    st.divider()
    st.subheader("📝 Individuelle Therapieanmerkungen")
    therapeut_text = st.text_area("Anmerkungen für den Halter (z.B. Fütterungshinweise, nächste Kontrolle)", "Bitte auf ausreichend Trinkwasser achten.")

    st.divider()
    st.subheader("💊 Auswahl der Präparate")
    p1_mittel = st.multiselect("Mittel für Phase 1 (Reinigung)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == "Phase 1: Reinigung"]['Name'])
    p2_mittel = st.multiselect("Mittel für Phase 2 (Schleimhaut)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == "Phase 2: Schleimhaut"]['Name'])
    p3_mittel = st.multiselect("Mittel für Phase 3 (Aufbau)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == "Phase 3: Aufbau"]['Name'])

with tab2:
    # Button nur am Bildschirm sichtbar
    st.markdown('<div class="no-print">', unsafe_allow_html=True)
    if st.button("🖨️ Jetzt drucken / Als PDF speichern"):
        components.html("<script>window.print();</script>", height=0)
    st.info("Hinweis: In der Druckvorschau werden Navigation und Buttons automatisch ausgeblendet.")
    st.markdown('</div>', unsafe_allow_html=True)

    # --- DER BERICHT (MARKDOWN FÜR SAUBEREN DRUCK) ---
    st.markdown(f"""
# 2 HANDS 4 PAWS
**Tierheilpraxis & Ernährungsberatung**  
*Ganzheitliche Darmgesundheit*

---
**Datum:** {date.today().strftime('%d.%m.%Y')}  
**Patient:** {p_name} ({p_typ})  
**Halter:** {p_halter}
---

### 1. Zusammenfassung der Kotbefunde
Hier sind die wichtigsten Ergebnisse der Laboruntersuchung zusammengefasst:

*   **Darmmilieu:** Der pH-Wert liegt bei {ph}. (Ziel: 6.0 - 6.5).
*   **Flora-Status:** Die schützende Flora (Laktobazillen) ist {lacto.lower()}. E. coli Keime sind {ecoli.lower()}.
*   **Entzündungsmarker:** {"Zonulin ist erhöht, was auf eine Durchlässigkeit der Darmwand (Leaky Gut) hindeutet." if zonulin else "Die Darmbarriere ist aktuell stabil."}
*   **Abwehr:** Das sIgA ist {siga.lower()}.
*   **Verdauung:** {"Befund der Bauchspeicheldrüse: " + elastase if elastase != "Normal" else "Die enzymatische Verdauung ist unauffällig."}

**Therapeuten-Anmerkung:**  
{therapeut_text}

### 2. Ihr individueller 3-Phasen-Sanierungsplan
Wir bauen die Darmflora schrittweise auf, um das Immunsystem nachhaltig zu stärken.

#### Phase 1: Entlastung & Reinigung
*Ziel: Bindung von Stoffwechselgiften und Vorbereitung des Milieus.*
""")
    if p1_mittel:
        for m in p1_mittel:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"- **{m}**: {row['Dosis']} ({row['Info']})")
    else: st.markdown("_Keine Mittel für Phase 1 gewählt._")

    st.markdown("#### Phase 2: Schleimhautregeneration")
    st.markdown("*Ziel: Abdichtung der Darmbarriere und Entzündungshemmung.*")
    if p2_mittel:
        for m in p2_mittel:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"- **{m}**: {row['Dosis']} ({row['Info']})")
    else: st.markdown("_Keine Mittel für Phase 2 gewählt._")

    st.markdown("#### Phase 3: Mikrobiom-Aufbau")
    st.markdown("*Ziel: Gezielte Ansiedlung erwünschter Bakterienstämme.*")
    if p3_mittel:
        for m in p3_mittel:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"- **{m}**: {row['Dosis']} ({row['Info']})")
    else: st.markdown("_Keine Mittel für Phase 3 gewählt._")

    st.markdown("""
---
*Hinweis: Diese Auswertung basiert auf den vorliegenden Befunden. Sie ersetzt bei akuten Beschwerden nicht den Gang zum Tierarzt.*
""")
