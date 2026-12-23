import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components  # Wichtig: Dieser Import hat gefehlt!

st.set_page_config(
    page_title="2 HANDS 4 PAWS - Darmsanierung",
    page_icon="🦠",
    layout="wide"
)

# --- CSS FÜR DAS LAYOUT UND DEN DRUCK ---
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    
    /* DRUCK-LAYOUT STEUERUNG */
    @media print {
        header, footer, [data-testid="stSidebar"], [data-testid="stHeader"], 
        .no-print, button, .stTabs [role="tablist"], [data-testid="stDecoration"] { 
            display: none !important; 
        }
        .main .block-container { padding: 0 !important; margin: 0 !important; }
        
        .print-content {
            display: block !important;
            font-family: Arial, sans-serif;
            color: black !important;
        }
        .section-title {
            color: #16a085 !important;
            border-bottom: 2px solid #16a085 !important;
            font-size: 1.4rem;
            margin-top: 20px;
            margin-bottom: 10px;
            font-weight: bold;
        }
        .phase-title {
            color: #16a085 !important;
            font-weight: bold;
            font-size: 1.1rem;
            margin-top: 15px;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- DATENBANK INITIALISIERUNG ---
if 'mittel_db' not in st.session_state:
    st.session_state.mittel_db = pd.DataFrame([
        {"Name": "Moorliquid", "Phase": "Phase 1: Reinigung", "Dosierung": "1 TL/10kg", "Erklärung": "Bindet Toxine & beruhigt"},
        {"Name": "Ulmenrinde", "Phase": "Phase 2: Schleimhaut", "Dosierung": "5ml Sirup", "Erklärung": "Schutzfilm für Darmwand"},
        {"Name": "L-Glutamin", "Phase": "Phase 2: Schleimhaut", "Dosierung": "500mg/10kg", "Erklärung": "Nährt die Darmzellen"},
        {"Name": "SymbioPet", "Phase": "Phase 3: Aufbau", "Dosierung": "1 Messlöffel", "Erklärung": "Gute Darmbakterien"}
    ])

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patient")
    p_name = st.text_input("Name des Tieres", "Balu")
    p_halter = st.text_input("Halter", "Familie Schmidt")
    p_typ = st.selectbox("Tierart", ["Hund", "Katze"])
    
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
st.markdown('<div class="no-print"><div class="main-header">2 HANDS 4 PAWS</div><p>Darmsanierung & Mikrobiom-Management</p></div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 Kotbefunde & Mittelwahl", "📄 Druckansicht"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🧬 Mikrobiom & Dysbiose")
        ph = st.number_input("pH-Wert", 5.0, 9.0, 6.5)
        ecoli = st.selectbox("E. coli", ["normal", "vermehrt", "vermindert"])
        entero = st.selectbox("Enterokokken", ["normal", "vermindert", "vermehrt"])
        lacto = st.selectbox("Laktobazillen / Bifidos", ["normal", "vermindert"])
        clost = st.selectbox("Clostridien / Fäulnis", ["normal", "vermehrt"])
        gas = st.checkbox("Gasbildner nachweisbar")
        histamin = st.checkbox("Histaminbildner nachweisbar")
        pilz = st.checkbox("Hefen/Pilze (Candida) nachweisbar")
        para = st.text_input("Parasiten / Giardien", "negativ")

    with col2:
        st.markdown("### 🔍 Enterosan / Organ-Parameter")
        zonulin = st.checkbox("Zonulin erhöht (Leaky Gut)")
        siga = st.selectbox("sekretorisches IgA", ["normal", "vermindert", "erhöht"])
        elastase = st.selectbox("Pankreas-Elastase 1", ["normal", "Mangel (EPI)", "Graubereich"])
        gallen = st.checkbox("Gallensäuren im Kot erhöht")
        helico = st.checkbox("Helicobacter pylori positiv")
        verdauung = st.text_input("Verdauungsrückstände", "keine")
    
    st.divider()
    st.markdown("### 💊 Mittel auswählen")
    m_p1 = st.multiselect("Phase 1: Reinigung", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 1: Reinigung"]['Name'])
    m_p2 = st.multiselect("Phase 2: Schleimhaut", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 2: Schleimhaut"]['Name'])
    m_p3 = st.multiselect("Phase 3: Aufbau", st.session_state.mittel_db[st.session_state.mittel_db['Phase']=="Phase 3: Aufbau"]['Name'])
    
    st.markdown("### ✍️ Individuelle Anmerkungen")
    comment = st.text_area("Hier können Sie spezielle Hinweise für den Halter eintragen...")

with tab2:
    # Erstellung des Plans als sauberer HTML-String für den Druck
    plan_html = f"""
    <div class="print-content">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div style="color: #16a085; font-size: 24pt; font-weight: bold;">2 HANDS 4 PAWS</div>
            <div style="text-align: right;">Datum: {date.today().strftime('%d.%m.%Y')}</div>
        </div>
        <div style="margin-bottom: 20px;">
            <b>Patient:</b> {p_name} ({p_typ})<br>
            <b>Halter:</b> {p_halter}
        </div>
        
        <div class="section-title">Zusammenfassung der Kotbefunde</div>
        <ul>
            <li><b>Milieu:</b> Der pH-Wert liegt bei {ph}. Die Flora ist {ecoli} (E. coli) und {entero} (Enterokokken).</li>
            <li><b>Status:</b> Laktobazillen sind {lacto}. Clostridien sind {clost}.</li>
            {"<li><b>Auffälligkeit:</b> Erhöhte Entzündungswerte/Zonulin (Leaky Gut) festgestellt.</li>" if zonulin else ""}
            {"<li><b>Pankreas:</b> Elastase-Mangel festgestellt.</li>" if "Mangel" in elastase else ""}
            <li><b>Parasiten:</b> {para}</li>
        </ul>
        
        <div class="section-title">Ihr individueller 3-Phasen-Sanierungsplan</div>
        
        <div class="phase-title">Phase 1: Entlastung & Reinigung</div>
        <p><i>Ziel: Bindung von Stoffwechselgiften und Entlastung der Leber.</i></p>
    """
    
    if m_p1:
        for m in m_p1:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            plan_html += f"<b>• {m}:</b> {row['Dosierung']} - {row['Erklärung']}<br>"
    else: plan_html += "Keine Mittel gewählt.<br>"

    plan_html += """<div class="phase-title">Phase 2: Schleimhautregeneration</div>
                    <p><i>Ziel: Abdichtung der Darmbarriere und Entzündungshemmung.</i></p>"""
    if m_p2:
        for m in m_p2:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            plan_html += f"<b>• {m}:</b> {row['Dosierung']} - {row['Erklärung']}<br>"
    else: plan_html += "Keine Mittel gewählt.<br>"

    plan_html += """<div class="phase-title">Phase 3: Mikrobiom-Aufbau</div>
                    <p><i>Ziel: Gezielte Ansiedlung erwünschter Bakterienstämme.</i></p>"""
    if m_p3:
        for m in m_p3:
            row = st.session_state.mittel_db[st.session_state.mittel_db['Name'] == m].iloc[0]
            plan_html += f"<b>• {m}:</b> {row['Dosierung']} - {row['Erklärung']}<br>"
    else: plan_html += "Keine Mittel gewählt.<br>"

    if comment:
        plan_html += f'<div class="section-title">Therapeutische Anmerkungen</div><p>{comment}</p>'

    plan_html += """<br><hr><p style="font-size:0.8rem; color:gray;">Hinweis: Diese Auswertung basiert auf den Laborbefunden und ersetzt bei akuten Beschwerden nicht den Gang zum Tierarzt.</p></div>"""
    
    # Ausgabe des Plans
    st.markdown(plan_html, unsafe_allow_html=True)
    
    if st.button("Drucken / Als PDF speichern"):
        components.html("<script>window.print();</script>", height=0)
