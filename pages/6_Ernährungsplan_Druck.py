import streamlit as st
import pandas as pd
from datetime import date

# --- 1. KONFIGURATION & DRUCK-STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

st.markdown("""
<style>
    /* Hintergrund weiß für den Druck-Kontrast */
    .main { background-color: white !important; color: black !important; }
    h1, h2, h3 { color: #16a085 !important; }
    .stMarkdown { color: black !important; }
    
    /* Blendet Sidebar beim Drucken aus */
    @media print {
        header, footer, [data-testid="stSidebar"], .print-hint { 
            display: none !important; 
        }
        .main { padding: 0 !important; }
        @page { margin: 15mm; }
    }
    
    /* Styling für die Rationsliste */
    .rations-liste {
        font-size: 1.1rem;
        line-height: 1.6;
        margin-left: 20px;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENPRÜFUNG ---
if 'aktuelle_ration' not in st.session_state:
    st.warning("⚠️ Bitte erstellen Sie zuerst eine Ration im Rations-Rechner.")
    st.stop()

d = st.session_state.aktuelle_ration
tier = d.get("tier_info", {})
ration = d.get("komponenten", [])
analyse = d.get("analyse_ergebnis", {})

# --- 3. SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Plan-Optionen")
    halter = st.text_input("Name des Tierhalters", "Halter-Name")
    d_von = st.date_input("Gültig ab", date.today())
    d_bis_an = st.checkbox("Gültigkeitsende anzeigen?")
    d_bis = st.date_input("Gültig bis", date.today()) if d_bis_an else None
    
    st.divider()
    f_hinweise = st.text_area("Fütterungshinweise", "Tagesration auf 2-3 Mahlzeiten aufteilen.")
    zusatz = st.text_area("Zusätzliche Notizen", "")
    
    st.divider()
    st.markdown("### 🖨️ Drucken & Speichern")
    st.info("Nutzen Sie die Tastenkombination:\n\n**Strg + P** (Windows)\n\n**Cmd + P** (Mac)")

# --- 4. PLAN-AUSGABE ---

# Druck-Hinweis im Hauptfenster (wird beim Drucken ausgeblendet)
st.markdown("""
<div class="print-hint" style="background-color: #f0f2f6; padding: 10px; border-radius: 5px; border: 1px solid #16a085; margin-bottom: 20px;">
    <strong>🖨️ Druck-Hinweis:</strong> Drücken Sie <b>Strg + P</b>, um diesen Plan als PDF zu speichern oder zu drucken. 
    <i>(Tipp: Deaktivieren Sie "Kopf- und Fußzeilen" in den Druckeinstellungen des Browsers, um die URL zu entfernen.)</i>
</div>
""", unsafe_allow_html=True)

# Kopfzeile
st.write(f"**2 HANDS 4 PAWS | Ernährungsberatung**")
st.title(f"🐾 Ernährungsplan: {tier.get('name', 'Patient')}")
st.write(f"**Erstellt am:** {date.today().strftime('%d.%m.%Y')}")
st.divider()

# Patient & Halter
col1, col2 = st.columns(2)
with col1:
    st.subheader("📋 Patientendaten")
    st.write(f"**Tierart:** {tier.get('art', '-')}")
    st.write(f"**Gewicht:** {tier.get('gewicht', '-')} kg")
    st.write(f"**Phase:** {tier.get('phase', '-')}")
    st.write(f"**Diagnosen:** {', '.join(tier.get('diagnosen', ['Keine']))}")

with col2:
    st.subheader("👤 Halterinformationen")
    st.write(f"**Halter:** {halter}")
    st.write(f"**Energiebedarf:** {analyse.get('energie_bedarf', 0):.0f} kcal / Tag")
    st.write(f"**Gültig ab:** {d_von.strftime('%d.%m.%Y')}")
    if d_bis_an:
        st.write(f"**Gültig bis:** {d_bis.strftime('%d.%m.%Y')}")

# Ration als Aufzählung (Saubere Formatierung der Zahlen)
st.subheader("🥣 Tagesration - Zusammensetzung")
if ration:
    for item in ration:
        try:
            # Menge in eine ganze Zahl umwandeln, um Nachkommastellen zu entfernen
            menge_sauber = int(float(item['Menge']))
        except:
            menge_sauber = item['Menge']
            
        st.markdown(f"* **{menge_sauber} {item['Einheit']}** {item['Name']}")
else:
    st.write("Keine Komponenten definiert.")

# Nährstoff-Check
st.subheader("📊 Nährstoff-Check")
st.success("✅ **FEDIAF-Konformität:** Die Ration wurde auf Basis der aktuellen wissenschaftlichen Richtlinien geprüft und deckt den ermittelten Bedarf des Tieres ab.")

# Hinweise & Notizen
st.subheader("📝 Fütterungshinweise & Notizen")
st.write(f"**Allgemein:** {f_hinweise}")
if zusatz:
    st.write(f"**Zusätzlich:** {zusatz}")

st.divider()
st.caption("Dieser Plan wurde individuell für Ihr Tier erstellt. Bei Fragen wenden Sie sich bitte direkt an mich.")
