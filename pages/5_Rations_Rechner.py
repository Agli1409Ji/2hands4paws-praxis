import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsrechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    .stTabs [role="tablist"] { margin-bottom: 20px; }
    /* Lesbare Ampel-Karten */
    .card { padding: 15px; border-radius: 10px; margin-bottom: 10px; color: #1a1a1a; font-weight: 500; }
    .optimal { background-color: #2ecc71; border-left: 8px solid #27ae60; }
    .mangel { background-color: #f1c40f; border-left: 8px solid #d4ac0d; }
    .kritisch { background-color: #e74c3c; border-left: 8px solid #c0392b; color: white; }
    .advice-box { background-color: #f8f9fa; border: 1px solid #dee2e6; padding: 10px; border-radius: 5px; font-style: italic; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-MATRIX ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit B1", "Vit B12"],
    "Zusätze": ["Taurin"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# --- 3. LOGIK: BEDARFSWERTE & TIPPS ---
def get_advice(n_name, status):
    if status == "Mangel":
        tips = {
            "Calcium": "Eierschalenpulver, Algenkalk oder Knochenmehl hinzufügen.",
            "Phosphor": "Fleischanteil oder Knochenanteil leicht erhöhen.",
            "Vit A": "Anteil an Leber (Rind/Huhn) erhöhen.",
            "Zink": "Zink-Zusatz oder mehr Muskelfleisch/Innereien prüfen.",
            "Jod": "Seealgenmehl-Dosierung anpassen.",
            "Energie (kcal)": "Fettanteil oder Gesamtfuttermenge erhöhen.",
            "Protein": "Anteil an hochwertigem Muskelfleisch steigern.",
            "EPA/DHA": "Lachsöl oder Krillöl hinzufügen."
        }
        return tips.get(n_name, "Zusatzfutter oder Komponente prüfen.")
    elif status == "Überschuss":
        tips = {
            "Phosphor": "Bindegewebereiches Fleisch oder Knochen reduzieren.",
            "Energie (kcal)": "Fettanteil senken oder Füllstoffe (Lunge/Gemüse) erhöhen.",
            "Vit A": "Leberanteil reduzieren (Gefahr der Hypervitaminose).",
            "Natrium": "Salzzugabe oder stark natriumhaltige Zusätze prüfen."
        }
        return tips.get(n_name, "Menge dieser Komponente im Plan reduzieren.")
    return "Wert liegt im Zielbereich."

def calc_bedarf(gew, art, aktiv, kastriert, krank):
    stoff_gew = gew**0.75
    # Energie-Basis (NRC)
    base_energy = 95 if art == "Hund" else 75
    # Anpassung Kastration (ca. 10-20% weniger)
    k_faktor = 0.9 if kastriert == "Ja" else 1.0
    bed_en = base_energy * stoff_gew * aktiv * k_faktor
    
    # Vereinfachte Bedarfsmatrix (Beispiele pro Tag)
    bedarfe = {
        "Energie (kcal)": bed_en,
        "Protein": 5.0 * stoff_gew,
        "Calcium": 80 * stoff_gew, # mg
        "Phosphor": 60 * stoff_gew, # mg
        "Magnesium": 12 * stoff_gew,
        "Zink": 1.0 * stoff_gew,
        "Kupfer": 0.1 * stoff_gew,
        "Jod": 0.015 * stoff_gew,
        "Vit A": 80 * stoff_gew, # IE
        "Vit D": 0.25 * stoff_gew,
        "Taurin": 0.05 * gew if art == "Katze" else 0.0 # mg
    }
    return bedarfe

# --- 4. UI ---
st.title("⚖️ Rations-Konfigurator & Experten-Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Datenbank leer! Bitte zuerst in 'Futtermittel Datenbank' Daten laden.")
    st.stop()

tab_plan, tab_ampel = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Check & Beratung"])

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Patient")
        p_name = st.text_input("Tiername", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"])
        p_aktiv = st.select_slider("Aktivität", options=[0.8, 1.0, 1.2, 1.4, 1.6], value=1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE", "EPI", "Gastritis", "Allergie"])
        
        bed_dict = calc_bedarf(p_gew, p_art, p_aktiv, p_kastriert, p_krank)
        st.metric("Ziel-Energie", f"{round(bed_dict['Energie (kcal)'])} kcal")

    with c2:
        st.subheader("🥣 Komponenten")
        foods = st.multiselect("Zutaten wählen", st.session_state.futter_archiv["Name"].tolist())
        ration_list = []
        for f in foods:
            m = st.number_input(f"Gramm {f}", 0, 5000, 100, key=f"m_{f}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == f].iloc[0]
            row = {"Name": f, "Menge": m}
            for n in ALL_NUTRIENTS:
                row[n] = (f_data.get(n, 0) * m / 100)
            ration_list.append(row)
        
        if ration_list:
            df_ration = pd.DataFrame(ration_list)
            st.session_state.current_totals = df_ration[ALL_NUTRIENTS].sum()

with tab_ampel:
    if 'current_totals' in st.session_state:
        st.subheader(f"Nährstoff-Check für {p_name}")
        
        # Grid für Ampel-Karten
        cols = st.columns(3)
        for i, (n_name, target) in enumerate(bed_dict.items()):
            actual = st.session_state.current_totals.get(n_name, 0)
            diff_pct = (actual / target * 100) if target > 0 else 0
            
            # Status bestimmen
            if diff_pct < 90: status, style = "Mangel", "mangel"
            elif diff_pct > 120: status, style = "Überschuss", "kritisch"
            else: status, style = "Optimal", "optimal"
            
            with cols[i % 3]:
                st.markdown(f"""
                <div class="card {style}">
                    <div style="font-size: 1.1rem; border-bottom: 1px solid rgba(0,0,0,0.1); margin-bottom: 5px;">{n_name}</div>
                    <b>{round(actual, 2)} / {round(target, 2)}</b><br>
                    Status: {status} ({round(diff_pct)}%)
                </div>
                """, unsafe_allow_html=True)
                if status != "Optimal":
                    st.markdown(f'<div class="advice-box">💡 {get_advice(n_name, status)}</div>', unsafe_allow_html=True)
    else:
        st.info("Bitte erst Komponenten im Tab 'Ration planen' hinzufügen.")
