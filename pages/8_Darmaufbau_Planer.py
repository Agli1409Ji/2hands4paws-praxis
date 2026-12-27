import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- 1. DROPBOX ZUGRIFF ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M'
FILE_PATH_DARM = '/darmsanierung_datenbank.csv'

@st.cache_data
def load_darm_db():
    try:
        dbx = dropbox.Dropbox(oauth2_refresh_token=REFRESH_TOKEN, app_key=APP_KEY, app_secret=APP_SECRET)
        _, res = dbx.files_download(FILE_PATH_DARM)
        return pd.read_csv(BytesIO(res.content))
    except:
        return pd.DataFrame(columns=["Kategorie", "Hersteller", "Produktname", "Inhaltsstoffe", "Standarddosierung", "Anmerkungen"])

# --- SETUP & DRUCK-OPTIMIERUNG ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Aufbauplaner", layout="wide")

st.markdown("""
<style>
    @media print {
        header[data-testid="stHeader"], 
        section[data-testid="stSidebar"], 
        div[data-testid="stTabs"] nav,
        .stTabs [role="tablist"],
        h1:first-of-type,
        button, 
        [data-testid="stActionButton"] {
            display: none !important;
        }
        .main .block-container { padding-top: 0 !important; margin-top: 0 !important; }
        div[data-testid="stExpander"] { border: 1px solid #eee !important; page-break-inside: avoid !important; }
    }
</style>
""", unsafe_allow_html=True)

if 'last_analysis' not in st.session_state:
    st.warning("⚠️ Keine Daten gefunden. Bitte Befund in Modul 7 zuerst 'übernehmen'.")
    st.stop()

data = st.session_state['last_analysis']
df_med = load_darm_db()

# --- AUTOMATISCHE ZUSAMMENFASSUNG LOGIK ---
def generate_owner_summary(d):
    b = d['befunde']
    text = []
    
    # pH & Flora
    if b['ph'] > 7.0: text.append("Das Darmmilieu ist zu alkalisch, was unerwünschte Fäulnisbakterien begünstigt.")
    if b['lakto'] != "Normal" or b['bifido'] != "Normal": text.append("Wichtige schützende Milchsäurebakterien sind vermindert, was die natürliche Abwehrkraft des Darms schwächt.")
    if "Erhöht" in b['clostridien']: text.append("Es zeigt sich eine erhöhte Belastung mit Gasbildnern (Clostridien).")
    
    # Parasiten / Erreger
    if b['giardien'] == "Positiv": text.append("Es wurde ein Befall mit Giardien festgestellt, der die Dünndarmschleimhaut belastet.")
    if b['wuermer']: text.append(f"Es liegt ein Wurmbefall vor ({', '.join(b['wuermer'])}).")
    if b['patho']: text.append("Es wurden krankmachende Keime nachgewiesen, die das Immunsystem fordern.")
    
    # Barriere & Entzündung
    if "erhöht" in b['zonulin'].lower(): text.append("Es gibt Hinweise auf eine durchlässige Darmschleimhaut (Leaky Gut).")
    if "vermindert" in b['siga'].lower(): text.append("Die lokale Immunabwehr der Darmschleimhaut ist aktuell geschwächt.")
    
    # Verdauung
    if "Mangel" in b['elastase']: text.append("Die Bauchspeicheldrüse arbeitet aktuell nicht mit voller Kraft.")

    if not text: return "Der Befund zeigt ein weitgehend stabiles Bild, wir unterstützen den Darm präventiv."
    return " ".join(text)

st.title(f"📝 Darmaufbau-Plan: {data['p_name']}")
tab1, tab2 = st.tabs(["🛠️ Therapieplanung", "🖨️ Druckansicht & Export"])

with tab1:
    st.info(f"Patient: {data['p_name']} | Halter: {data['h_name']}")
    
    # Automatischer Vorschlag, aber editierbar
    default_summary = generate_owner_summary(data)
    auswertung_halter = st.text_area("📋 Zusammenfassung für den Besitzer (Vorschlag wurde generiert):", 
                                     value=default_summary, height=120)

    phasen_titel = [
        "🚩 PHASE 1: Erreger- & Parasiten-Elimination",
        "🛡️ PHASE 2: Schleimhaut-Management & Barriereschutz",
        "🧪 PHASE 3: Milieu-Anpassung & pH-Wert Regulation",
        "🦠 PHASE 4: Aktiver Mikrobiom-Aufbau (Re-Popolisierung)"
    ]

    plan_storage = {}
    for idx, titel in enumerate(phasen_titel):
        with st.expander(titel, expanded=True):
            selected = st.multiselect(f"Mittel für {titel}:", options=df_med["Produktname"].tolist(), key=f"s_{idx}")
            phase_list = []
            for med in selected:
                row = df_med[df_med["Produktname"] == med].iloc[0]
                with st.container(border=True):
                    c1, c2, c3 = st.columns([2,1,1])
                    c1.write(f"**{med}**")
                    dos = c2.text_input("Dosierung", value=row['Standarddosierung'], key=f"d_{idx}_{med}")
                    dur = c3.text_input("Dauer", value="4 Wochen", key=f"w_{idx}_{med}")
                    hinweis = st.text_input("Hinweis für Halter", key=f"h_{idx}_{med}")
                    phase_list.append({"Name": med, "Dosierung": dos, "Dauer": dur, "Wirkung": row['Anmerkungen'], "Hinweis": hinweis})
            plan_storage[titel] = phase_list

    notizen_ende = st.text_area("📝 Zusätzliche allgemeine Hinweise:", value="Bei Verschlechterung oder Unverträglichkeit bitte sofort melden.")

with tab2:
    st.markdown(f"## 🐾 Darmaufbau-Plan für {data['p_name']}")
    
    with st.container(border=True):
        c1, c2 = st.columns(2)
        c1.markdown(f"**Tierhalter:** {data['h_name']}\n\n**Tier:** {data['p_art']} | **Gewicht:** {data['p_gew']} kg")
        c2.markdown(f"**Datum:** {data['datum']}\n\n**Labor:** {data['labor']}")

    st.subheader("🔍 Einschätzung der Situation")
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.write(f"**pH-Wert:** {data['befunde']['ph']}")
        st.write(f"**Giardien:** {data['befunde']['giardien']}")
        st.write(f"**Schleimhaut:** {data['befunde']['siga']}")
    with col_b:
        st.markdown(f"*Bereitschaftsanalyse:* \n\n {auswertung_halter}")

    st.divider()
    st.subheader("💊 Ihr individueller Therapieplan")

    for phase, meds in plan_storage.items():
        if meds:
            st.markdown(f"### {phase}")
            for m in meds:
                with st.container(border=True):
                    st.markdown(f"**➔ {m['Name']}** ({m['Dauer']})")
                    st.write(f"**Dosierung:** {m['Dosierung']}")
                    st.write(f"**Wirkung:** {m['Wirkung']}")
                    if m['Hinweis']:
                        st.info(f"Hinweis: {m['Hinweis']}")

    st.divider()
    st.subheader("📝 Zusätzliche Hinweise")
    st.write(notizen_ende)
    st.caption("Dieser Plan wurde individuell auf Basis der Laborergebnisse erstellt.")
