import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- SEITENKONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Darmsanierung", page_icon="🦠", layout="wide")

# --- CSS FÜR DRUCK (FIX: WEISSES PAPIER ERZWINGEN) ---
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; }
    
    @media print {
        /* Fix für leere/schwarze Seiten: Hintergrund weiß, Text schwarz */
        body, .main, .block-container, .stApp {
            background-color: white !important;
            color: black !important;
        }
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .no-print, button, .stTabs [role="tablist"], [data-testid="stDecoration"], 
        .stAlert, .stInfo {
            display: none !important;
        }
        .main .block-container { padding: 0 !important; margin: 0 !important; }
        .print-container {
            display: block !important;
            width: 100%;
            font-family: Arial, sans-serif !important;
            line-height: 1.5;
        }
        h1, h2, h3 { color: #16a085 !important; }
        a { text-decoration: none; color: black; }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK LOGIK (MIT LÖSCHFUNKTION) ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid", "Phase": "Phase 1: Reinigung", "Dosis": "1 TL / 10kg", "Wirkung": "Toxinbindung & Entzündungshemmung"},
        {"Name": "Slippery Elm", "Phase": "Phase 2: Schleimhaut", "Dosis": "5ml Sirup", "Wirkung": "Schleimhautschutz"},
        {"Name": "Bactisel", "Phase": "Phase 3: Aufbau", "Dosis": "1 ML tgl.", "Wirkung": "Probiotische Keime"}
    ])

# --- SIDEBAR: PATIENT & DB ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patientenverwaltung")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter", "Familie Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    
    # Hinzufügen
    with st.expander("Neues Mittel hinzufügen"):
        with st.form("add_form", clear_on_submit=True):
            n_name = st.text_input("Name")
            n_phase = st.selectbox("Phase", ["Phase 1: Reinigung", "Phase 2: Schleimhaut", "Phase 3: Aufbau"])
            n_dos = st.text_input("Dosis")
            n_wir = st.text_area("Wirkung/Info")
            if st.form_submit_button("Speichern"):
                new_row = pd.DataFrame([{"Name": n_name, "Phase": n_phase, "Dosis": n_dos, "Wirkung": n_wir}])
                st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, new_row], ignore_index=True)
                st.rerun()

    # Löschen
    with st.expander("Mittel löschen"):
        if not st.session_state.mittel_db.empty:
            del_index = st.selectbox("Mittel auswählen", options=st.session_state.mittel_db.index, format_func=lambda x: st.session_state.mittel_db.iloc[x]['Name'])
            if st.button("Ausgewähltes Mittel löschen"):
                st.session_state.mittel_db = st.session_state.mittel_db.drop(del_index).reset_index(drop=True)
                st.rerun()

# --- HAUPTBEREICH ---
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><p>Ganzheitliche Labordiagnostik & Mikrobiomtherapie</p></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Laborbefunde erfassen", "📄 Sanierungsplan"])

