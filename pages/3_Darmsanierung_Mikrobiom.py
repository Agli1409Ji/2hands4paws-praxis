import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- SEITENKONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Darmsanierung", page_icon="🦠", layout="wide")

# --- CSS FÜR SAUBEREN DRUCK (KEIN SCHWARZER CODE-BLOCK) ---
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; }
    
    /* DRUCK-EINSTELLUNGEN */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .no-print, button, .stTabs [role="tablist"], [data-testid="stDecoration"],
        .stAlert, .stButton {
            display: none !important;
        }
        .main .block-container { padding: 0 !important; margin: 0 !important; }
        
        /* Erzwinge weißen Hintergrund und schwarzen Text für den Druck */
        body, .stApp {
            background-color: white !important;
            color: black !important;
        }
        
        /* Verhindere schwarze Boxen */
        div, p, span, li {
            background-color: transparent !important;
            color: black !important;
        }
        
        .print-container {
            display: block !important;
            width: 100%;
            font-family: Arial, sans-serif !important;
        }
        h1, h2, h3, h4 { color: #16a085 !important; margin-top: 15px !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK INITIALISIERUNG ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid", "Phase": "Phase 1: Reinigung", "Dosis": "1 TL/10kg", "Info": "Toxinbindung"},
        {"Name": "Ulmenrinde", "Phase": "Phase 2: Schleimhaut", "Dosis": "5ml Sirup", "Info": "Schutzfilm"},
        {"Name": "SymbioPet", "Phase": "Phase 3: Aufbau", "Dosis": "1 ML", "Info": "Probiotikum"}
    ])

# --- SIDEBAR: PATIENT & DB-MANAGEMENT ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patientenverwaltung")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter", "Familie Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    p_labor = st.text_input("Labor", "Enterosan / Laboklin")
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    
    # Hinzufügen
    with st.expander("Neues Mittel"):
        with st.form("add_form", clear_on_submit=True):
            n_name = st.text_input("Name")
            n_phase = st.selectbox("Phase", ["Phase 1: Reinigung", "Phase 2: Schleimhaut", "Phase 3: Aufbau"])
            n_dos = st.text_input("Dosis")
            n_info = st.text_input("Kurz-Info")
            if st.form_submit_button("Speichern"):
                new_entry = pd.DataFrame([{"Name": n_name, "Phase": n_phase, "Dosis": n_dos, "Info": n_info}])
                st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, new_entry], ignore_index=True)
                st.rerun()

    # Löschen
    with st.expander("Mittel löschen"):
        delete_name = st.selectbox("Mittel auswählen zum Löschen", st.session_state.mittel_db["Name"].tolist())
        if st.button("Löschen"):
            st.session_state.mittel_db = st.session_state.mittel_db[st.session_state.mittel_db["Name"] != delete_name]
            st.rerun()

