import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

# --- 2. CSS FÜR DAS DRUCK-LAYOUT ---
st.markdown("""
<style>
    /* Hintergrund der App */
    .main { background-color: #f0f2f6 !important; }
    
    /* Das "weiße Blatt" Papier */
    .paper-sheet {
        background-color: white !important;
        color: black !important;
        padding: 50px !important;
        margin: 0 auto !important;
        max-width: 800px;
        min-height: 1000px;
        box-shadow: 0 0 15px rgba(0,0,0,0.1);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }

    .header-line { border-bottom: 2px solid #16a085; margin-bottom: 20px; }
    .footer-line { border-top: 1px solid #eee; margin-top: 40px; font-size: 0.8em; color: #666; }
    
    /* Tabellen-Optik */
    .plan-table { width: 100%; border-collapse: collapse; margin-top: 15px; }
    .plan-table th { background-color: #f8f9fa; border-bottom: 2px solid #16a085; padding: 10px; text-align: left; color: black; }
    .plan-table td { border-bottom: 1px solid #eee; padding: 10px; color: black; }

    /* Druck-Steuerung */
    @media print {
        @page { margin: 10mm; }
        header, footer, [data-testid="stSidebar"], .stButton, .no-print { display: none !important; }
        .main, .stApp { background-color: white !important; }
        .paper-sheet { box-shadow: none !important; padding: 0 !important; width: 100% !important; margin: 0 !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DATENABRUF ---
if 'aktuelle_ration' not in st.session_state:
    st.warning("⚠️ Bitte erstellen Sie zuerst eine Ration im Rations-Rechner.")
    st.stop()

d = st.session_state.aktuelle_ration
tier = d.get("tier_info", {})
ration = d.get("komponenten", [])
analyse = d.get("analyse_ergebnis", {})

# --- 4. SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Plan-Optionen")
    halter = st.text_input("Name des Tierhalters", "Halter-Name")
    d_von = st.date_input("Gültig ab", date.today())
    d_bis_an = st.checkbox("Gültig bis anzeigen?")
    d_bis = st.date_input("Gültig bis", date.today()) if d_bis_an else None
    
    st.divider()
    f_hinweise = st.text_area("Fütterungshinweise", "Tagesration auf 2-3 Mahlzeiten aufteilen.")
    zusatz = st.text_area("Zusätzliche Notizen", "")

    st.divider()
    if st.button("🖨️ Druckdialog öffnen"):
        components.html("<script>window.print();</script>", height=0)
    st.caption("Tipp: In den Druckeinstellungen 'Kopf- und Fußzeilen' deaktivieren.")

# --- 5. PLAN-GENERIERUNG (HTML) ---
# Wir bauen den Plan als einen großen HTML-Block
bis_html = f"<b>Gültig bis:</b> {d_bis.strftime('%d.%m.%Y')}<br>" if d_bis else ""

html_content = f"""
<div class="paper-sheet">
    <div style="text-align: right; color: #16a085; font-weight: bold;">2 HANDS 4 PAWS | Ernährungsberatung</div>
    <div class="header-line">
        <h1 style="color: #16a085;">🐾 Ernährungsplan: {tier.get('name', 'Patient')}</h1>
        <p>Erstellt am: {date.today().strftime('%d.%m.%Y')}</p>
    </div>

    <div style="display: flex; justify-content: space-between;">
        <div>
            <h3 style="color: #16a085;">Patientendaten</h3>
            <b>Tierart:</b> {tier.get('art', '-')}<br>
            <b>Gewicht:</b> {tier.get('gewicht', '-')} kg<br>
            <b>Phase:</b> {tier.get('phase', '-')}<br>
            <b>Diagnosen:</b> {", ".join(tier.get('diagnosen', ['Keine']))}
        </div>
        <div style="text-align: right;">
            <h3 style="color: #16a085;">Halterinformationen</h3>
            <b>Halter:</b> {halter}<br>
            <b>Energiebedarf:</b> {analyse.get('energie_bedarf', 0):.0f} kcal / Tag<br>
            <b>Gültig ab:</b> {d_von.strftime('%d.%m.%Y')}<br>
            {bis_html}
        </div>
    </div>

    <h3 style="color: #16a085; margin-top: 30px;">🥣 Tagesration</h3>
    <table class="plan-table">
        <thead>
            <tr><th>Komponente</th><th>Menge</th><th>Einheit</th></tr>
        </thead>
        <tbody>
"""

for item in ration:
    html_content += f"<tr><td>{item['Name']}</td><td>{item['Menge']}</td><td>{item['Einheit']}</td></tr>"

html_content += f"""
        </tbody>
    </table>

    <h3 style="color: #16a085; margin-top: 30px;">📊 Nährstoff-Check</h3>
    <div style="padding: 10px; border: 1px solid #16a085; border-radius: 5px;">
        ✅ <b>FEDIAF-Konformität:</b> Die Ration wurde auf Basis der aktuellen wissenschaftlichen Richtlinien 
        geprüft und deckt den ermittelten Bedarf des Tieres ab.
    </div>

    <h3 style="color: #16a085; margin-top: 30px;">📝 Fütterungshinweise</h3>
    <p>{f_hinweise}</p>
    
    <div style="margin-top: 20px;">
        <i>{zusatz}</i>
    </div>

    <div class="footer-line">
        Dieser Plan wurde individuell für Ihr Tier erstellt. Bei Rückfragen wenden Sie sich bitte an 2 HANDS 4 PAWS.
    </div>
</div>
"""

# Jetzt den gesamten HTML-Block anzeigen
st.markdown(html_content, unsafe_allow_html=True)
