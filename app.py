import streamlit as st

st.set_page_config(page_title="2 HANDS 4 PAWS - Praxisportal", page_icon="🐾", layout="wide")

PRAXIS_PASSWORT = "paws2026"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def check_password():
    if st.session_state.get("password_input") == PRAXIS_PASSWORT:
        st.session_state.authenticated = True
    else:
        st.error("Falsches Praxis-Passwort.")

if not st.session_state.authenticated:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=140)
    st.title("2 HANDS 4 PAWS - Interner Praxisbereich")
    st.text_input("Bitte Praxis-Passwort eingeben:", type="password", key="password_input", on_change=check_password)
    st.stop()

st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=160)
st.title("🐾 Willkommen im Praxisportal von 2 HANDS 4 PAWS")
st.markdown("### Tierheilpraxis & Ernährungsberatung")
st.info("👈 Wählen Sie in der linken Menüleiste das gewünschte Modul aus: **🐾 Futterrechner Pro** oder **🩸 Labor-Dolmetscher**.")

