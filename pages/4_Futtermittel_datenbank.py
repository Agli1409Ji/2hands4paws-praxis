import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. DROPBOX KONFIGURATION ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'sl.u.AG-V1Y9vrjVLJP7Z3DBbAt6VkZtChNGF2EP16jCFu0dnmJUX4_bOUJVsBig-Ro-3gP-xiK-0lhfyjt2tMbllmQeoSMTtsgsQ4Z3ycfpH8u6scEqUXBAn9Ct8MR6pBErdOQy3zrKQZ7D1mZMtdeD8mFl7q9Zq0QpJby1YNX_UM8qC1FuPA7ySVo1g1MoooNapoXg4NbPvz9uX9yTpCCR7aSSOq4fqrSTclw52M0MWzDi30mUZJywC5WI0z4iXSUPRqQap1QbBzkeKCy64B13Q_W5vangZjSCwJV6zTNbDQ88FVjTbe8I4hQU3Zq-ADkZSp_TKjb0_mXJn_oZbjURtzOqCLnqQlT-GUjJ1-_q5szyKAYuYJxIk9-VZEiefgN_Xqcck7uJeO40RyOm3iBFiYvbckboXY8sw8d1T_0_gG6n80mo2VZuNo0blS9zPzJ9gm6-Cvzr43OODNYvSxrGKu-0za99khJq_kSwhUd4o2-Eq0-dQ4lpOiOa-S4ci2CKXzFA9lJEihh3Eyo3SVm0T4p0CtaraOZsF0ikKp9JunqdyMUXTRqejdq55ZMhnVAUeOPBil4NusIoABkH5XdjocXwr4Vme9MTNq86NepZpBWD5JGBZcwYVoxvFa_vwTwHpbKa62PJkZJ_OvDBdyzKHvWai84XkZvj9RjsiMrGG6sWKcyADISUJIkA91AcTKEaRc6SnOoi5GWLdZKez2W_KFzKpVAKtxd84HHlIL5zFXDjui2VgYZtv1kHi5HT5H1UDtBsNzkbSY0oOhepsEoT3RN1KC7uJMVXNA2y-XCYV-0b18F96_zWxDxWmbWiMWuuyqgMcXMPriyfYUsMFvYrLV-0V3TcSnzBv5LsosGaaMcaMxbi7geyNCrCyQaVx9O4gEc8TbrP5vE60CR56GPJb6JAQPVI8UV1TuqB3OsDxMrZGkVEje1Jghf_h9QwajBwa8pj3XDbLxkPstuYhAp8jVG4jJ8DXWwsmgoT5luFZKbgY4Gc2Q62Kcsvtz_nCiIoW9jo34A-1LxFOs28IFflP-SUdVtbM-nC7WLtYNdyqhp3BgGr3DjWPdaU7PC0JpAc-x2QcnMFJR_zwnKrlvEoUHa96nNEb2mVYvZbR2iiZ5pDaZy7HWacynLQmkFyBAB1eY3Wkf_VMM1GUnNWg7-EN4-8ZySEHcy2Wr7IWmzpfQbulmHCRoSDFLROssiHBVJa59KBaGPtQY2CgXkxzMooZ967S6dk6HTdpodBZDXNAQNjCXW4BKNCzxCArpywCua8XctyNfg8qddfPx5QCI4YFwowiMuTizQQlZagSRf35JNZkZ08EcT_2OzOASI0-D2vWne9iyWDVuoWEe6cZBpmdgysVhNxhq7sXro2AiBItRLkxWzPLbcuLG5byB8QIHLHuCRFp7O97BS3Ngr5hzRH48meYpoqIIFXXkGB_-kXg5cJ3S-ym-BfewxPfXpxngohm8tw'
FILE_PATH = '/futtermittel_datenbank.csv'

# --- 2. DROPBOX FUNKTIONEN ---
def get_dropbox_client():
    return dropbox.Dropbox(oauth2_access_token=REFRESH_TOKEN, app_key=APP_KEY, app_secret=APP_SECRET)

def load_data():
    try:
        dbx = get_dropbox_client()
        _, res = dbx.files_download(FILE_PATH)
        return pd.read_csv(BytesIO(res.content))
    except Exception as e:
        st.error(f"Fehler beim Laden: {e}")
        return pd.DataFrame()

def save_data(df):
    try:
        dbx = get_dropbox_client()
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), FILE_PATH, mode=dropbox.files.WriteMode.overwrite)
        st.success("✅ Erfolgreich in Dropbox gespeichert!")
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# --- 3. APP INTERFACE ---
st.set_page_config(page_title="Futtermittel Datenbank", layout="wide")
st.title("🌾 Futtermittel Datenbank (Live-Synchronisation)")

if 'df_futter' not in st.session_state:
    st.session_state.df_futter = load_data()

st.info("💡 Änderungen in der Tabelle unten vornehmen und danach auf 'Speichern' klicken.")

# Editor
edited_df = st.data_editor(st.session_state.df_futter, num_rows="dynamic", use_container_width=True)

if st.button("💾 Änderungen dauerhaft in Dropbox speichern"):
    save_data(edited_df)
    st.session_state.df_futter = edited_df

st.divider()
if st.button("🔄 Daten neu aus Dropbox laden"):
    st.session_state.df_futter = load_data()
    st.rerun()
