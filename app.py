import streamlit as st

# Seitenkonfiguration
st.set_page_config(
    page_title="2 HANDS 4 PAWS - Praxisportal",
    page_icon="🐾",
    layout="wide"
)

# Styling im Praxis-Design
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 25px; }
    
    .praxis-card {
        background-color: #f8fbfb;
        border: 2px solid #16a085;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        color: #2c3e50;
    }
    .praxis-card h3 { color: #16a085; margin-top: 0; }
    .praxis-card p { color: #34495e; font-size: 0.95rem; line-height: 1.5; }
    
    div.stButton > button {
        width: 100%;
        background-color: #16a085 !important;
        color: white !important;
        font-size: 1.1rem !important;
        font-weight: bold !important;
        padding: 12px 20px !important;
        border-radius: 8px !important;
        border: none !important;
    }
    div.stButton > button:hover {
        background-color: #117a65 !important;
    }
</style>
""", unsafe_allow_html=True)

# Praxis-Header mit Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=140)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Digitales Praxisportal</div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown("#### Bitte wählen Sie das gewünschte Praxis-Modul:")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="praxis-card">
        <h3>🐾 Futter- & Diätkalkulator Pro</h3>
        <p>
            Professionelle Rationsberechnung nach FEDIAF / Futtermedicus-Standard für Hunde und Katzen.
            Inklusive Bedarfsanalyse, Erkrankungsfiltern (Niere, Leber, Pankreas, IBD, etc.) und Datenbank.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🐾 Futterrechner öffnen", key="btn_futter"):
        try:
            st.switch_page("pages/1_Futterrechner.py")
        except Exception:
            try:
                st.switch_page("1_Futterrechner.py")
            except Exception as e:
                st.error(f"Fehler beim Öffnen: {e}")

with col2:
    st.markdown("""
    <div class="praxis-card">
        <h3>🩸 Labor- & Blutbild-Dolmetscher</h3>
        <p>
            Analyse geriatrischer Profile (Idexx/Laboklin), Organachsen, CRP, SAA, T3/T4/TSH, PLI/TLI.
            Inklusive verständlichem Halterbericht und naturheilkundlichen Therapiebegleitungen.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🩸 Labor-Dolmetscher öffnen", key="btn_labor"):
        try:
            st.switch_page("pages/2_Labor_Dolmetscher.py")
        except Exception:
            try:
                st.switch_page("2_Labor_Dolmetscher.py")
            except Exception as e:
                st.error(f"Fehler beim Öffnen: {e}")

st.markdown("<br><br>", unsafe_allow_html=True)
st.caption("Weitere Module in Vorbereitung: 🌿 Phyto-, Moor- & Mykotherapie • ⚖️ Kot- & Darmsanierungs-Manager • 🦴 KI-Gangbildanalyse")
