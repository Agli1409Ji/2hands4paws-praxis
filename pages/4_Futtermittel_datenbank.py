import streamlit as st
import pandas as pd
import requests

# Matrix-Definition (40+ Parameter)
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# Initialisierung
if 'futter_archiv' not in st.session_state:
    init_data = [{"Name": "Rinder-Muskelfleisch", "Kat": "Fleisch", "Energie (kcal)": 210, "Protein": 20.0, "Fett": 14.5}]
    df = pd.DataFrame(init_data)
    for n in ALL_NUTRIENTS:
        if n not in df.columns: df[n] = 0.0
    st.session_state.futter_archiv = df

st.title("🗄️ Futtermittel-Archiv & Import")

# Tabelle bearbeiten (CRUD)
st.subheader("Archiv-Verwaltung")
edited_df = st.data_editor(st.session_state.futter_archiv, num_rows="dynamic", use_container_width=True, key="arch_edit")
if st.button("💾 Änderungen im Archiv speichern"):
    st.session_state.futter_archiv = edited_df
    st.success("Datenbank aktualisiert!")

# Internet Suche
st.divider()
st.subheader("🌐 Internet-Import (Open Food Facts)")
search_q = st.text_input("Marke oder Produktname")
if st.button("Suchen"):
    url = f"https://de.openfoodfacts.org/cgi/search.pl?search_terms={search_q}&search_simple=1&action=process&json=1"
    try:
        res = requests.get(url).json()
        if res.get('products'):
            p = res['products'][0]
            st.success(f"Gefunden: {p.get('product_name')}")
            # Mapping hier ergänzen...
        else: st.warning("Keine Ergebnisse.")
    except: st.error("Fehler bei der Anfrage.")
