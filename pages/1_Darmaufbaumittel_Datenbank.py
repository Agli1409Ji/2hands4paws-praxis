import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO, StringIO

# --- 1. KONFIGURATION & DROPBOX SETUP ---
# BITTE IHREN DROPBOX-TOKEN HIER EINTRAGEN
DROPBOX_TOKEN = 'DEIN_DROPBOX_TOKEN' 
# Separater Pfad, um Konflikte mit der Futtermittel-DB zu vermeiden
DBX_PATH = '/darmsanierung_datenbank.csv'

st.set_page_config(page_title="Datenbank Darmaufbau", layout="wide")

def load_data_from_dropbox():
    try:
        dbx = dropbox.Dropbox(DROPBOX_TOKEN)
        _, res = dbx.files_download(DBX_PATH)
        return pd.read_csv(BytesIO(res.content))
    except:
        # Initial-Datensatz mit gängigen Mitteln (wird nur beim allerersten Mal geladen)
        initial_data = [
            {"Kategorie": "Probiotika", "Hersteller": "Entero-Chronic", "Produktname": "Entero-Chronic Beutel", "Inhaltsstoffe": "Glukan, Mucopolysaccharide, Prebiotika", "Standarddosierung": "1 Beutel / 5kg LG", "Anmerkungen": "Unterstützung der Darmschleimhaut"},
            {"Kategorie": "Probiotika", "Hersteller": "Symbiopet", "Produktname": "Symbiopet Dog", "Inhaltsstoffe": "Enterococcus faecium, Inulin", "Standarddosierung": "1 Messlöffel / Tag", "Anmerkungen": "Aufbau der Darmflora"},
            {"Kategorie": "Toxinbinder", "Hersteller": "Natur", "Produktname": "Zeolith / Bentonit", "Inhaltsstoffe": "Klinoptilolith", "Standarddosierung": "1g / 10kg LG", "Anmerkungen": "Bindung von Giftstoffen und Schwermetallen"},
            {"Kategorie": "Schleimhautschutz", "Hersteller": "Anifit", "Produktname": "Ulmenrinde (Slippery Elm)", "Inhaltsstoffe": "Amerikanische Rotulme", "Standarddosierung": "5ml Schleim / 10kg LG", "Anmerkungen": "Schutzfilm für Magen und Darm"},
            {"Kategorie": "Mykotherapie", "Hersteller": "Heros", "Produktname": "Hericium Extrakt", "Inhaltsstoffe": "Hericium erinaceus", "Standarddosierung": "1 Kapsel / 10kg LG", "Anmerkungen": "Regeneration der Schleimhäute"},
            {"Kategorie": "Präbiotika", "Hersteller": "Natur", "Produktname": "Flohsamenschalen", "Inhaltsstoffe": "Psyllium", "Standarddosierung": "1 TL (eingeweicht)", "Anmerkungen": "Regulierung Kotkonsistenz"},
            {"Kategorie": "Präbiotika", "Hersteller": "Natur", "Produktname": "Pektin", "Inhaltsstoffe": "Apfelpektin", "Standarddosierung": "1g / 5kg LG", "Anmerkungen": "Futter für gute Darmbakterien"},
            {"Kategorie": "Enzyme", "Hersteller": "Almapharm", "Produktname": "Astoral Almazyme", "Inhaltsstoffe": "Pankreas-Pulver", "Standarddosierung": "1 Messlöffel pro Mahlzeit", "Anmerkungen": "Unterstützung der Fettverdauung"}
        ]
        return pd.DataFrame(initial_data)

def save_data_to_dropbox(df):
    try:
        dbx = dropbox.Dropbox(DROPBOX_TOKEN)
        csv_buffer = StringIO()
        df.to_csv(csv_buffer, index=False)
        dbx.files_upload(csv_buffer.getvalue().encode(), DBX_PATH, mode=dropbox.files.WriteMode.overwrite)
        return True
    except Exception as e:
        st.error(f"Fehler beim Speichern in Dropbox: {e}")
        return False

# --- 2. DATEN LADEN ---
if 'df_darm' not in st.session_state:
    st.session_state.df_darm = load_data_from_dropbox()

# --- 3. BENUTZEROBERFLÄCHE ---
st.title("💊 Datenbank: Darmaufbau & Sanierung")
st.info("Hier verwalten Sie alle Mittel für Ihre Darm-Therapiepläne. Diese Daten werden automatisch im Darmsanierungs-Modul zur Auswahl stehen.")

tab1, tab2 = st.tabs(["➕ Mittel hinzufügen", "📋 Datenbank verwalten & bearbeiten"])

with tab1:
    with st.form("add_form", clear_on_submit=True):
        st.subheader("Neues Mittel registrieren")
        col1, col2 = st.columns(2)
        with col1:
            # Bestehende Kategorien für das Dropdown
            current_cats = sorted(st.session_state.df_darm['Kategorie'].unique().tolist())
            kategorie_wahl = st.selectbox("Vorhandene Kategorie wählen", current_cats)
            kategorie_neu = st.text_input("ODER: Neue Kategorie erstellen")
            
            final_kategorie = kategorie_neu if kategorie_neu else kategorie_wahl
            
            hersteller = st.text_input("Hersteller (z.B. Almapharm, Anifit)")
            produkt = st.text_input("Produktname")
        with col2:
            dosierung = st.text_input("Standarddosierung (z.B. 1 Kapsel / 10kg LG)")
            inhaltsstoffe = st.text_area("Inhaltsstoffe (wichtig für Allergie-Check)")
        
        anmerkungen = st.text_area("Anmerkungen / Wirkungsschwerpunkt")
        
        if st.form_submit_button("Mittel in Datenbank speichern"):
            if produkt:
                new_row = {
                    "Kategorie": final_kategorie, 
                    "Hersteller": hersteller, 
                    "Produktname": produkt, 
                    "Inhaltsstoffe": inhaltsstoffe,
                    "Standarddosierung": dosierung, 
                    "Anmerkungen": anmerkungen
                }
                st.session_state.df_darm = pd.concat([st.session_state.df_darm, pd.DataFrame([new_row])], ignore_index=True)
                if save_data_to_dropbox(st.session_state.df_darm):
                    st.success(f"'{produkt}' wurde erfolgreich in Dropbox gespeichert!")
            else:
                st.error("Bitte mindestens einen Produktnamen angeben.")

with tab2:
    st.subheader("Alle hinterlegten Mittel")
    st.write("Sie können Einträge direkt in der Tabelle bearbeiten oder Zeilen löschen.")
    
    # Der data_editor erlaubt direktes Bearbeiten und Löschen
    edited_df = st.data_editor(
        st.session_state.df_darm, 
        num_rows="dynamic", 
        use_container_width=True,
        column_config={
            "Inhaltsstoffe": st.column_config.TextColumn(width="medium"),
            "Anmerkungen": st.column_config.TextColumn(width="medium")
        }
    )
    
    if st.button("Änderungen dauerhaft in Dropbox speichern"):
        st.session_state.df_darm = edited_df
        if save_data_to_dropbox(edited_df):
            st.success("Die Datenbank wurde erfolgreich aktualisiert!")

# --- 4. EXPORT / BACKUP ---
st.divider()
csv = st.session_state.df_darm.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Datenbank als Backup (CSV) herunterladen",
    data=csv,
    file_name=f"darm_datenbank_backup_{date.today()}.csv",
    mime="text/csv",
)
