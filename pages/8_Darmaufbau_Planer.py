import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- 1. DATENBANK ZUGRIFF ---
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

# --- 2. SETUP ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Therapieplaner", layout="wide")

if 'df_darm' not in st.session_state:
    st.session_state.df_darm = load_darm_db()

st.title("📋 Darmaufbau-Plan für Tierhalter")

# Überprüfung, ob Patientendaten aus Modul 7 vorhanden sind
p_name = st.session_state.get('p_name', "das Tier")

tab1, tab2 = st.tabs(["📝 Befund-Erklärung & Auswahl", "🖨️ Therapieplan & Druckvorschau"])

# --- TAB 1: ERKLÄRUNG & AUSWAHL ---
with tab1:
    st.subheader(f"Individuelle Auswertung für {p_name}")
    st.info("Hier übersetzen wir den Fachbefund in verständliche Worte für den Halter.")
    
    col1, col2 = st.columns(2)
    with col1:
        auswertung_text = st.text_area("Zusammenfassende Beurteilung für den Halter", 
            value=f"Bei der Untersuchung von {p_name} wurden Abweichungen im Bereich der Darmflora und der Schleimhautbarriere festgestellt. "
                  "Der folgende Plan zielt darauf ab, das Milieu zu stabilisieren und die guten Bakterien zu fördern.", height=150)
    
    with col2:
        st.write("**Präparate aus Ihrer Datenbank wählen:**")
        if not st.session_state.df_darm.empty:
            ausgewaehlte_mittel = st.multiselect(
                "Mittel hinzufügen", 
                options=st.session_state.df_darm["Produktname"].tolist()
            )
        else:
            st.warning("Bitte zuerst Daten in der Darm-Datenbank (Modul 1) hinterlegen.")

    st.divider()
    st.subheader("Phasen-Details festlegen")
    
    # Detail-Eingabe für jedes gewählte Mittel
    plan_details = []
    if ausgewaehlte_mittel:
        for mittel in ausgewaehlte_mittel:
            with st.expander(f"⚙️ Einstellung für: {mittel}", expanded=True):
                c1, c2, c3 = st.columns([2, 2, 3])
                dosis = c1.text_input(f"Dosierung", key=f"dos_{mittel}", placeholder="z.B. 1/2 ML 2x tägl.")
                dauer = c2.text_input(f"Dauer", key=f"dau_{mittel}", placeholder="z.B. 4 Wochen")
                anm = c3.text_input(f"Besonderheit", key=f"anm_{mittel}", placeholder="z.B. einschleichen, ins Futter")
                
                # Info aus DB ziehen
                db_info = st.session_state.df_darm[st.session_state.df_darm["Produktname"] == mittel].iloc[0]
                plan_details.append({
                    "Mittel": mittel,
                    "Was es bewirkt": db_info["Anmerkungen"],
                    "Dosierung": dosis,
                    "Zeitraum": dauer,
                    "Anmerkung": anm
                })

# --- TAB 2: DRUCKVORSCHAU ---
with tab2:
    st.subheader("Druckvorschau Therapieplan")
    
    # Der eigentliche Briefkopf
    plan_html = f"""
    <div style="padding: 20px; border: 1px solid #ccc; border-radius: 10px; background-color: #f9f9f9; color: #333;">
        <h2 style="color: #2e5e4e;">🐾 Therapieplan: Darmflora-Aufbau</h2>
        <p><b>Patient:</b> {p_name} &nbsp;&nbsp;&nbsp; <b>Datum:</b> {pd.Timestamp.now().strftime('%d.%m.%Y')}</p>
        <hr>
        <h4>Diagnose-Zusammenfassung:</h4>
        <p>{auswertung_text}</p>
        <table style="width: 100%; border-collapse: collapse;">
            <tr style="background-color: #2e5e4e; color: white;">
                <th style="padding: 10px; border: 1px solid #ddd;">Mittel</th>
                <th style="padding: 10px; border: 1px solid #ddd;">Wirkung</th>
                <th style="padding: 10px; border: 1px solid #ddd;">Dosierung</th>
                <th style="padding: 10px; border: 1px solid #ddd;">Zeitraum</th>
            </tr>
    """
    
    for item in plan_details:
        plan_html += f"""
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>{item['Mittel']}</b></td>
                <td style="padding: 10px; border: 1px solid #ddd; font-size: 0.9em;">{item['Was es bewirkt']}</td>
                <td style="padding: 10px; border: 1px solid #ddd;">{item['Dosierung']}</td>
                <td style="padding: 10px; border: 1px solid #ddd;">{item['Zeitraum']}<br><small>{item['Anmerkung']}</small></td>
            </tr>
        """
    
    plan_html += """
        </table>
        <br>
        <p style="font-size: 0.8em; color: #666;"><i>Hinweis: Dieser Plan wurde individuell für Ihr Tier erstellt. Bei Verschlechterung des Zustands bitte Rücksprache halten.</i></p>
    </div>
    """
    
    st.markdown(plan_html, unsafe_allow_html=True)
    
    st.divider()
    st.button("🖨️ Drucken (Browser-Druck nutzen: Strg+P)")
    st.caption("Tipp: Nutzen Sie 'Drucken' und wählen Sie 'Als PDF speichern', um den Plan digital zu versenden.")
