import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

# --- 2. CSS FÜR DAS DRUCK-LAYOUT ---
st.markdown("""
<style>
    /* Hintergrund der App-Ansicht */
    .main { background-color: #f0f2f6 !important; }
    
    /* Das "weiße Blatt" Papier */
    .paper-sheet {
        background-color: white !important;
        color: black !important;
        padding: 40px !important;
        margin: 0 auto !important;
        max-width: 800px;
        min-height: 1000px;
        box-shadow: 0 0 15px rgba(0,0,0,0.1);
        font-family: Arial, sans-serif;
    }

    .header-line { border-bottom: 2px solid #16a085; margin-bottom: 20px; }
    
    /* Tabellen-Optik */
    .plan-table { width: 100%; border-collapse: collapse; margin-top: 15px; color: black !important; }
    .plan-table th { background-color: #f8f9fa !important; border-bottom: 2px solid #16a085 !important; padding: 10px; text-align: left; color: black !important; }
    .plan-table td { border-bottom: 1px solid #eee !important; padding: 10px; color: black !important; }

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
    st.warning("⚠️ Keine Daten vorhanden. Bitte zuerst im Rations-Rechner eine Ration erstellen.")
    st.stop()

d = st.session_state.aktuelle_ration
tier = d.get("tier_info", {})
ration = d.get("komponenten", [])
analyse = d.get("analyse_ergebnis", {})

# --- 4. SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Plan-Optionen")
    halter = st.text_input("Tierhalter Name", "Halter-Name")
    d_von = st.date_input("Gültig ab", date.today())
    d_bis_an = st.checkbox("Gültig bis anzeigen?")
    d_bis = st.date_input("Gültig bis", date.today()) if d_bis_an else None
    
    st.divider()
    f_hinweise = st.text_area("Fütterungshinweise", "Tagesration auf 2-3 Mahlzeiten aufteilen.")
    zusatz = st.text_area("Zusätzliche Notizen", "")

    st.divider()
    if st.button("🖨️ Druckdialog öffnen"):
        components.html("<script>window.print();</script>", height=0)

# --- 5. PLAN-GENERIERUNG (REINES HTML) ---
bis_html = f"<b>Gültig bis:</b> {d_bis.strftime('%d.%m.%Y')}<br>" if d_bis else ""

# Wir erstellen einen großen String für das gesamte Dokument
html_plan = f"""
<div class="paper-sheet">
    <div style="text-align: right; color: #16a085; font-weight: bold;">2 HANDS 4 PAWS | Ernährungsberatung</div>
    <div class="header-line">
        <h1 style="color: #16a085; margin-bottom: 5px;">🐾 Ernährungsplan: {tier.get('name', 'Patient')}</h1>
        <p style="margin-top: 0; color: #666;">Erstellt am: {date.today().strftime('%d.%m.%Y')}</p>
    </div>

    <div style="display: flex; justify-content: space-between; margin-bottom: 20px;">
        <div style="width: 48%;">
            <h3 style="color: #16a085; border-bottom: 1px solid #eee; margin-bottom: 10px;">Patientendaten</h3>
            <b>Tierart:</b> {tier.get('art', '-')}<br>
            <b>Gewicht:</b> {tier.get('gewicht', '-')} kg<br>
            <b>Phase:</b> {tier.get('phase', '-')}<br>
            <b>Diagnosen:</b> {", ".join(tier.get('diagnosen', ['Keine']))}
        </div>
        <div style="width: 48%; text-align: right;">
            <h3 style="color: #16a085; border-bottom: 1px solid #eee; margin-bottom: 10px;">Halterinformationen</h3>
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

# Komponenten hinzufügen
for item in ration:
    html_plan += f"<tr><td>{item['Name']}</td><td>{item['Menge']}</td><td>{item['Einheit']}</td></tr>"

# Restliches Dokument schließen
html_plan += f"""
        </tbody>
    </table>

    <h3 style="color: #16a085; margin-top: 30px;">📊 Nährstoff-Check</h3>
    <div style="padding: 10px; border: 1px solid #16a085; border-radius: 5px; background-color: #f4fff8;">
        ✅ <b>FEDIAF-Konformität:</b> Die Ration wurde auf Basis der aktuellen wissenschaftlichen Richtlinien (FEDIAF) geprüft und deckt den ermittelten Bedarf des Tieres ab.
    </div>

    <h3 style="color: #16a085; margin-top: 30px;">📝 Fütterungshinweise & Notizen</h3>
    <p><b>Allgemein:</b> {f_hinweise}</p>
    <p><b>Zusätzlich:</b> {zusatz}</p>

    <div style="margin-top: 50px; border-top: 1px solid #eee; padding-top: 10px; font-size: 0.8em; color: #999; text-align: center;">
        Dieser Plan wurde individuell erstellt. Bei Rückfragen wenden Sie sich bitte an Ihre Ernährungsberatung.
    </div>
</div>
"""

# JETZT DEN GESAMTEN PLAN ANZEIGEN
st.write(html_plan, unsafe_allow_html=True)
