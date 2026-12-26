import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION ---
# Diese Daten bleiben fest hinterlegt
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
# Der Refresh-Token sorgt dafür, dass die App sich immer neue Schlüssel holen kann
REFRESH_TOKEN = 'sl.u.AG-V1Y9vrjVLJP7Z3DBbAt6VkZtChNGF2EP16jCFu0dnmJUX4_bOUJVsBig-Ro-3gP-xiK-0lhfyjt2tMbllmQeoSMTtsgsQ4Z3ycfpH8u6scEqUXBAn9Ct8MR6pBErdOQy3zrKQZ7D1mZMtdeD8mFl7q9Zq0QpJby1YNX_UM8qC1FuPA7ySVo1g1MoooNapoXg4NbPvz9uX9yTpCCR7aSSOq4fqrSTclw52M0MWzDi30mUZJywC5WI0z4iXSUPRqQap1QbBzkeKCy64B13Q_W5vangZjSCwJV6zTNbDQ88FVjTbe8I4hQU3Zq-ADkZSp_TKjb0_mXJn_oZbjURtzOqCLnqQlT-GUjJ1-_q5szyKAYuYJxIk9-VZEiefgN_Xqcck7uJeO40RyOm3iBFiYvbckboXY8sw8d1T_0_gG6n80mo2VZuNo0blS9zPzJ9gm6-Cvzr43OODNYvSxrGKu-0za99khJq_kSwhUd4o2-Eq0-dQ4lpOiOa-S4ci2CKXzFA9lJEihh3Eyo3SVm0T4p0CtaraOZsF0ikKp9JunqdyMUXTRqejdq55ZMhnVAUeOPBil4NusIoABkH5XdjocXwr4Vme9MTNq86NepZpBWD5JGBZcwYVoxvFa_vwTwHpbKa62PJkZJ_OvDBdyzKHvWai84XkZvj9RjsiMrGG6sWKcyADISUJIkA91AcTKEaRc6SnOoi5GWLdZKez2W_KFzKpVAKtxd84HHlIL5zFXDjui2VgYZtv1kHi5HT5H1UDtBsNzkbSY0oOhepsEoT3RN1KC7uJMVXNA2y-XCYV-0b18F96_zWxDxWmbWiMWuuyqgMcXMPriyfYUsMFvYrLV-0V3TcSnzBv5LsosGaaMcaMxbi7geyNCrCyQaVx9O4gEc8TbrP5vE60CR56GPJb6JAQPVI8UV1TuqB3OsDxMrZGkVEje1Jghf_h9QwajBwa8pj3XDbLxkPstuYhAp8jVG4jJ8DXWwsmgoT5luFZKbgY4Gc2Q62Kcsvtz_nCiIoW9jo34A-1LxFOs28IFflP-SUdVtbM-nC7WLtYNdyqhp3BgGr3DjWPdaU7PC0JpAc-x2QcnMFJR_zwnKrlvEoUHa96nNEb2mVYvZbR2iiZ5pDaZy7HWacynLQmkFyBAB1eY3Wkf_VMM1GUnNWg7-EN4-8ZySEHcy2Wr7IWmzpfQbulmHCRoSDFLROssiHBVJa59KBaGPtQY2CgXkxzMooZ967S6dk6HTdpodBZDXNAQNjCXW4BKNCzxCArpywCua8XctyNfg8qddfPx5QCI4YFwowiMuTizQQlZagSRf35JNZkZ08EcT_2OzOASI0-D2vWne9iyWDVuoWEe6cZBpmdgysVhNxhq7sXro2AiBItRLkxWzPLbcuLG5byB8QIHLHuCRFp7O97BS3Ngr5hzRH48meYpoqIIFXXkGB_-kXg5cJ3S-ym-BfewxPfXpxngohm8tw'
FILE_PATH = '/futtermittel_datenbank.csv'

# --- 2. DROPBOX LOGIK ---
def get_dropbox_client():
    # Nutzt Refresh-Token für dauerhafte Autorisierung
    return dropbox.Dropbox(
        oauth2_access_token=REFRESH_TOKEN, 
        app_key=APP_KEY, 
        app_secret=APP_SECRET
    )

def load_data():
    try:
        dbx = get_dropbox_client()
        _, res = dbx.files_download(FILE_PATH)
        df = pd.read_csv(BytesIO(res.content))
        return df
    except Exception as e:
        st.error(f"Fehler beim Laden der Datei: {e}")
        # Falls Datei nicht existiert, leeres DF mit Spaltenstruktur
        return pd.DataFrame(columns=["Kategorie", "Name", "Energie_kcal", "Protein_g", "Fett_g", "Calcium_mg", "Phosphor_mg"])

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Änderungen erfolgreich in Dropbox gespeichert!")
        st.balloons()
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="Futtermittel-Datenbank", layout="wide")
st.title("🌾 Futtermittel-Datenbank")
st.markdown("Verwalten Sie Ihre Futtermittel direkt in der App. Alle Änderungen werden sofort mit Ihrer Dropbox synchronisiert.")

# Daten initial laden
if 'df_futter' not in st.session_state:
    st.session_state.df_futter = load_data()

# Editor anzeigen
# num_rows="dynamic" erlaubt das Hinzufügen/Löschen von Zeilen
edited_df = st.data_editor(
    st.session_state.df_futter, 
    num_rows="dynamic", 
    use_container_width=True,
    key="futter_editor"
)

# Buttons für Aktionen
col1, col2 = st.columns(2)
with col1:
    if st.button("💾 Änderungen dauerhaft in Dropbox speichern"):
        # Daten im Session State aktualisieren und hochladen
        st.session_state.df_futter = edited_df
        save_data(edited_df)

with col2:
    if st.button("🔄 Daten neu aus Dropbox laden"):
        # Erzwingt ein Neuladen vom Server
        st.session_state.df_futter = load_data()
        st.rerun()

st.divider()
st.caption("Hinweis: Nach dem Speichern kann es einen Moment dauern, bis die Dropbox-Software auf Ihrem PC die Datei lokal aktualisiert.")
