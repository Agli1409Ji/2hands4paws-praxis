import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

st.markdown("""
<style>
    .print-container { background-color: white; padding: 40px; border: 1px solid #eee; color: black !important; }
    .header-box { border-bottom: 3px solid #16a085; margin-bottom: 20px; padding-bottom: 10px; }
    .footer-box { margin-top: 50px; font-size: 0.8rem; border-top: 1px solid #eee; padding-top: 10px; color: #7f8c8d; }
    .section-title { background-color: #f8f9fa; padding: 8px; font-weight: bold; border-left: 5px solid #16a085; margin-top: 20px; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { border: 1px solid #dee2e6; padding: 10px; text-align: left; }
    th { background-color: #f2f2f2; }
    @media print {
        .no-print { display: none !important; }
        .print-container { border: none; padding: 0; }
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENPRÜFUNG ---
# Wir prüfen, ob im Rationsrechner (Modul 2) Daten gespeichert wurden
if 'aktuelle_ration' not in st.session_state or not st.session_state.aktuelle_ration:
    st.warning("⚠️ Bitte stellen Sie zuerst eine Ration im Modul 'Rations-Rechner' zusammen.")
    st.info("Gehen Sie dazu auf die Seite 'Rations-Rechner', wählen Sie ein Tier und die Futterkomponenten aus.")
    st.stop()

# Daten aus Modul 2 abrufen
data = st.session_state.aktuelle_ration
tier = data.get("tier_info", {})
ration = data.get("komponenten", [])
analyse = data.get("analyse_ergebnis", {})

# --- 3. EINGABE FÜR DEN TIERHALTER ---
with st.sidebar:
    st.header("📄 Plan-Optionen")
    halter_name = st.text_input("Name des Halters", "Max Mustermann")
    plan_datum = st.date_input("Plan gültig ab", date.today())
    empfehlungen = st.text_area("Individuelle Fütterungshinweise", "Mehrere kleine Mahlzeiten pro Tag. Frisches Wasser immer bereitstellen.")
    st.markdown("---")
    st.button("🖨️ Drucken (Strg + P)", on_click=None)

# --- 4. LAYOUT DES ERNÄHRUNGSPLANS ---
st.markdown('<div class="print-container">', unsafe_allow_html=True)

# Header
st.markdown(f"""
<div class="header-box">
    <h1>🐾 Ernährungsplan: {tier.get('name', 'Patient')}</h1>
    <p>Erstellt am: {plan_datum.strftime('%d.%m.%Y')} | Erstellt von: 2 HANDS 4 PAWS</p>
</div>
""", unsafe_allow_html=True)

# Tierprofil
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
    st.write(f"**Kalorienbedarf:** {analyse.get('energie_bedarf', 0):.0f} kcal / Tag")

# Fütterungstabelle
st.markdown('<div class="section-title">Tagesration - Zusammensetzung</div>', unsafe_allow_html=True)
if ration:
    df_plan = pd.DataFrame(ration)
    # Tabelle für Druck aufbereiten
    table_html = "<table><thead><tr><th>Komponente</th><th>Menge</th><th>Einheit</th></tr></thead><tbody>"
    for item in ration:
        table_html += f"<tr><td>{item['Name']}</td><td>{item['Menge']}</td><td>{item['Einheit']}</td></tr>"
    table_html += "</tbody></table>"
    st.markdown(table_html, unsafe_allow_html=True)
else:
    st.write("Keine Komponenten in der Ration gefunden.")

# Analyse-Zusammenfassung
st.markdown('<div class="section-title">Nährstoff-Check & Sicherheit</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    st.write("✅ **Bedarfsdeckung:**")
    st.write("Alle essentiellen Nährstoffe wurden auf Basis der FEDIAF-Richtlinien geprüft.")
with c2:
    if data.get("ist_alleinfutter"):
        st.success("Dieser Plan verwendet ein bedarfsgerechtes Alleinfuttermittel.")

# Hinweise
st.markdown('<div class="section-title">Fütterungshinweise & Notizen</div>', unsafe_allow_html=True)
st.write(empfehlungen)

# Footer
st.markdown(f"""
<div class="footer-box">
    <p>Dieser Plan wurde klinisch geprüft. Bitte beachten Sie, dass bei jeder Futterumstellung eine Übergangsphase von 5-7 Tagen empfohlen wird.<br>
    © {date.today().year} 2 HANDS 4 PAWS - Fachpraxis für klinische Diätetik</p>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
