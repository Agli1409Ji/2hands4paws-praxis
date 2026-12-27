import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- 1. DROPBOX ZUGRIFF (für Medikamente) ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M'
FILE_PATH_DARM = '/darmsanierung_datenbank.csv'

def load_darm_db():
    try:
        dbx = dropbox.Dropbox(oauth2_refresh_token=REFRESH_TOKEN, app_key=APP_KEY, app_secret=APP_SECRET)
        _, res = dbx.files_download(FILE_PATH_DARM)
        return pd.read_csv(BytesIO(res.content))
    except:
        return pd.DataFrame(columns=["Kategorie", "Hersteller", "Produktname", "Inhaltsstoffe", "Standarddosierung", "Anmerkungen"])

# --- SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Aufbauplaner", layout="wide")

# Daten aus Modul 7 abrufen
if 'last_analysis' not in st.session_state:
    st.warning("⚠️ Keine Daten aus dem Kotlabor-Dolmetscher gefunden. Bitte Befund in Modul 7 zuerst 'übernehmen'.")
    st.stop()

data = st.session_state['last_analysis']
df_med = load_darm_db()

st.title(f"📝 Darmaufbau-Plan: {data['p_name']}")

tab1, tab2 = st.tabs(["💊 Therapieplanung & Medikamente", "🖨️ Druckansicht & Export"])

# --- TAB 1: THERAPIEPLANUNG ---
with tab1:
    st.subheader("Fahrplan-Gerüst")
    
    # 1. Kurzauswertung für den Plan (aus den Daten)
    st.info(f"**Befund-Zusammenfassung:** {data['p_art']} {data['p_name']} | Labor: {data['labor']}")
    
    # 2. Medikamenten-Auswahl mit Wochenplanung
    st.markdown("### 🛠️ Auswahl der Präparate & Dosierung")
    
    selected_meds = st.multiselect(
        "Wählen Sie Mittel aus Ihrer Datenbank:", 
        options=df_med["Produktname"].tolist()
    )

    plan_details = []
    if selected_meds:
        for med in selected_meds:
            with st.container(border=True):
                col1, col2, col3 = st.columns([2, 1, 1])
                med_info = df_med[df_med["Produktname"] == med].iloc[0]
                
                col1.write(f"**{med}** ({med_info['Hersteller']})")
                dosierung = col2.text_input(f"Indiv. Dosierung", value=med_info['Standarddosierung'], key=f"dos_{med}")
                wochen = col3.text_input(f"Dauer (Wochen)", value="4 Wochen", key=f"dur_{med}")
                anmerkung_med = st.text_input(f"Besondere Hinweise für {med}", key=f"hint_{med}")
                
                plan_details.append({
                    "Name": med,
                    "Inhalt": med_info['Inhaltsstoffe'],
                    "Dosierung": dosierung,
                    "Dauer": wochen,
                    "Hinweis": anmerkung_med
                })

    st.divider()
    notizen_besitzer = st.text_area("Abschließende Anmerkungen für den Tierhalter:", 
                                     placeholder="z.B. Bitte auf Schonkost achten, bei Verschlechterung melden...")

# --- TAB 2: DRUCKANSICHT ---
with tab2:
    # Statt HTML nutzen wir sauberes Markdown, das im Browser gedruckt werden kann
    st.header("🖨️ Zusammenfassung für den Tierhalter")
    
    # Header-Bereich
    with st.container(border=True):
        st.markdown(f"**Tier:** {data['p_name']} | **Halter:** {data['h_name']}")
        st.markdown(f"**Tierart:** {data['p_art']} | **Datum:** {data['datum']}")
        st.markdown(f"**Gewicht:** {data['p_gew']} kg")

    # Kurzauswertung
    st.markdown("### 🔍 Auswertung der Kotuntersuchung")
    col_l, col_r = st.columns(2)
    with col_l:
        st.write(f"**pH-Wert:** {data['befunde']['ph']}")
        st.write(f"**Giardien:** {data['befunde']['giardien']}")
        st.write(f"**Wurmbefund:** {', '.join(data['befunde']['wuermer']) if data['befunde']['wuermer'] else 'Negativ'}")
    with col_r:
        st.write(f"**Schleimhaut (sIgA):** {data['befunde']['siga']}")
        st.write(f"**Entzündung (Zonulin):** {data['befunde']['zonulin']}")

    # Der Plan
    st.markdown("### 💊 Ihr individueller Therapieplan")
    if plan_details:
        for p in plan_details:
            with st.expander(f"➔ {p['Name']} ({p['Dauer']})", expanded=True):
                st.write(f"**Dosierung:** {p['Dosierung']}")
                st.write(f"**Was es macht:** {p['Inhalt']}")
                if p['Hinweis']:
                    st.write(f"*Hinweis: {p['Hinweis']}*")
    else:
        st.warning("Keine Medikamente im Plan ausgewählt.")

    if notizen_besitzer:
        st.markdown("### 📝 Wichtige Hinweise")
        st.info(notizen_besitzer)

    st.divider()
    st.button("📄 Plan als PDF drucken (Strg + P nutzen)", on_click=None)