# --- HAUPTBEREICH: BEFUNDE ---
st.markdown('<div class="no-print"><h1 class="main-header">2 HANDS 4 PAWS</h1><p>Ganzheitliche Darmsanierung</p></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Befunde eingeben", "📄 Druckansicht Plan"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🧬 Mikrobiom & Milieu")
        ph = st.number_input("pH-Wert", 5.0, 9.0, 6.5, help="Soll Hund: 6.0-6.5, Katze: 6.0-6.8")
        ecoli = st.selectbox("E. coli", ["normal", "vermehrt", "vermindert"])
        entero = st.selectbox("Enterokokken", ["normal", "vermindert", "vermehrt"])
        lacto = st.selectbox("Laktobazillen / Bifidos", ["normal", "vermindert"])
        clost = st.selectbox("Clostridien", ["normal", "vermehrt"])
        dysbiose_index = st.number_input("Dysbiose-Index (falls vorhanden)", 0.0, 15.0, 0.0, help="Typisch Laboklin: > 1.5 ist auffällig")
        histamin = st.checkbox("Histaminbildner nachweisbar")
        pilze = st.checkbox("Pilze/Hefen nachweisbar")

    with col2:
        st.subheader("🔍 Darmbarriere & Organe")
        zonulin = st.checkbox("Zonulin erhöht", help="Leaky Gut Marker")
        siga = st.selectbox("sIgA (sekretorisches IgA)", ["normal", "vermindert (Abwehr)", "erhöht (Entzündung)"], help="Marker für die lokale Schleimhautimmunität")
        calpro = st.checkbox("Calprotectin erhöht", help="Marker für Darmentzündungen")
        pankreas = st.selectbox("Pankreas-Elastase 1", ["normal", "vermindert"])
        galle = st.checkbox("Gallensäuren erhöht", help="Gallensäurenverlustsyndrom?")
        rückstände = st.multiselect("Verdauungsrückstände", ["Fett", "Eiweiß", "Stärke", "Seifen"])
        para = st.text_input("Parasitologie", "negativ")

    st.subheader("📝 Therapeuten-Anmerkung")
    anmerkung = st.text_area("Individuelle Ergänzungen zum Befund", "Keine weiteren Anmerkungen.")

    st.subheader("💊 Therapie-Auswahl")
    p1_wahl = st.multiselect("Phase 1: Reinigung", st.session_state.mittel_db[st.session_state.mittel_db["Phase"] == "Phase 1: Reinigung"]["Name"].tolist())
    p2_wahl = st.multiselect("Phase 2: Schleimhaut", st.session_state.mittel_db[st.session_state.mittel_db["Phase"] == "Phase 2: Schleimhaut"]["Name"].tolist())
    p3_wahl = st.multiselect("Phase 3: Aufbau", st.session_state.mittel_db[st.session_state.mittel_db["Phase"] == "Phase 3: Aufbau"]["Name"].tolist())

with tab2:
    # BERICHT GENERIEREN (Wir schreiben direkt in Streamlit statt eine Variable zu nutzen)
    st.markdown(f"""
    # 2 HANDS 4 PAWS
    **Tierheilpraxis & Ernährungsberatung | Ganzheitliche Darmgesundheit**
    ---
    **Datum:** {date.today().strftime('%d.%m.%Y')} | **Patient:** {p_name} ({p_typ}) | **Halter:** {p_halter}
    
    ### 1. Zusammenfassung der Kotbefunde
    Basierend auf den Laborergebnissen ({p_labor}) ergibt sich folgendes Bild:
    
    *   **Darmmilieu:** Der pH-Wert liegt bei {ph}. Status E. coli: {ecoli}.
    *   **Mikrobiom:** Laktobazillen/Bifidos sind {lacto}. Clostridien sind {clost}.
    *   **Darmbarriere:** Zonulin ist {'erhöht (Leaky Gut Hinweis)' if zonulin else 'im Normalbereich'}. Das sIgA ist {siga}.
    *   **Organfunktion:** Bauchspeicheldrüse (Elastase) ist {pankreas}. Gallensäuren sind {'erhöht' if galle else 'normal'}.
    *   **Verdauung:** {'Rückstände von ' + ', '.join(rückstände) if rückstände else 'Keine Rückstände (Fett/Eiweiß/Stärke) nachweisbar'}.
    *   **Parasitologie:** {para}.
    
    **Zusätzliche Anmerkung:**  
    {anmerkung}
    
    ### 2. Ihr individueller 3-Phasen-Sanierungsplan
    Wir bauen die Darmflora schrittweise auf:
    """)

    # PHASE 1
    st.markdown("#### Phase 1: Entlastung & Reinigung")
    st.markdown("*Ziel: Bindung von Stoffwechselgiften und Vorbereitung des Milieus.*")
    if p1_wahl:
        for m in p1_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db["Name"] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — {row['Info']}")
    else: st.markdown("Keine Mittel gewählt.")

    # PHASE 2
    st.markdown("#### Phase 2: Schleimhautregeneration")
    st.markdown("*Ziel: Abdichtung der Darmbarriere und Entzündungshemmung.*")
    if p2_wahl:
        for m in p2_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db["Name"] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — {row['Info']}")
    else: st.markdown("Keine Mittel gewählt.")

    # PHASE 3
    st.markdown("#### Phase 3: Mikrobiom-Aufbau")
    st.markdown("*Ziel: Gezielte Ansiedlung erwünschter Bakterienstämme.*")
    if p3_wahl:
        for m in p3_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db["Name"] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — {row['Info']}")
    else: st.markdown("Keine Mittel gewählt.")

    st.markdown("---")
    st.markdown("*Hinweis: Diese Auswertung basiert auf den Laborbefunden und ersetzt bei akuten Beschwerden nicht den Gang zum Tierarzt.*")

    # DRUCK BUTTON
    if st.button("Plan jetzt drucken / Als PDF speichern"):
        components.html("<script>window.print();</script>", height=0)
