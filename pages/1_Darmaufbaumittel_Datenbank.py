import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="Datenbank Darmaufbau Erstellung", layout="wide")

st.title("💊 Erstellung der Darmaufbau-Datenbank")
st.write("""
In diesem Modul können Sie Ihre Datenbank initial befüllen. 
Wenn Sie fertig sind, klicken Sie unten auf **'Datenbank herunterladen'**. 
Laden Sie diese Datei dann in Ihre Dropbox hoch.
""")

# --- 2. INITIALE DATEN (VORLAGE) ---
if 'temp_db' not in st.session_state:
    initial_data = [
        {"Kategorie": "Probiotika", "Hersteller": "Symbiopet", "Produktname": "Symbiopet Dog", "Inhaltsstoffe": "Enterococcus faecium, Inulin", "Standarddosierung": "1 ML / Tag", "Anmerkungen": "Darmflora-Aufbau"},
        {"Kategorie": "Toxinbinder", "Hersteller": "Natur", "Produktname": "Zeolith", "Inhaltsstoffe": "Klinoptilolith", "Standarddosierung": "1g / 10kg LG", "Anmerkungen": "Bindet Toxine"},
        {"Kategorie": "Schleimhautschutz", "Hersteller": "Anifit", "Produktname": "Ulmenrinde", "Inhaltsstoffe": "Rotulme", "Standarddosierung": "5ml Schleim / 10kg LG", "Anmerkungen": "Magenschutz"},
        {"Kategorie": "Mykotherapie", "Hersteller": "Heros", "Produktname": "Hericium", "Inhaltsstoffe": "Hericium Extrakt", "Standarddosierung": "1 Kapsel / 10kg LG", "Anmerkungen": "Schleimhaut-Regeneration"}
    ]
    st.session_state.temp_db = pd.DataFrame(initial_data)

# --- 3. EDITOR ---
st.subheader("📋 Einträge bearbeiten oder hinzufügen")
st.info("Sie können direkt in die Zellen klicken, um Werte zu ändern, oder am Ende der Tabelle neue Zeilen hinzufügen.")

# Der Data Editor erlaubt direktes Bearbeiten
edited_df = st.data_editor(
    st.session_state.temp_db, 
    num_rows="dynamic", 
    use_container_width=True,
    column_config={
        "Kategorie": st.column_config.SelectboxColumn(
            options=["Probiotika", "Präbiotika", "Schleimhautschutz", "Toxinbinder", "Mykotherapie", "Enzyme", "Phytotherapie", "Sonstiges"]
        )
    }
)

# Speichern im Session State
st.session_state.temp_db = edited_df

# --- 4. DOWNLOAD-BEREICH ---
st.divider()
st.subheader("💾 Datei für Dropbox speichern")

# CSV erstellen
csv = st.session_state.temp_db.to_csv(index=False).encode('utf-8')

col1, col2 = st.columns([1, 2])
with col1:
    st.download_button(
        label="📥 Datenbank herunterladen",
        data=csv,
        file_name="darmsanierung_datenbank.csv",
        mime="text/csv",
    )

with col2:
    st.success("""
    **Nächste Schritte:**
    1. Klicken Sie auf den Button links, um die Datei zu speichern.
    2. Laden Sie die Datei `darmsanierung_datenbank.csv` in Ihren Dropbox-Ordner hoch.
    3. Erstellen Sie in Dropbox einen Freigabe-Link.
    4. Senden Sie mir den Link, damit ich die Anbindung im Code festschreiben kann.
    """)

# --- 5. HILFE ---
with st.expander("Anleitung zum Hinzufügen von Zeilen"):
    st.write("""
    *   Um eine **neue Zeile** hinzuzufügen: Scrollen Sie in der Tabelle ganz nach unten und klicken Sie in die letzte leere Zeile mit dem '+'.
    *   Um eine **Zeile zu löschen**: Markieren Sie die Zeile links am Rand und drücken Sie die 'Entf'-Taste auf Ihrer Tastatur.
    """)
