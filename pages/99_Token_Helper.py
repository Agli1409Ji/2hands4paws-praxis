import streamlit as st
import requests

st.title("🔑 Dropbox Token Generator")

# Ihre Daten sind hier schon eingetragen
app_key = 'c3fy03n6j1fv0sn'
app_secret = 'nd0goiztd27puke'
auth_code = st.text_input("Fügen Sie hier den Code von Dropbox ein (DZbfgc...):")

if st.button("Dauerhaften Refresh-Token generieren"):
    if auth_code:
        data = {
            'code': auth_code.strip(),
            'grant_type': 'authorization_code',
        }
        response = requests.post(
            'https://api.dropbox.com/oauth2/token',
            data=data,
            auth=(app_key, app_secret),
        )
        st.write("Antwort vom Server:")
        st.json(response.json())
    else:
        st.error("Bitte zuerst den Code eingeben!")
