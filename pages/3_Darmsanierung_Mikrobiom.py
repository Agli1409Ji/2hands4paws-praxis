import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- 1. DROPBOX ZUGRIFF FÜR DATENBANK-LOGIK ---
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
        return pd.DataFrame()

# --- 2. APP SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Mikrobiom-Manager", layout="wide")
st.title("🔬 Mikrobiom-Analyse & Therapieplanung")

# Datenbank laden
if 'df_darm' not in st.session_state:
    st.session_state.df_darm = load_darm_db()

tab1, tab2, tab3 = st.tabs(["📊 Befunde eingeben", "💊 Therapie-Auswahl", "📝 Therapieplan erstellen"])

# --- TAB 1: BEFUNDE ---
with tab1:
    col_t1, col_t2, col_t3 = st.columns(3)
    with col_t1:
        t_name = st.text_input("Tiername", placeholder="z.B. Luna")
        t_art = st.selectbox("Tierart", ["Hund", "Katze"])
    with col_t2:
        h_name = st.text_input("Haltername")
        t_alter = st.text_input("Alter")
    with col_t3:
        t_sex = st.selectbox("Geschlecht", ["Weiblich", "Weiblich (kastriert)", "Männlich", "Männlich (kastriert)"])

    st.divider()
    
    # Befund-Gruppen
    with st.expander("🦠 Darmmikrobiom (z.B. Enterokokken, Laktobazillen, E.coli)"):
        st.info("💡 Info: Verminderte Laktobazillen deuten oft auf ein Defizit im sauren Milieu hin.")
        c1, c2 = st.columns(2)
        m_ent = c1.selectbox("Enterococcus spp.", ["Normal", "Erhöht", "Vermindert"])
        m_lak = c2.selectbox("Lactobacillus spp.", ["Normal", "Erhöht", "Vermindert"])
        m_eco = c1.selectbox("E. coli", ["Normal", "Erhöht (Dysbiose)", "Vermindert"])
        m_clo = c2.selectbox("Clostridium spp.", ["Normal", "Erhöht (Gasbildner)", "Vermindert"])

    with st.expander("🚫 Pathogene Erreger & Entzündungen"):
        st.selectbox("Salmonellen / Campylobacter", ["Negativ", "Positiv"])
        st.number_input("Calprotectin (Entzündungswert) in µg/g", min_value=0.0, step=0.1)

    with st.expander("🪱 Parasiten & Einzeller"):
        st.multiselect("Befund Parasiten", ["Giardien", "Kokzidien", "Spulwürmer", "Hakenwürmer", "Peitschenwürmer"])

# --- TAB 2: THERAPIE-AUSWAHL ---
with tab2:
    st.subheader("Auswahl aus der Datenbank")
    if not st.session_state.df_darm.empty:
        # Auswahl der Mittel direkt aus Ihrer Dropbox-Liste
        auswahl = st.multiselect(
            "Präparate wählen", 
            options=st.session_state.df_darm["Produktname"].tolist(),
            help="Hier erscheinen alle Mittel, die Sie in Modul 1 gespeichert haben."
        )
        
        selected_data = st.session_state.df_darm[st.session_state.df_darm["Produktname"].isin(auswahl)]
        st.dataframe(selected_data[["Produktname", "Inhaltsstoffe", "Standarddosierung"]], use_container_width=True)
    else:
        st.warning("Keine Daten in der Darm-Datenbank gefunden.")

    anmerkung = st.text_area("Klinische Anmerkungen zur Therapie")

# --- TAB 3: THERAPIEPLAN (DRUCKANSICHT) ---
with tab3:
    st.subheader("Finaler Therapieplan")
    
    if t_name:
        st.markdown(f"### Therapieplan für **{t_name}**")
        st.write(f"Halter: {h_name} | Tierart: {t_art}")
        
        # Beispiel für die Dosierungs-Eingabe
        plan_daten = []
        for produkt in auswahl:
            col_p1, col_p2 = st.columns([2, 1])
            dos = col_p1.text_input(f"Dosierung für {produkt}", placeholder="z.B. 1/2 Messlöffel 2x täglich")
            dauer = col_p2.text_input(f"Dauer (Wochen)", key=f"dauer_{produkt}")
            
            # Info aus DB holen
            info = st.session_state.df_darm[st.session_state.df_darm["Produktname"] == produkt]["Anmerkungen"].values[0]
            plan_daten.append({"Mittel": produkt, "Dosierung": dos, "Dauer": dauer, "Wirkung": info})
        
        if st.button("🖨️ Therapieplan für Druck aufbereiten"):
            st.success("Plan bereit! Nutzen Sie 'Drucken' im Browser (Strg+P) für das PDF.")
            # Hier könnte man eine schicke HTML-Tabelle für den Ausdruck generieren
            for p in plan_daten:
                st.info(f"**{p['Mittel']}** ({p['Dauer']} Wochen): {p['Dosierung']}\n\n*Wirkweise: {p['Wirkung']}*")
