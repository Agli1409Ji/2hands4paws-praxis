import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung & Mikrobiom",
    page_icon="🦠",
    layout="wide"
)

# --- CSS STYLING & FIX FÜR SAUBEREN DRUCK ---
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 20px; margin-bottom: 10px; font-weight: bold; font-size: 1.3rem; }
    .praxis-card { background: white; padding: 30px; border: 1px solid #eee; border-radius: 10px; color: #2c3e50; }
    .phase-head { font-weight: bold; color: #16a085; font-size: 1.1rem; margin-top: 15px; }
    .info-text { font-style: italic; color: #7f8c8d; font-size: 0.9rem; margin-bottom: 10px; }
    
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], .no-print, button, .stTabs [role="tablist"] { 
            display: none !important; 
        }
        .main .block-container { padding: 0 !important; margin: 0 !important; }
        .praxis-card { border: none !important; padding: 0 !important; box-shadow: none !important; }
        .stMarkdown { line-height: 1.4; }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK INITIALISIERUNG ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid / Trinkmoor", "Phase": "Phase 1: Entlastung & Reinigung", "Dosierung": "1 TL pro 10kg LG", "Erklärung": "Bindet Stoffwechselgifte und beruhigt die Schleimhaut."},
        {"Name": "Slippery Elm (Ulmenrinde)", "Phase": "Phase 2: Schleimhautregeneration", "Dosierung": "5ml Sirup 3x tgl.", "Erklärung": "Legt einen schützenden Film über die Darmwand."},
        {"Name": "L-Glutamin", "Phase": "Phase 2: Schleimhautregeneration", "Dosierung": "1 Messerspitze", "Erklärung": "Wichtiger Nährstoff für die Zellen der Darmwand."},
        {"Name": "SymbioPet / Bactisel", "Phase": "Phase 3: Mikrobiom-Aufbau", "Dosierung": "1 Messlöffel tgl.", "Erklärung": "Siedelt erwünschte Darmbakterien an."},
        {"Name": "Hagebuttenpulver", "Phase": "Phase 3: Mikrobiom-Aufbau", "Dosierung": "1/2 TL", "Erklärung": "Dient als Nahrung (Präbiotikum) für die guten Bakterien."}
    ])

# --- SIDEBAR: PATIENT & MITTEL-VERWALTUNG ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patientendaten")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter / Familie", "Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    p_gew = st.number_input("Gewicht (kg)", 0.1, 100.0, 25.0)
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    with st.expander("Mittel bearbeiten/hinzufügen"):
        n_name = st.text_input("Name des Mittels")
        n_phase = st.selectbox("Zugeordnete Phase", ["Phase 1: Entlastung & Reinigung", "Phase 2: Schleimhautregeneration", "Phase 3: Mikrobiom-Aufbau"])
        n_dos = st.text_input("Standard-Dosierung")
        n_expl = st.text_area("Wirkung/Erklärung")
        if st.button("Hinzufügen"):
            new_data = pd.DataFrame([{"Name": n_name, "Phase": n_phase, "Dosierung": n_dos, "Erklärung": n_expl}])
            st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, new_data], ignore_index=True)
            st.success("Gespeichert!")
    
    if st.button("Datenbank zurücksetzen"):
        del st.session_state.mittel_db
        st.rerun()

# --- HAUPTBEREICH ---
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><div style="margin-bottom:20px;">Ganzheitliche Darmsanierung & Mikrobiom-Therapie</div></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Befunde & Therapie", "📄 Druckansicht Plan"])

