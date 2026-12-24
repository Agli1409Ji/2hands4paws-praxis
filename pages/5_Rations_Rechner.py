import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsrechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
    .nutrient-card { background-color: #f8f9fa; padding: 10px; border-radius: 5px; border-left: 5px solid #16a085; margin-bottom: 5px; }
    .label-red { color: #e74c3c; font-weight: bold; }
    .label-green { color: #27ae60; font-weight: bold; }
    .label-yellow { color: #f1c40f; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-MATRIX (Muss identisch zu Modul 1 sein) ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser", "Rohasche", "Feuchtigkeit", "NfE"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit K", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin", "Cystin", "Threonin", "Tryptophan"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 3. PATIENTEN-LOGIK & BEDARFSWERTE ---
def calc_bedarf(gew, art, aktiv, krank):
    # Basis: NRC Stoffwechselgewicht
    stoff_gew = gew**0.75
    energie_faktor = 95 if art == "Hund" else 75
    bed_energie = energie_faktor * stoff_gew * aktiv
    
    # Standard-Bedarfe (pro MJ metabolisierbarer Energie nach FEDIAF)
    # Hier vereinfacht als Basis pro Tag für 25kg Hund
    bedarfe = {
        "Protein": 5.0 * stoff_gew,
        "Calcium": 0.09 * stoff_gew * 1000, # in mg
        "Phosphor": 0.07 * stoff_gew * 1000,
        "Zink": 0.001 * stoff_gew * 1000,
        "Vit A": 75 * stoff_gew,
        "Vit D": 0.25 * stoff_gew
    }
    
    # Pathologie-Anpassungen
    if "CNE (Niere)" in krank:
        bedarfe["Phosphor"] *= 0.6
        bedarfe["Protein"] *= 0.8
    if "Herzerkrankung" in krank:
        bedarfe["Natrium"] = 0.01 * stoff_gew * 1000 # Streng niedrig
        
    return bed_energie, bedarfe

# --- 4. UI STRUKTUR ---
st.title("⚖️ Rations-Konfigurator & Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.warning("⚠️ Keine Futtermittel im Archiv gefunden! Bitte in Modul 4 (Datenbank) Daten anlegen oder laden.")
    st.stop()

tab_ration, tab_analyse = st.tabs(["🥣 Ration zusammenstellen", "📊 Nährstoff-Auswertung (Ampel)"])

# --- TAB 1: RATION ZUSAMMENSTELLEN ---
with tab_ration:
    c1, c2 = st.columns([1, 2])
    
    with c1:
        st.subheader("👤 Patienten-Profil")
        p_name = st.text_input("Name des Tieres", "Balu")
        p_halter = st.text_input("Tierhalter", "Fam. Müller")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE (Niere)", "EPI", "Gastritis / IGOR", "IBD", "Herz", "Allergie"])
        
        bed_en, bed_nut = calc_bedarf(p_gew, p_art, p_aktiv, p_krank)
        st.info(f"**Ziel:** {round(bed_en)} kcal / Tag")

    with c2:
        st.subheader("🥣 Komponenten wählen")
        available_foods = st.session_state.futter_archiv["Name"].tolist()
        selected_foods = st.multiselect("Zutaten aus Archiv", available_foods)
        
        aktuelle_ration_list = []
        if selected_foods:
            for food in selected_foods:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.write(f"**{food}**")
                with col_b:
                    menge = st.number_input(f"Gramm", min_value=0, max_value=5000, value=100, key=f"menge_{food}")
                
                # Daten aus Archiv holen
                food_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == food].iloc[0]
                # Berechnete Werte für diese Menge
                calc_vals = {"Name": food, "Menge": menge}
                for n in ALL_NUTRIENTS:
                    calc_vals[n] = (food_data[n] * menge) / 100
                aktuelle_ration_list.append(calc_vals)
            
            st.session_state.aktuelle_ration = pd.DataFrame(aktuelle_ration_list)
            st.success("Ration wird live analysiert...")

# --- TAB 2: ANALYSE & AMPELSYSTEM ---
with tab_analyse:
    if 'aktuelle_ration' in st.session_state and not st.session_state.aktuelle_ration.empty:
        st.subheader(f"Nährstoff-Check für {p_name}")
        
        # Summen der Ration
        totals = st.session_state.aktuelle_ration[ALL_NUTRIENTS].sum()
        
        # Anzeige der wichtigsten Werte
        col1, col2, col3, col4 = st.columns(4)
        
        def get_ampel(ist, soll):
            if soll == 0: return "⚪ Kein Zielwert"
            diff = (ist / soll) * 100
            if 90 <= diff <= 120: return '<span class="label-green">✅ Optimal</span>'
            if diff < 90: return f'<span class="label-red">⚠️ Mangel ({round(diff)}%)</span>'
            return f'<span class="label-yellow">⬆️ Überschuss ({round(diff)}%)</span>'

        with col1:
            st.markdown(f'<div class="nutrient-card"><b>Energie</b><br>{round(totals["Energie (kcal)"])} / {round(bed_en)} kcal<br>{get_ampel(totals["Energie (kcal)"], bed_en)}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="nutrient-card"><b>Protein</b><br>{round(totals["Protein"], 1)} / {round(bed_nut["Protein"], 1)} g<br>{get_ampel(totals["Protein"], bed_nut["Protein"])}</div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="nutrient-card"><b>Calcium</b><br>{round(totals["Calcium"], 1)} / {round(bed_nut["Calcium"], 1)} mg<br>{get_ampel(totals["Calcium"], bed_nut["Calcium"])}</div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="nutrient-card"><b>Phosphor</b><br>{round(totals["Phosphor"], 1)} / {round(bed_nut["Phosphor"], 1)} mg<br>{get_ampel(totals["Phosphor"], bed_nut["Phosphor"])}</div>', unsafe_allow_html=True)

        st.divider()
        st.write("### Detaillierte Nährstoff-Übersicht")
        # Tabelle mit allen 40+ Werten anzeigen
        full_analysis = pd.DataFrame({
            "Nährstoff": ALL_NUTRIENTS,
            "In der Ration": totals.values
        })
        st.dataframe(full_analysis, use_container_width=True)
        
        # Button für Modul 3
        if st.button("📄 Ernährungsplan finalisieren & Druckvorschau"):
            st.session_state.final_totals = totals
            st.session_state.final_patient = {"Name": p_name, "Halter": p_halter, "Gewicht": p_gew, "Krank": p_krank}
            st.info("Daten für Modul 6 (Druck) vorbereitet!")
    else:
        st.info("Bitte stellen Sie im ersten Tab eine Ration zusammen, um die Analyse zu sehen.")
