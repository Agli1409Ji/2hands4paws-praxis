import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung",
    page_icon="🦠",
    layout="wide"
)

# --- CSS FÜR DAS LAYOUT UND DEN DRUCK ---
st.markdown("""
<style>
    /* Bildschirm-Design */
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
    
    /* DRUCK-LAYOUT FIX */
    @media print {
        /* Verstecke alles, was nicht zum Plan gehört */
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .no-print, button, .stTabs [role="tablist"], [data-testid="stDecoration"] { 
            display: none !important; 
        }
        .main .block-container { padding: 0 !important; margin: 0 !important; }
        
        /* Formatiere den Plan für A4 */
        .print-container {
            display: block !important;
            width: 100%;
            color: black !important;
            font-family: Arial, sans-serif;
        }
        .section-title {
            color: #16a085 !important;
            border-bottom: 2px solid #16a085 !important;
            font-size: 1.4rem;
            margin-top: 25px;
            margin-bottom: 10px;
            font-weight: bold;
        }
        .phase-title {
            color: #16a085 !important;
            font-weight: bold;
            font-size: 1.1rem;
            margin-top: 15px;
        }
        .info-text { font-style: italic; color: #555; margin-bottom: 5px; }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK FÜR MITTEL ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid", "Phase": "Phase 1: Reinigung", "Dosierung": "1 TL/10kg", "Erklärung": "Bindet Toxine & beruhigt"},
        {"Name": "Ulmenrinde", "Phase": "Phase 2: Schleimhaut", "Dosierung": "5ml Sirup", "Erklärung": "Schutzfilm für Darmwand"},
        {"Name": "L-Glutamin", "Phase": "Phase 2: Schleimhaut", "Dosierung": "500mg/10kg", "Erklärung": "Nährt die Darmzellen"},
        {"Name": "SymbioPet", "Phase": "Phase 3: Aufbau", "Dosierung": "1 Messlöffel", "Erklärung": "Gute Darmbakterien"},
        {"Name": "Hagebutte", "Phase": "Phase 3: Aufbau", "Dosierung": "1/2 TL", "Erklärung": "Präbiotische Fasern"}
    ])

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patient")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter", "Familie Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    p_gew = st.number_input("Gewicht (kg)", 0.1, 100.0, 25.0)
    
    st.divider()
    st.subheader("💊 Mittel-Datenbank")
    with st.expander("Mittel verwalten"):
        n_name = st.text_input("Name")
        n_phase = st.selectbox("Phase", ["Phase 1: Reinigung", "Phase 2: Schleimhaut", "Phase 3: Aufbau"])
        n_dos = st.text_input("Dosis")
        n_expl = st.text_area("Erklärung")
        if st.button("Hinzufügen"):
            new_row = pd.DataFrame([{"Name": n_name, "Phase": n_phase, "Dosierung": n_dos, "Erklärung": n_expl}])
            st.session_state.mittel_db = pd.concat([st.session_state.mittel_db, new_row], ignore_index=True)
    st.dataframe(st.session_state.mittel_db[["Name", "Phase"]], hide_index=True)

# --- HAUPTBEREICH ---
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><p>Darmsanierung & Mikrobiom-Protokoll</p></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Kotbefunde & Therapie", "📄 Druckansicht Plan"])

with tab1:
    st.info("Tragen Sie hier alle relevanten Befunde ein. Nur Abweichungen werden im Plan erwähnt.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🧬 Mikrobiologie")
        ph_wert = st.number_input("pH-Wert", 5.0, 9.0, 6.5)
        ecoli = st.selectbox("E. coli", ["normal", "vermehrt", "vermindert"])
        enteros = st.selectbox("Enterokokken", ["normal", "vermindert", "vermehrt"])
        laktos = st.selectbox("Milchsäurebakterien", ["normal", "vermindert"])
        clost = st.selectbox("Clostridien (Fäulnis)", ["normal", "vermehrt"])
        histamin = st.checkbox("Histaminbildner nachgewiesen")
        pilze = st.checkbox("Pilzbefall (z.B. Candida)")

    with col2:
        st.subheader("🔍 Organe & Entzündung")
        elastase = st.selectbox("Pankreas-Elastase 1", ["normal", "Mangel (EPI)"])
        gallen = st.selectbox("Gallensäuren", ["normal", "erhöht (Verlustsyndrom)"])
        zonulin = st.checkbox("Zonulin erhöht (Leaky Gut)")
        siga = st.selectbox("sekretorisches IgA (Darmimmunität)", ["normal", "vermindert", "erhöht"])
        h_pylori = st.checkbox("Helicobacter pylori positiv")
        blut = st.checkbox("Hämoglobin/Albumin im Kot (Blut)")

    st.subheader("💩 Verdauungsrückstände & Parasiten")
    c3, c4 = st.columns(2)
    with c3:
        rückstände = st.multiselect("Rückstände im Kot", ["Stärke", "Fett", "Muskelfasern", "Bindegewebe"])
    with c4:
        parasiten = st.multiselect("Parasiten", ["Giardien", "Würmer", "Kokzidien", "Kryptosporidien"])

    st.divider()
    st.subheader("💊 Therapie-Auswahl")
    
    # Filter für die 3 Phasen
    m1 = st.multiselect("Mittel für Phase 1 (Reinigung)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 1: Reinigung']['Name'])
    m2 = st.multiselect("Mittel für Phase 2 (Schleimhaut)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 2: Schleimhaut']['Name'])
    m3 = st.multiselect("Mittel für Phase 3 (Aufbau)", st.session_state.mittel_db[st.session_state.mittel_db['Phase'] == 'Phase 3: Aufbau']['Name'])

    st.subheader("✍️ Eigene Anmerkungen für den Halter")
    t_kommentar = st.text_area("Hier können Sie individuelle Tipps oder Hinweise notieren...", placeholder="z.B. Schonkost für 2 Wochen beibehalten.")

with tab2:
    # --- PLAN-GENERIERUNG (HTML für sauberen Druck) ---
    
    # Befunde zusammenfassen
    befund_liste = []
    if ph_wert > 7.0: befund_liste.append(f"Der pH-Wert ist mit {ph_wert} zu basisch.")
    if ecoli != "normal": befund_liste.append(f"E. coli Flora ist {ecoli}.")
    if laktos == "vermindert": befund_liste.append("Wichtige Milchsäurebakterien sind vermindert.")
    if clost == "vermehrt": befund_liste.append("Fäulnisflora (Clostridien) ist erhöht.")
    if histamin: befund_liste.append("Histaminbildende Bakterien nachgewiesen.")
    if zonulin: befund_liste.append("Zonulin erhöht -> Hinweis auf Leaky Gut (durchlässige Darmwand).")
    if siga == "vermindert": befund_liste.append("Darmimmunsystem (sIgA) ist geschwächt.")
    if elastase == "Mangel (EPI)": befund_liste.append("Bauchspeicheldrüsen-Schwäche (Elastase-Mangel).")
    if parasiten: befund_liste.append(f"Parasitenbefund: {', '.join(parasiten)}.")
    if rückstände: befund_liste.append(f"Verdauungsrückstände von {', '.join(rückstände)} gefunden.")
    
    befunde_html = "".join([f"<li>{b}</li>" for b in befund_liste]) if befund_liste else "<li>Keine wesentlichen Abweichungen im Leitmikrobiom gefunden.</li>"

    # Mittel für Phasen holen
    def get_mittel_html(selected_names):
        html = ""
        for name in selected_names:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == name].iloc[0]
            html += f"<b>{row['Name']}</b>: {row['Dosierung']}<br><small>{row['Erklärung']}</small><br>"
        return html if html else "Keine Mittel für diese Phase gewählt."

    # Kompletter Bericht
    bericht_html = f"""
    <div class="print-container">
        <table style="width:100%; border:none;">
            <tr>
                <td style="width:70%;">
                    <h1 style="color:#16a085; margin:0;">2 HANDS 4 PAWS</h1>
                    <p style="margin:0;">Tierheilpraxis & Ernährungsberatung</p>
                </td>
                <td style="text-align:right; font-size:0.9rem;">
                    Datum: {date.today().strftime('%d.%m.%Y')}<br>
                    <b>Patient: {p_name} ({p_typ})</b><br>
                    Halter: {p_halter}
                </td>
            </tr>
        </table>

        <div class="section-title">Zusammenfassung der Kotbefunde</div>
        <ul>{befunde_html}</ul>

        <div class="section-title">Ihr individueller 3-Phasen-Sanierungsplan</div>
        
        <div class="phase-title">Phase 1: Entlastung & Reinigung</div>
        <div class="info-text">Ziel: Bindung von Stoffwechselgiften, Entlastung der Leber und Vorbereitung des Milieus.</div>
        <p>{get_mittel_html(m1)}</p>

        <div class="phase-title">Phase 2: Schleimhautregeneration</div>
        <div class="info-text">Ziel: Abdichtung der Darmbarriere (Schluss der Tight Junctions) und Entzündungshemmung.</div>
        <p>{get_mittel_html(m2)}</p>

        <div class="phase-title">Phase 3: Mikrobiom-Aufbau</div>
        <div class="info-text">Ziel: Gezielte Ansiedlung erwünschter Bakterienstämme und Stabilisierung der Flora.</div>
        <p>{get_mittel_html(m3)}</p>
    """
    
    if t_kommentar:
        bericht_html += f'<div class="section-title">Individuelle Anmerkungen</div><p>{t_kommentar}</p>'
        
    bericht_html += """
        <br><br>
        <hr>
        <p style="font-size:0.8rem; color:gray;">Hinweis: Diese Auswertung basiert auf den Laborbefunden und ersetzt bei akuten Beschwerden nicht den Gang zum Tierarzt.</p>
    </div>
    """

    st.markdown(bericht_html, unsafe_allow_html=True)
    
    st.markdown('<div class="no-print" style="margin-top:20px;">', unsafe_allow_html=True)
    if st.button("Drucken / Als PDF speichern"):
        components.html("<script>window.print();</script>", height=0)
    st.markdown('</div>', unsafe_allow_html=True)
