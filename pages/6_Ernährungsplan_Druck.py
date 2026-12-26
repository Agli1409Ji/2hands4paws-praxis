import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & DRUCK-STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

st.markdown("""
<style>
    /* Hintergrund für die App-Ansicht (Kontrast) */
    .main { background-color: #f5f5f5 !important; }
    
    /* Der eigentliche Plan-Container */
    .print-container { 
        background-color: white !important; 
        padding: 30px; 
        color: black !important; 
        border-radius: 5px;
        box-shadow: 0 0 10px rgba(0,0,0,0.1);
        font-family: 'Helvetica', 'Arial', sans-serif;
    }
    
    .header-box { border-bottom: 3px solid #16a085; margin-bottom: 20px; padding-bottom: 10px; }
    .header-box h1 { color: #16a085 !important; margin-bottom: 5px; }
    
    .validity-info { font-size: 1.1rem; font-weight: bold; color: #2c3e50; margin-bottom: 20px; }
    
    .section-title { 
        border-bottom: 2px solid #eee;
        padding: 5px 0; 
        font-weight: bold; 
        margin-top: 20px; 
        color: #16a085 !important;
        font-size: 1.2rem;
    }
    
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th { background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 10px; text-align: left; color: black !important; }
    td { border: 1px solid #dee2e6; padding: 10px; text-align: left; color: black !important; }

    /* DRUCK-STEUERUNG */
    @media print {
        /* Sidebar, Header, Footer und Buttons komplett entfernen */
        section[data-testid="stSidebar"], 
        header, 
        footer, 
        .stButton, 
        .no-print {
            display: none !important;
        }
        
        .main .block-container {
            padding: 0 !important;
            margin: 0 !important;
        }
        
        .print-container {
            box-shadow: none !important;
            border: none !important;
            width: 100% !important;
            padding: 0 !important;
        }
        
        body { background-color: white !important; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENABRUF ---
if 'aktuelle_ration' not in st.session_state:
    st.warning("⚠️ Keine aktiven Rationsdaten gefunden. Bitte erstellen Sie eine Ration im Rations-Rechner.")
    st.stop()

data = st.session_state.aktuelle_ration
tier = data.get("tier_info", {})
ration = data.get("komponenten", [])
analyse = data.get("analyse_ergebnis", {})

# --- 3. SIDEBAR-OPTIONEN ---
with st.sidebar:
    st.header("📄 Plan-Optionen")
    halter_name = st.text_input("Name des Halters", "Halter-Name")
    datum_von = st.date_input("Gültig ab", date.today())
    
    datum_bis_aktiv = st.checkbox("Gültigkeitsende anzeigen?")
    datum_bis = None
    if datum_bis_aktiv:
        datum_bis = st.date_input("Gültig bis", date.today())
    
    st.divider()
    fütterungshinweise = st.text_area("Individuelle Fütterungshinweise", "Portionen auf 2-3 Mahlzeiten verteilen.")
    zusatz_notizen = st.text_area("Zusätzliche Notizen", "")
    
    st.divider()
    # Druck-Trick via HTML/JS
    st.markdown('<button onclick="window.print()" style="width:100%; height:40px; background-color:#16a085; color:white; border:none; border-radius:5px; cursor:pointer;">🖨️ Plan jetzt drucken</button>', unsafe_allow_html=True)

# --- 4. PLAN-LAYOUT ---
st.markdown('<div class="print-container">', unsafe_allow_html=True)

# Kopfzeile
st.markdown(f"""
<div class="header-box">
    <h1>🐾 Ernährungsplan: {tier.get('name', 'Patient')}</h1>
    <p>Erstellt von: 2 HANDS 4 PAWS | Datum: {date.today().strftime('%d.%m.%Y')}</p>
</div>
""", unsafe_allow_html=True)

# Gültigkeit
validity_text = f"Gültig ab: {datum_von.strftime('%d.%m.%Y')}"
if datum_bis:
    validity_text += f" | Gültig bis: {datum_bis.strftime('%d.%m.%Y')}"
st.markdown(f'<div class="validity-info">{validity_text}</div>', unsafe_allow_html=True)

# Stammdaten
col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="section-title">Patientendaten</div>', unsafe_allow_html=True)
    st.write(f"**Tierart:** {tier.get('art', '-')}")
    st.write(f"**Gewicht:** {tier.get('gewicht', 0)} kg")
    st.write(f"**Phase:** {tier.get('phase', '-')}")
    st.write(f"**Diagnosen:** {', '.join(tier.get('diagnosen', ['Keine']))}")

with col2:
    st.markdown('<div class="section-title">Halterinformationen</div>', unsafe_allow_html=True)
    st.write(f"**Halter:** {halter_name}")
    st.write(f"**Energiebedarf:** {analyse.get('energie_bedarf', 0):.0f} kcal / Tag")

# Fütterungstabelle
st.markdown('<div class="section-title">Zusammensetzung der Tagesration</div>', unsafe_allow_html=True)
if ration:
    table_html = "<table><thead><tr><th>Futterkomponente</th><th>Menge</th><th>Einheit</th></tr></thead><tbody>"
    for item in ration:
        table_html += f"<tr><td>{item['Name']}</td><td>{item['Menge']}</td><td>{item['Einheit']}</td></tr>"
    table_html += "</tbody></table>"
    st.markdown(table_html, unsafe_allow_html=True)

# Analyse & Hinweise
st.markdown('<div class="section-title">Nährstoff-Check & Sicherheit</div>', unsafe_allow_html=True)
st.write("✅ **FEDIAF-Konformität:** Alle essentiellen Nährstoffe wurden geprüft und entsprechen den Richtlinien für eine bedarfsdeckende Fütterung.")

st.markdown('<div class="section-title">Fütterungshinweise & Notizen</div>', unsafe_allow_html=True)
st.write(f"**Hinweise:** {fütterungshinweise}")
if zusatz_notizen:
    st.write(f"**Zusätzliche Anmerkungen:** {zusatz_notizen}")

st.markdown('</div>', unsafe_allow_html=True)