with tab1:
    st.markdown("### 1. Kotparameter & Enterosan-Werte")
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.info("Mikrobiologie")
        val_ph = st.number_input("pH-Wert", 5.0, 9.0, 6.5)
        val_ecoli = st.selectbox("E. coli", ["normal", "vermehrt", "vermindert", "hämolysierend"])
        val_entero = st.selectbox("Enterokokken", ["normal", "vermindert", "stark vermindert"])
        val_lacto = st.selectbox("Milchsäureflora", ["normal", "vermindert"])
        val_clost = st.selectbox("Clostridien", ["normal", "vermehrt (Gasbildner)", "stark vermehrt"])
        val_hist = st.checkbox("Histaminbildner nachgewiesen")

    with c2:
        st.info("Enterosan / Leaky Gut")
        val_zonulin = st.checkbox("Zonulin erhöht (Leaky Gut)")
        val_siga = st.selectbox("sekretorisches IgA (sIgA)", ["normal", "vermindert (Abwehrschwäche)", "erhöht (Entzündung)"])
        val_alpha = st.checkbox("Alpha-1-Antitrypsin erhöht")
        val_calpro = st.checkbox("Calprotectin nachweisbar")
        val_gallen = st.checkbox("Gallensäuren im Kot erhöht")
        val_helic = st.checkbox("Helicobacter pylori nachgewiesen")

    with c3:
        st.info("Verdauung & Parasiten")
        val_elastase = st.selectbox("Pankreas-Elastase 1", ["normal", "leicht vermindert", "starker Mangel (EPI)"])
        val_parasiten = st.text_input("Parasiten/Giardien", "negativ")
        val_pilze = st.selectbox("Mykologie (Pilze)", ["kein Nachweis", "Candida albicans vermehrt", "Geotrichum candidum"])
        val_rückstand = st.text_input("Verdauungsrückstände", "keine")

    st.divider()
    st.markdown("### 2. Therapieplan erstellen")
    col_p1, col_p2, col_p3 = st.columns(3)
    
    with col_p1:
        st.markdown("**Phase 1: Reinigung**")
        p1_wahl = st.multiselect("Mittel wählen (P1)", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 1: Entlastung & Reinigung"]['Name'])
    with col_p2:
        st.markdown("**Phase 2: Schleimhaut**")
        p2_wahl = st.multiselect("Mittel wählen (P2)", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 2: Schleimhautregeneration"]['Name'])
    with col_p3:
        st.markdown("**Phase 3: Aufbau**")
        p3_wahl = st.multiselect("Mittel wählen (P3)", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 3: Mikrobiom-Aufbau"]['Name'])

    st.markdown("### 3. Individuelle Anmerkungen für den Halter")
    t_kommentar = st.text_area("Ihre Erklärungen, Fütterungstipps oder individuellen Anmerkungen:", 
                               placeholder="Hier können Sie Besonderheiten eintragen, die im Plan ganz unten erscheinen sollen...")

with tab2:
    st.markdown('<div class="no-print" style="background:#fef9e7; padding:15px; border-radius:5px; margin-bottom:20px;">💡 <b>Druck-Anleitung:</b> Klicken Sie oben rechts auf die drei Punkte ⋮ -> Drucken (oder Strg+P). Wählen Sie "Als PDF speichern".</div>', unsafe_allow_html=True)
    
    # --- DER DRUCKBERICHT ---
    st.markdown(f"""
    <div class="praxis-card">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <h2 style="margin:0; color:#16a085;">2 HANDS 4 PAWS</h2>
                <p style="margin:0;">Tierheilpraxis & Ernährungsberatung</p>
                <p style="margin:0; font-size:0.9rem;">Ganzheitliche Darmgesundheit</p>
            </div>
            <div style="text-align:right;">
                <p style="margin:0;"><b>Datum:</b> {date.today().strftime('%d.%m.%Y')}</p>
                <p style="margin:0;"><b>Patient:</b> {p_name} ({p_typ})</p>
                <p style="margin:0;"><b>Halter:</b> {p_halter}</p>
            </div>
        </div>
        
        <div class="section-title">Zusammenfassung der Kotbefunde</div>
        <p>Basierend auf der aktuellen Kotuntersuchung wurden folgende Schwerpunkte für die Therapie ermittelt:</p>
        <ul>
            <li><b>Milieu:</b> Der pH-Wert liegt bei {val_ph}. Die physiologische Flora (E. coli, Laktobazillen) ist {val_ecoli if val_ecoli != 'normal' else 'weitgehend im Normbereich'}.</li>
            {"<li><b>Leaky Gut:</b> Ein erhöhtes Zonulin deutet auf eine gestörte Darmbarriere hin.</li>" if val_zonulin else ""}
            {"<li><b>Histamin:</b> Der Nachweis von Histaminbildnern deutet auf eine Fehlbesiedlung hin.</li>" if val_hist else ""}
            {"<li><b>Abwehr:</b> Das sekretorische IgA ist " + val_siga + ".</li>" if val_siga != 'normal' else ""}
            {"<li><b>Bauchspeicheldrüse:</b> Die Elastase-Werte zeigen einen " + val_elastase + ".</li>" if val_elastase != 'normal' else ""}
            {"<li><b>Pilze:</b> Nachweis von " + val_pilze + ".</li>" if val_pilze != 'kein Nachweis' else ""}
            <li><b>Parasiten:</b> {val_parasiten}</li>
        </ul>

        <div class="section-title">Ihr individueller Darmsanierungsplan</div>
        <p>Wir bauen die Darmflora schrittweise in drei Phasen auf, um das Immunsystem nicht zu überfordern.</p>

        <!-- PHASE 1 -->
        <div class="phase-head">Phase 1: Entlastung & Reinigung</div>
        <div class="info-text">Ziel: Bindung von Stoffwechselgiften, Entlastung der Leber und Vorbereitung des Darmmilieus.</div>
    """, unsafe_allow_html=True)
    
    if p1_wahl:
        for m in p1_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"**• {row['Name']}**: {row['Dosierung']}  \n*{row['Erklärung']}*")
    else:
        st.write("Keine Mittel für Phase 1 gewählt.")

    st.markdown('<div class="phase-head">Phase 2: Schleimhautregeneration</div><div class="info-text">Ziel: Abdichtung der Darmbarriere (Schluss der Tight Junctions) und Entzündungshemmung.</div>', unsafe_allow_html=True)
    if p2_wahl:
        for m in p2_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"**• {row['Name']}**: {row['Dosierung']}  \n*{row['Erklärung']}*")
    else:
        st.write("Keine Mittel für Phase 2 gewählt.")

    st.markdown('<div class="phase-head">Phase 3: Mikrobiom-Aufbau</div><div class="info-text">Ziel: Ansiedlung erwünschter Bakterienstämme und Stabilisierung der Flora.</div>', unsafe_allow_html=True)
    if p3_wahl:
        for m in p3_wahl:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            st.markdown(f"**• {row['Name']}**: {row['Dosierung']}  \n*{row['Erklärung']}*")
    else:
        st.write("Keine Mittel für Phase 3 gewählt.")

    if t_kommentar:
        st.markdown('<div class="section-title">Besondere Anmerkungen des Therapeuten</div>', unsafe_allow_html=True)
        st.write(t_kommentar)

    st.markdown("""
        <br><br>
        <hr>
        <p style="font-size:0.8rem; color:gray; text-align:center;">
            Diese Auswertung wurde computergestützt erstellt und ersetzt keine tierärztliche Diagnose.<br>
            © 2 HANDS 4 PAWS - Ganzheitliche Tierheilkunde
        </p>
    </div>
    """, unsafe_allow_html=True)
