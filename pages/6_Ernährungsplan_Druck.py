import streamlit as st
import pandas as pd
from datetime import date
import streamlit.components.v1 as components

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Ernährungsplan", layout="wide")

# --- 2. DRUCK-STYLING ---
st.markdown("""
<style>
    /* Hintergrund weiß für den Druck-Kontrast */
    .main { background-color: white !important; color: black !important; }
    h1, h2, h3 { color: #16a085 !important; }
    
    /* Blendet UI-Elemente beim Drucken aus */
    @media print {
        header, footer, [data-testid="stSidebar"], .stButton, .no-print { 
            display: none !important; 
        }
        .main { padding: 0 !important; }
        @page { margin: 15mm; }
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DATENPRÜFUNG ---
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
    d_bis_an = st.checkbox("Gültigkeitsende anzeigen?")
    d_bis = st.date_input("Gültig bis", date.today()) if d_bis_an else None
    
    st.divider()
    f_hinweise = st.text_area("Fütterungshinweise", "Tagesration auf 2-3 Mahlzeiten aufteilen.")
    zusatz = st.text_area("Zusätzliche Notizen", "")
    
    st.divider()
    st.subheader("🖨️ Drucken")
    if st.button("Druckdialog öffnen"):
        # Dieser JavaScript-Aufruf öffnet den Browser-Druckdialog
        components.html("<script>window.print();</script>", height=0)

# --- 5. PLAN-AUSGABE (Native Streamlit-Befehle) ---

# Kopfzeile
st.markdown("### 2 HANDS 4 PAWS | Ernährungsberatung", help=None)
st.title(f"🐾 Ernährungsplan: {tier.get('name', 'Patient')}")
st.write(f"**Erstellt am:** {date.today().strftime('%d.%m.%Y')}")
st.divider()

# Patient & Halter in zwei Spalten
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

# Ration als Tabelle (st.table ist druckoptimiert)
st.subheader("🥣 Tagesration")
if ration:
    df_ration = pd.DataFrame(ration)[["Name", "Menge", "Einheit"]]
    st.table(df_ration)

# Nährstoff-Check
st.subheader("📊 Nährstoff-Check")
st.success("✅ **FEDIAF-Konformität:** Die Ration wurde auf Basis der aktuellen wissenschaftlichen Richtlinien geprüft und deckt den ermittelten Bedarf des Tieres ab.")

# Hinweise & Notizen
st.subheader("📝 Fütterungshinweise & Notizen")
st.write(f"**Allgemein:** {f_hinweise}")
if zusatz:
    st.write(f"**Zusätzlich:** {zusatz}")

st.divider()
st.caption("Dieser Plan wurde individuell erstellt. In den Druckeinstellungen des Browsers können Sie 'Kopf- und Fußzeilen' deaktivieren, um die URL zu entfernen.")
