import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- 1. DROPBOX LOGIK ---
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

# --- 2. SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Mikrobiom-Manager", layout="wide")

if 'df_darm' not in st.session_state:
    st.session_state.df_darm = load_darm_db()

st.title("🔬 Klinischer Mikrobiom-Manager")

tab1, tab2, tab3 = st.tabs(["📊 Befunde eingeben", "💊 Therapie-Auswahl", "📝 Therapieplan erstellen"])

# --- TAB 1: BEFUNDE ---
with tab1:
    # Patientendaten
    st.subheader("📋 Patientendaten")
    c1, c2, c3, c4 = st.columns(4)
    t_name = c1.text_input("Tiername")
    h_name = c2.text_input("Haltername")
    t_art = c3.selectbox("Tierart", ["Hund", "Katze"])
    t_sex = c4.selectbox("Geschlecht", ["Weiblich", "Weiblich (kastriert)", "Männlich", "Männlich (kastriert)"])
    
    c1, c2 = st.columns(2)
    t_alter = c1.text_input("Alter (z.B. 5 Jahre)")
    labor = c2.selectbox("Labor", ["Enterosan", "Laboklin", "Vetscreen", "Sonstige"])

    st.divider()

    # Enterosan & Co Parameter Gruppen
    exp1 = st.expander("🦠 Obligate Darmflora (Mikrobiom)")
    with exp1:
        col1, col2, col3 = st.columns(3)
        ph_wert = col1.number_input("pH-Wert Stuhl", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
        if ph_wert > 7.0: st.warning("Zu alkalisch: Hinweis auf Dysbiose oder Proteinüberschuss.")
        
        st.write("**Aerobe Flora:**")
        ent_spp = col1.selectbox("Enterococcus spp.", ["Normal", "Erhöht", "Vermindert"])
        if ent_spp == "Vermindert": st.info("Info: Mangel an Enterokokken schwächt die lokale Immunabwehr.")
        eco_spp = col2.selectbox("E. coli", ["Normal", "Erhöht", "Vermindert"])
        
        st.write("**Anaerobe Flora:**")
        lak_spp = col1.selectbox("Lactobacillus spp.", ["Normal", "Erhöht", "Vermindert"])
        if lak_spp == "Vermindert": st.info("Info: Hinweis auf instabiles Laktobazillen-Milieu (Ansäuerung fehlt).")
        bif_spp = col2.selectbox("Bifidobacterium spp.", ["Normal", "Erhöht", "Vermindert"])
        bact_spp = col3.selectbox("Bacteroides spp.", ["Normal", "Erhöht", "Vermindert"])

    exp2 = st.expander("🧪 Schleimhautimmunität & Entzündung (Enterosan/Laboklin)")
    with exp2:
        c1, c2, c3 = st.columns(3)
        siga = c1.selectbox("sekretorisches IgA (sIgA)", ["Normal", "Stark erhöht", "Erhöht", "Vermindert", "Stark vermindert"])
        if "vermindert" in siga.lower(): st.warning("Schleimhautimmunität erschöpft (Leaky Gut Risiko).")
        
        calpro = c2.selectbox("Calprotectin", ["Normal", "Erhöht"])
        if calpro == "Erhöht": st.error("Hinweis auf aktives Entzündungsgeschehen im Darm.")
        
        zonulin = c3.selectbox("Zonulin", ["Normal", "Erhöht"])
        if zonulin == "Erhöht": st.error("Marker für gesteigerte Durchlässigkeit (Leaky Gut).")
        
        a1a = c1.selectbox("Alpha-1-Antitrypsin", ["Normal", "Erhöht"])

    exp3 = st.expander("🥩 Verdauungsrückstände (Malassimilation)")
    with exp3:
        c1, c2, c3, c4 = st.columns(4)
        fett = c1.selectbox("Fett im Stuhl", ["Normal", "Erhöht"])
        protein = c2.selectbox("Eiweiß im Stuhl", ["Normal", "Erhöht"])
        staerke = c3.selectbox("Stärke im Stuhl", ["Normal", "Erhöht"])
        zucker = c4.selectbox("Zucker (reduzierende Subst.)", ["Normal", "Erhöht"])
        if any(x == "Erhöht" for x in [fett, protein, staerke]): st.info("Hinweis auf Exokrine Pankreasinsuffizienz (EPI) oder mangelnde Kautätigkeit.")

    exp4 = st.expander("🪱 Pathogene Keime & Parasiten")
    with exp4:
        c1, c2 = st.columns(2)
        patho = c1.multiselect("Pathogene Erreger", ["Clostridium perfringens (Toxine)", "Salmonellen", "Campylobacter", "Yersinien"])
        para = c2.multiselect("Parasiten / Einzeller", ["Giardien", "Kokzidien", "Kryptosporidien", "Wurmeier"])

# --- TAB 2: THERAPIE-AUSWAHL ---
with tab2:
    st.subheader("💊 Präparate aus Ihrer Datenbank wählen")
    if not st.session_state.df_darm.empty:
        auswahl = st.multiselect(
            "Wählen Sie die Mittel für den Therapieplan:", 
            options=st.session_state.df_darm["Produktname"].tolist()
        )
        
        selected_data = st.session_state.df_darm[st.session_state.df_darm["Produktname"].isin(auswahl)]
        if not selected_data.empty:
            st.write("### Ausgewählte Mittel - Details:")
            st.table(selected_data[["Produktname", "Inhaltsstoffe", "Standarddosierung", "Anmerkungen"]])
    else:
        st.warning("⚠️ Darmaufbau-Datenbank ist leer. Bitte in Modul 1 Daten pflegen.")

    therapie_notiz = st.text_area("Zusätzliche klinische Anmerkungen (z.B. Fütterungshinweise)")

# --- TAB 3: THERAPIEPLAN ---
with tab3:
    st.subheader("📝 Finaler Therapieplan & Druckansicht")
    
    if t_name and auswahl:
        # Erstellung der Eingabefelder für den Plan
        plan_details = {}
        for produkt in auswahl:
            st.markdown(f"**Plan für {produkt}:**")
            c1, c2 = st.columns(2)
            dosis = c1.text_input(f"Individuelle Dosierung ({produkt})", placeholder="z.B. 1/2 Messlöffel 2x tägl.")
            dauer = c2.text_input(f"Dauer ({produkt})", placeholder="z.B. 4 Wochen")
            plan_details[produkt] = {"dosis": dosis, "dauer": dauer}

        st.divider()
        
        # Die Druckansicht
        plan_html = f"""
        <div style="padding:20px; border:2px solid #2c3e50; border-radius:10px; background-color: #f8f9fa;">
            <h2 style="color:#2c3e50; text-align:center;">Therapieplan: Darmsanierung</h2>
            <hr>
            <p><strong>Tier:</strong> {t_name} ({t_art}) | <strong>Halter:</strong> {h_name}</p>
            <p><strong>Befund-Zusammenfassung:</strong> Fokus auf {labor}-Ergebnisse.</p>
            <table style="width:100%; border-collapse: collapse;">
                <tr style="background-color:#2c3e50; color:white;">
                    <th style="padding:10px; text-align:left;">Präparat</th>
                    <th style="padding:10px; text-align:left;">Dosierung</th>
                    <th style="padding:10px; text-align:left;">Dauer</th>
                </tr>
        """
        
        for prod in auswahl:
            info = st.session_state.df_darm[st.session_state.df_darm["Produktname"] == prod].iloc[0]
            plan_html += f"""
                <tr>
                    <td style="padding:10px; border-bottom:1px solid #ddd;"><strong>{prod}</strong><br><small>{info['Anmerkungen']}</small></td>
                    <td style="padding:10px; border-bottom:1px solid #ddd;">{plan_details[prod]['dosis']}</td>
                    <td style="padding:10px; border-bottom:1px solid #ddd;">{plan_details[prod]['dauer']}</td>
                </tr>
            """
        
        plan_html += f"""
            </table>
            <br>
            <p><strong>Wichtige Hinweise:</strong> {therapie_notiz}</p>
            <hr>
            <p style="text-align:center; font-size:10px;">Erstellt mit 2 HANDS 4 PAWS - Mikrobiom-Manager</p>
        </div>
        """
        
        st.markdown(plan_html, unsafe_allow_html=True)
        
        if st.button("🖨️ Therapieplan fertiggestellt"):
            st.success("Plan kann jetzt über die Browser-Druckfunktion (Strg+P) gedruckt werden.")
    else:
        st.info("Bitte geben Sie einen Tiernamen ein und wählen Sie mindestens ein Präparat in Tab 2.")
