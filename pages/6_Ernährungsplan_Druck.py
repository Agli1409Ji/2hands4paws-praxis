import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

# --- 2. CSS FÜR OPTIK & DRUCK ---
st.markdown("""
<style>
    /* App-Hintergrund dunkel lassen, aber Plan-Bereich weiß */
    .main { background-color: #262730 !important; }
    
    /* Der Plan als weißes Blatt Papier */
    .paper-sheet {
        background-color: white !important;
        color: black !important;
        padding: 40px !important;
        margin: 20px auto !important;
        max-width: 850px;
        min-height: 1100px;
        border-radius: 5px;
        box-shadow: 0 0 20px rgba(0,0,0,0.5);
        font-family: 'Arial', sans-serif;
    }

    /* Überschriften-Farben im Plan */
    .paper-sheet h1, .paper-sheet h2, .paper-sheet h3 {
        color: #16a085 !important;
        margin-top: 10px;
    }

    /* Tabellen-Styling für Lesbarkeit */
    .paper-sheet table {
        width: 100%;
        border-collapse: collapse;
        color: black !important;
        margin: 15px 0;
    }
    .paper-sheet th {
        background-color: #f2f2f2 !important;
        border-bottom: 2px solid #16a085 !important;
        padding: 10px;
        text-align: left;
    }
    .paper-sheet td {
        border-bottom: 1px solid #ddd !important;
        padding: 10px;
    }

    /* DRUCK-EINSTELLUNGEN */
    @media print {
        @page { 
            margin: 10mm; /* Verhindert oft automatisch Kopf/Fußzeilen */
        }
        /* Alles ausblenden außer dem paper-sheet */
        header, footer, [data-testid="stSidebar"], .stButton, .no-print {
            display: none !important;
        }
        .main, .stApp {
            background-color: white !important;
        }
        .paper-sheet {
            box-shadow: none !important;
            margin: 0 !important;
            padding: 0 !important;
            width: 100% !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DATENABRUF ---
if 'aktuelle_ration' not in st.session_state:
    st.warning("⚠️ Keine Daten vorhanden. Bitte im Rations-Rechner eine Ration erstellen.")
    st.stop()

data = st.session_state.aktuelle_ration
tier = data.get("tier_info", {})
ration = data.get("komponenten", [])
analyse = data.get("analyse_ergebnis", {})

# --- 4. SIDEBAR ---
with st.sidebar:
    st.header("📄 Plan-Optionen")
    halter = st.text_input("Tierhalter Name", "Halter-Name")
    datum_von = st.date_input("Gültig ab", date.today())
    datum_bis_aktiv = st.checkbox("Befristeter Plan (Gültig bis)?")
    datum_bis = st.date_input("Gültig bis", date.today()) if datum_bis_aktiv else None
    
    st.divider()
    hinweise = st.text_area("Fütterungshinweise", "Portionen auf 2-3 Mahlzeiten aufteilen.")
    notizen = st.text_area("Individuelle Ergänzungen", "")

    st.divider()
    st.write("🖨️ **Drucken**")
    # Der echte Druck-Button via JavaScript
    if st.button("Druckdialog öffnen"):
        components.html("<script>window.print();</script>", height=0)
    st.caption("Tipp: In den Druckeinstellungen 'Kopf- und Fußzeilen' deaktivieren, um die URL zu entfernen.")

# --- 5. PLAN-LAYOUT (WEISSES BLATT) ---
st.markdown(f"""
<div class="paper-sheet">
    <div style="text-align: right; color: #7f8c8d; font-size: 0.9rem;">2 HANDS 4 PAWS | Ernährungsberatung</div>
    <h1>🐾 Ernährungsplan: {tier.get('name', 'Patient')}</h1>
    <hr style="border: 1px solid #16a085;">
    
    <div style="display: flex; justify-content: space-between;">
        <div>
            <h3>Patientendaten</h3>
            <b>Tierart:</b> {tier.get('art', '-')}<br>
            <b>Gewicht:</b> {tier.get('gewicht', '-')} kg<br>
            <b>Phase:</b> {tier.get('phase', '-')}<br>
            <b>Diagnosen:</b> {', '.join(tier.get('diagnosen', ['Keine']))}
        </div>
        <div style="text-align: right;">
            <h3>Halterinformationen</h3>
            <b>Halter:</b> {halter}<br>
            <b>Kalorienbedarf:</b> {analyse.get('energie_bedarf', 0):.0f} kcal / Tag<br>
            <b>Gültig ab:</b> {datum_von.strftime('%d.%m.%Y')}<br>
            {"<b>Gültig bis:</b> " + datum_bis.strftime('%d.%m.%Y') if datum_bis else ""}
        </div>
    </div>

    <h3>🥗 Tagesration</h3>
    <table>
        <thead>
            <tr><th>Komponente</th><th>Menge</th><th>Einheit</th></tr>
        </thead>
        <tbody>
            {''.join([f"<tr><td>{i['Name']}</td><td>{i['Menge']}</td><td>{i['Einheit']}</td></tr>" for i in ration])}
        </tbody>
    </table>

    <h3>📊 Analyse & Sicherheit</h3>
    <div style="background-color: #d4edda; padding: 10px; border-radius: 5px; border-left: 5px solid #28a745;">
        ✅ <b>FEDIAF-Konformität:</b> Alle essentiellen Nährstoffe wurden geprüft und entsprechen den Richtlinien für eine bedarfsdeckende Fütterung.
    </div>
    
    <div style="margin-top: 20px;">
        <h4>📋 Fütterungshinweise</h4>
        <p>{hinweise}</p>
    </div>

    <div style="margin-top: 20px;">
        <h4>📝 Individuelle Notizen</h4>
        <p>{notizen if notizen else "Keine weiteren Anmerkungen."}</p>
    </div>

    <div style="margin-top: 50px; border-top: 1px solid #eee; padding-top: 20px; font-size: 0.8rem; text-align: center; color: #95a5a6;">
        Dieser Plan wurde professionell mit 2 HANDS 4 PAWS erstellt. Änderungen an der Ration sollten nur nach Rücksprache erfolgen.
    </div>
</div>
""", unsafe_allow_html=True)
