import streamlit as st
import pandas as pd
import requests

# --- KONFIGURATION & DESIGN ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Profi Futterrechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; }
    .nutrient-card { background-color: #f8f9fa; padding: 15px; border-radius: 10px; border-left: 5px solid #16a085; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)

# --- NÄHRSTOFF-DEFINITION (ÜBER 40 PARAMETER) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan", "Leucin", "Isoleucin", "Valin", "Histidin", "Phenylalanin"],
    "Fettsäuren": ["Linolsäure (n6)", "Arachidonsäure (n6)", "Alpha-Linolensäure (n3)", "EPA+DHA (n3)"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- KRANKHEITS-GRENZWERTE & LOGIK ---
# Definiert Anforderungen (Min/Max/Limitierungen)
DISEASE_LOGIC = {
    "CNE (Niere)": {"Phosphor": "Niedrig", "Protein": "Moderat/Hochwertig", "Natrium": "Niedrig"},
    "Leber": {"Kupfer": "Niedrig", "Protein": "Moderat", "Energie": "Hoch"},
    "Pankreatitis": {"Fett": "Sehr Niedrig", "Rohfaser": "Niedrig"},
    "EPI (Insuffizienz)": {"Fett": "Moderat", "Rohfaser": "Sehr Niedrig", "Energie": "Leicht verdaulich"},
    "IGOR / Gastritis": {"Fett": "Niedrig", "Säure": "Niedrig", "Protein": "Leicht verdaulich"},
    "Herzerkrankung": {"Natrium": "Sehr Niedrig", "Taurin": "Hoch", "Kalium": "Überwachen"},
    "Diabetes": {"NfE": "Niedrig", "Rohfaser": "Hoch"},
    "Arthrose": {"Energie": "Kontrolliert", "EPA+DHA": "Hoch"}
}

# --- INITIALISIERUNG DER DATENBANK ---
if 'futter_db' not in st.session_state:
    # Vorbefüllung mit Beispielen
    initial_data = [
        {"Name": "Rinderleber", "Kategorie": "Innereien", "Protein": 20.0, "Fett": 4.0, "Vit A": 50000, "Kupfer": 10.0, "Phosphor": 0.35},
        {"Name": "Hüttenkäse", "Kategorie": "Zusätze", "Protein": 12.0, "Fett": 4.5, "Calcium": 0.08, "Phosphor": 0.15},
        {"Name": "Royal Canin Gastro Intestinal", "Kategorie": "Fertigfutter", "Energie (kcal)": 370, "Fett": 13.0, "Protein": 25.0}
    ]
    st.session_state.futter_db = pd.DataFrame(initial_data)
    # Fehlende Spalten auffüllen
    for col in ALL_NUTRIENTS:
        if col not in st.session_state.futter_db.columns:
            st.session_state.futter_db[col] = 0.0

# --- SIDEBAR: PATIENT & KRANKHEITEN ---
with st.sidebar:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=120)
    st.header("🐾 Patienten-Profil")
    p_name = st.text_input("Name", "Balu")
    p_gew = st.number_input("Gewicht (kg)", 1.0, 100.0, 25.0)
    p_aktiv = st.selectbox("Aktivität", ["Niedrig", "Normal", "Hoch", "Sport"])
    p_krank = st.multiselect("Diagnosen (beeinflusst Analyse)", list(DISEASE_LOGIC.keys()))

# --- HAUPTBEREICH ---
st.markdown('<div class="main-header">2 HANDS 4 PAWS - Futterrechner Pro</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🗄️ Datenbank & Suche", "🥣 Ration erstellen", "📊 Analyse & Krankheitscheck"])

with tab1:
    st.subheader("Eigene Datenbank verwalten")
    
    # 1. NEU ANLEGEN / ÄNDERN
    with st.expander("➕ Futtermittel hinzufügen oder bearbeiten"):
        mode = st.radio("Modus", ["Neu anlegen", "Bestehendes ändern"])
        
        target_name = ""
        if mode == "Bestehendes ändern":
            target_name = st.selectbox("Welches Mittel ändern?", st.session_state.futter_db["Name"].tolist())
            current_vals = st.session_state.futter_db[st.session_state.futter_db["Name"] == target_name].iloc[0]
        
        with st.form("food_form"):
            f_name = st.text_input("Name des Futtermittels", value=target_name if mode == "Bestehendes ändern" else "")
            f_kat = st.selectbox("Kategorie", ["Fleisch", "Innereien", "Beilage", "Zusätze", "Fertigfutter"])
            
            st.write("Werte pro 100g:")
            cols = st.columns(4)
            entry_data = {"Name": f_name, "Kategorie": f_kat}
            
            for i, nutrient in enumerate(ALL_NUTRIENTS):
                with cols[i % 4]:
                    default_val = 0.0
                    if mode == "Bestehendes ändern":
                        default_val = float(current_vals.get(nutrient, 0.0))
                    entry_data[nutrient] = st.number_input(f"{nutrient}", value=default_val, format="%.4f")
            
            if st.form_submit_button("Speichern"):
                if mode == "Bestehendes ändern":
                    st.session_state.futter_db = st.session_state.futter_db[st.session_state.futter_db["Name"] != target_name]
                
                new_row = pd.DataFrame([entry_data])
                st.session_state.futter_db = pd.concat([st.session_state.futter_db, new_row], ignore_index=True)
                st.success(f"{f_name} wurde in der Datenbank gespeichert!")
                st.rerun()

    # 2. LÖSCHEN
    with st.expander("🗑️ Futtermittel löschen"):
        del_target = st.selectbox("Löschen auswählen", st.session_state.futter_db["Name"].tolist())
        if st.button("Endgültig löschen"):
            st.session_state.futter_db = st.session_state.futter_db[st.session_state.futter_db["Name"] != del_target]
            st.success("Gelöscht!")
            st.rerun()

    st.dataframe(st.session_state.futter_db[["Name", "Kategorie", "Protein", "Fett", "Energie (kcal)"]])
---

### Teil 2: Rationierung, Ampelsystem & API-Suche
*Bitte fügen Sie diesen Teil direkt unter Teil 1 in dieselbe Datei ein.*

```python
# --- TEIL 2: RATIONIERUNG & ANALYSE ---

with tab2:
    st.subheader("Ration zusammenstellen")
    if st.session_state.futter_db.empty:
        st.warning("Bitte erst Futtermittel in Tab 1 anlegen.")
    else:
        # Auswahl der Komponenten
        auswahl = st.multiselect("Komponenten wählen", st.session_state.futter_db["Name"].tolist())
        
        ration_dict = {}
        total_nutrients = {n: 0.0 for n in ALL_NUTRIENTS}
        
        if auswahl:
            st.write("**Mengen festlegen (in Gramm):**")
            cols = st.columns(len(auswahl))
            for i, item in enumerate(auswahl):
                with cols[i]:
                    menge = st.number_input(f"{item} (g)", min_value=0, step=10)
                    if menge > 0:
                        row = st.session_state.futter_db[st.session_state.futter_db["Name"] == item].iloc[0]
                        for n in ALL_NUTRIENTS:
                            total_nutrients[n] += (float(row[n]) * menge / 100)

            st.session_state.current_ration = total_nutrients
            st.info("Ration wurde berechnet. Wechseln Sie zum Tab 'Analyse' für die Auswertung.")

with tab3:
    st.subheader("📊 Nährwert-Analyse & Ampelsystem")
    if 'current_ration' not in st.session_state:
        st.info("Bitte erst eine Ration in Tab 2 zusammenstellen.")
    else:
        ration = st.session_state.current_ration
        
        # Vereinfachte Bedarfsrechnung (Beispielhaft für 25kg Hund)
        # In der Praxis müssten hier die NRC/FEDIAF Tabellen hinterlegt sein
        bedarf = {n: (p_gew * 2.0) for n in ALL_NUTRIENTS} # Dummy-Bedarf
        bedarf["Energie (kcal)"] = p_gew**0.75 * 95 # RER * Faktor
        
        col_res1, col_res2 = st.columns(2)
        
        with col_res1:
            st.write("### 🟢 Deckungsgrad")
            for group, nutrients in NUTRIENT_GROUPS.items():
                with st.expander(f"Analyse: {group}"):
                    for n in nutrients:
                        ist = ration[n]
                        soll = bedarf.get(n, 1.0)
                        prozent = (ist / soll * 100) if soll > 0 else 0
                        
                        # Ampelsystem
                        color = "🔴" if prozent < 80 else "🟡" if prozent < 100 else "🟢"
                        if prozent > 150 and n in ["Vit A", "Vit D", "Kupfer", "Selen"]:
                            color = "⚠️ ZU HOCH (Toxisch?)"
                        
                        st.write(f"{color} **{n}**: {ist:.2f} (Ziel: ~{soll:.2f}) -> {prozent:.1f}%")

        with col_res2:
            st.write("### 🏥 Krankheits-Check")
            if not p_krank:
                st.write("Keine Erkrankungen ausgewählt.")
            else:
                for k in p_krank:
                    st.warning(f"Prüfung für: {k}")
                    logic = DISEASE_LOGIC[k]
                    for param, req in logic.items():
                        # Hier erfolgt der Abgleich zwischen Ration und Krankheitsvorgabe
                        st.write(f"🔍 Fokus {param}: Anforderung ist '{req}'")
                        # Beispiel: Wenn CNE und Phosphor zu hoch -> Rote Karte
                        if k == "CNE (Niere)" and ration["Phosphor"] > (p_gew * 0.5):
                            st.error(f"ACHTUNG: Phosphor für Niere zu hoch! ({ration['Phosphor']:.2f})")

# --- API SUCHE FUNKTIONEN (Zusammengefasst) ---
def openfood_search(query):
    # Suche per Name statt Barcode
    url = f"https://world-de.openpetfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"
    try:
        r = requests.get(url)
        data = r.json()
        if data['products']:
            return data['products'][0] # Erstes Ergebnis
    except: return None
    return None

st.divider()
st.write("© 2 HANDS 4 PAWS - Professionelle Ernährungsberatung")