with tab1:
    st.info("Tragen Sie hier alle Befunde ein (Enterosan, Laboklin, Vetscreen, Idexx).")
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🧬 Mikrobiologie & Milieu")
        ph = st.number_input("pH-Wert (Soll: 6.0-6.5)", 5.0, 9.5, 6.5)
        dys_index = st.text_input("Dysbiose-Index (z.B. Idexx)", "Normal")
        ecoli = st.selectbox("E. coli", ["Normal", "Erhöht", "Vermindert"])
        lacto = st.selectbox("Milchsäureflora (Lacto/Bifido)", ["Normal", "Vermindert"])
        clost = st.selectbox("Clostridien", ["Normal", "Vermehrte Gasbildner", "Cl. difficile Toxinnachweis"])
        keime = st.text_input("Pathogene Keime (Salmonellen, Campylobacter etc.)", "Negativ")
        histamin = st.checkbox("Histaminbildner nachweisbar")
        pilze = st.checkbox("Pilze/Hefen nachweisbar")
        
    with c2:
        st.subheader("🔍 Darmbarriere & Entzündung")
        zonulin = st.checkbox("Zonulin erhöht (Leaky Gut)")
        siga = st.selectbox("sekretorisches IgA (sIgA)", 
                            ["Normal", "Vermindert (Abwehrschwäche)", "Erhöht (Entzündung/Allergie)"],
                            help="Marker für die lokale Schleimhautimmunität.")
        calpro = st.checkbox("Calprotectin erhöht (Entzündung)")
        haem = st.checkbox("Hämoglobin/Haptoglobin (Blut im Kot)")
        elastase = st.selectbox("Pankreas-Elastase 1", ["Normal", "Vermindert (EPI)"])
        galle = st.selectbox("Gallensäuren", ["Normal", "Erhöht (Galleverlustsyndrom)"])

    st.divider()
    st.subheader("🥩 Verdauungsrückstände & Sonstiges")
    cc1, cc2 = st.columns(2)
    with cc1:
        rueck = st.multiselect("Verdauungsrückstände gefunden", ["Keine", "Fettstühle (Steatorrhoe)", "Stärkereste (Amylorrhoe)", "Eiweißreste (Creatorrhoe)"])
        parasiten = st.text_input("Parasitologie (Würmer, Giardien, Kokzidien)", "Negativ")
    with cc2:
        therapeut_note = st.text_area("Individuelle Therapeuten-Anmerkung", placeholder="z.B. Nächste Kontrolle in 4 Wochen...")

    st.divider()
    st.subheader("📋 Therapieauswahl")
    st.write("Wählen Sie die Mittel aus Ihrer Datenbank für die 3 Phasen:")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    
    with col_p1:
        st.markdown("**Phase 1: Reinigung**")
        m1 = st.multiselect("Mittel Phase 1", options=st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 1: Reinigung']['Name'].tolist())
    with col_p2:
        st.markdown("**Phase 2: Schleimhaut**")
        m2 = st.multiselect("Mittel Phase 2", options=st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 2: Schleimhaut']['Name'].tolist())
    with col_p3:
        st.markdown("**Phase 3: Aufbau**")
        m3 = st.multiselect("Mittel Phase 3", options=st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 3: Aufbau']['Name'].tolist())

with tab2:
    # Button-Container für den Druckvorgang
    st.markdown('<div class="no-print">Klicken Sie unten, um den Plan als PDF zu speichern oder zu drucken.</div>', unsafe_allow_html=True)
    if st.button("🖨️ Plan jetzt drucken / als PDF speichern"):
        components.html("<script>window.print();</script>", height=0)

    # --- DER DRUCKBEREICH ---
    st.markdown(f"""
    <div class="print-container">
        <h1 style="color: #16a085;">2 HANDS 4 PAWS</h1>
        <p>Tierheilpraxis & Ernährungsberatung | Ganzheitliche Darmgesundheit</p>
        <hr>
        <table style="width:100%; border:none;">
            <tr>
                <td><strong>Datum:</strong> {date.today().strftime('%d.%m.%Y')}</td>
                <td style="text-align:right;"><strong>Patient:</strong> {p_name} ({p_typ})</td>
            </tr>
            <tr>
                <td><strong>Labor:</strong> Multisystem-Analyse</td>
                <td style="text-align:right;"><strong>Halter:</strong> {p_halter}</td>
            </tr>
        </table>
        
        <h3 class="section-title">1. Zusammenfassung der Kotbefunde</h3>
        <p>Basierend auf den vorliegenden Laborergebnissen wurden folgende Schwerpunkte identifiziert:</p>
        <ul>
            <li><strong>Darmmilieu:</strong> Der pH-Wert liegt bei {ph}. Status E. coli: {ecoli}.</li>
            <li><strong>Mikrobiom:</strong> Laktobazillen/Bifidos sind {lacto}. Clostridien sind {clost}.</li>
            <li><strong>Darmbarriere & Abwehr:</strong> Zonulin ist {"erhöht (Leaky Gut Hinweis)" if zonulin else "unauffällig"}. 
                Der Immunmarker sIgA ist {siga}.</li>
            <li><strong>Organfunktion:</strong> Pankreas-Elastase ist {elastase}. Gallensäuren sind {galle}.</li>
            <li><strong>Verdauung:</strong> {", ".join(rueck) if rueck else "Keine Rückstände (Fett/Eiweiß/Stärke) nachweisbar"}.</li>
            <li><strong>Parasitologie:</strong> {parasiten}.</li>
        </ul>
        
        <p><strong>Zusätzliche Anmerkung:</strong><br>{therapeut_note if therapeut_note else "Keine weiteren Anmerkungen."}</p>

        <h3 class="section-title">2. Ihr individueller 3-Phasen-Sanierungsplan</h3>
        
        <h4 style="color: #16a085;">Phase 1: Entlastung & Reinigung</h4>
        <p style="font-size:0.9rem; font-style:italic;">Ziel: Bindung von Stoffwechselgiften und Vorbereitung des Milieus.</p>
    """, unsafe_allow_html=True)
    
    # Mittel Phase 1
    if m1:
        for m in m1:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — *{row['Wirkung']}*")
    else: st.write("Keine Mittel für Phase 1 gewählt.")

    st.markdown('<h4 style="color: #16a085;">Phase 2: Schleimhautregeneration</h4>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:0.9rem; font-style:italic;">Ziel: Abdichtung der Darmbarriere (Schluss der Tight Junctions).</p>', unsafe_allow_html=True)
    if m2:
        for m in m2:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — *{row['Wirkung']}*")
    else: st.write("Keine Mittel für Phase 2 gewählt.")

    st.markdown('<h4 style="color: #16a085;">Phase 3: Mikrobiom-Aufbau</h4>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:0.9rem; font-style:italic;">Ziel: Gezielte Ansiedlung erwünschter Bakterienstämme.</p>', unsafe_allow_html=True)
    if m3:
        for m in m3:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"✅ **{row['Name']}**: {row['Dosis']} — *{row['Wirkung']}*")
    else: st.write("Keine Mittel für Phase 3 gewählt.")

    st.markdown("""
        <br><br>
        <hr>
        <p style="font-size: 0.8rem; color: gray; text-align: center;">
            Hinweis: Dieser Sanierungsplan basiert auf den Laborbefunden und ersetzt bei akuten Beschwerden nicht den Gang zum Tierarzt.
        </p>
    </div>
    """, unsafe_allow_html=True)
