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

# Verbessertes CSS für sauberen Druck über mehrere Seiten
st.markdown("""
<style>
    @media print {
        /* Sidebar, Header und Tab-Navigation komplett weg */
        section[data-testid="stSidebar"], 
        header[data-testid="stHeader"],
        div[data-testid="stTabs"] nav {
            display: none !important;
        }
        /* Container-Anpassung für volle Breite und Seitenumbruch */
        .main .block-container {
            padding: 0 !important;
            margin: 0 !important;
        }
        div[data-testid="stExpander"] {
            border: none !important;
            page-break-inside: avoid !important;
        }
        .stMarkdown, p, h1, h2, h3 {
            page-break-inside: auto !important;
        }
        /* Verhindert, dass der Inhalt abgeschnitten wird */
        body, .main, .stApp {
            overflow: visible !important;
            height: auto !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Daten aus Modul 7 abrufen
if 'last_analysis' not in st.session_state:
    st.warning("⚠️ Keine Daten gefunden. Bitte Befund in Modul 7 zuerst 'übernehmen'.")
    st.stop()

data = st.session_state['last_analysis']
df_med = load_darm_db()

st.title(f"📝 Darmaufbau-Plan: {data['p_name']}")

tab1, tab2 = st.tabs(["🛠️ Therapieplanung (Phasen)", "🖨️ Druckansicht & Export"])

# --- TAB 1: PHASEN-PLANUNG (Befüllung) ---
with tab1:
    st.info(f"Patient: {data['p_name']} | Halter: {data['h_name']} | Gewicht: {data['p_gew']} kg")
    
    phasen_titel = [
        "🚩 PHASE 1: Erreger- & Parasiten-Elimination",
        "🛡️ PHASE 2: Schleimhaut-Management & Barriereschutz",
        "🧪 PHASE 3: Milieu-Anpassung & pH-Wert Regulation",
        "🦠 PHASE 4: Aktiver Mikrobiom-Aufbau (Re-Popolisierung)"
    ]

    all_selected_details = {} # Speicher für Tab 2

    for idx, titel in enumerate(phasen_titel):
        with st.expander(titel, expanded=True):
            selected_meds = st.multiselect(f"Präparate für {titel}:", 
                                            options=df_med["Produktname"].tolist(), 
                                            key=f"ph_sel_{idx}")
            
            phase_list = []
            for med in selected_meds:
                with st.container(border=True):
                    row = df_med[df_med["Produktname"] == med].iloc[0]
                    c1, c2, c3 = st.columns([2,1,1])
                    c1.write(f"**{med}**")
                    dos = c2.text_input("Dosierung", value=str(row['Standarddosierung']), key=f"d_{idx}_{med}")
                    dur = c3.text_input("Dauer", value="4 Wochen", key=f"w_{idx}_{med}")
                    hinweis = st.text_input("Indiv. Hinweis für Halter", key=f"h_{idx}_{med}")
                    
                    phase_list.append({
                        "name": med,
                        "dosierung": dos,
                        "dauer": dur,
                        "hinweis": hinweis,
                        "wirkung": row['Anmerkungen'] # Hier ziehen wir die Anmerkung!
                    })
            all_selected_details[titel] = phase_list

    st.divider()
    abschlusstext = st.text_area("Abschließende Hinweise für den Tierhalter:", 
                                 value="Bei Verschlechterung oder Unverträglichkeit bitte sofort melden.")

# --- TAB 2: DRUCKANSICHT (Reinigung von UI-Elementen) ---
with tab2:
    st.markdown(f"## 🐾 Darmaufbau-Plan für {data['p_name']}")
    
    # Patienten-Header
    with st.container(border=True):
        col1, col2 = st.columns(2)
        col1.write(f"**Tierhalter:** {data['h_name']}")
        col1.write(f"**Tierart:** {data['p_art']} | **Gewicht:** {data['p_gew']} kg")
        col2.write(f"**Datum:** {data['datum']}")
        col2.write(f"**Labor:** {data['labor']}")

    # Befund-Zusammenfassung
    st.markdown("### 🔍 Befund-Kurzübersicht")
    b = data['befunde']
    c1, c2, c3 = st.columns(3)
    c1.write(f"**pH-Wert:** {b['ph']}")
    c1.write(f"**Giardien:** {b['giardien']}")
    c2.write(f"**sIgA:** {b['siga']}")
    c2.write(f"**Zonulin:** {b['zonulin']}")
    c3.write(f"**Würmer:** {', '.join(b['wuermer']) if b['wuermer'] else 'Negativ'}")

    st.divider()
    st.markdown("### 💊 Ihr individueller Therapieplan")

    # Phasen-Ausgabe
    for titel, meds in all_selected_details.items():
        if meds:
            st.markdown(f"#### {titel}")
            for m in meds:
                with st.container(border=True):
                    st.write(f"➡️ **{m['name']}** ({m['dauer']})")
                    st.write(f"**Dosierung:** {m['dosierung']}")
                    st.write(f"**Wirkung:** {m['wirkung']}")
                    if m['hinweis']:
                        st.info(f"Hinweis: {m['hinweis']}")
    
    st.markdown("---")
    st.markdown("### 📝 Zusätzliche Anmerkungen")
    st.write(abschlusstext)
    
    st.caption("Dieser Plan wurde individuell auf Basis der Laborergebnisse erstellt.")
    
    st.button("🖨️ Drucken / Als PDF speichern", on_click=None, help="Nutzen Sie danach Strg+P oder Cmd+P zum Drucken.")
