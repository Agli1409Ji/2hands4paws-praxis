import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Rationsrechner", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 8px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; border: 1px solid #bdc3c7; }
    .optimal { background-color: #2ecc71; }
    .mangel { background-color: #f1c40f; }
    .ueberschuss { background-color: #e67e22; }
    .kritisch { background-color: #e74c3c; color: white !important; }
    /* Optimierte Lesbarkeit der Tipps */
    .advice-box { 
        background-color: #ffffff !important; 
        color: #1a1a1a !important; 
        border: 2px solid #16a085; 
        padding: 10px; 
        border-radius: 5px; 
        font-size: 0.95rem; 
        margin-top: 4px;
        font-weight: 500;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# --- 2. LOGIK FÜR DYNAMISCHE NÄHRWERTE ---
# Diese Funktion erkennt automatisch alle Spalten aus Ihrer Datenbank
def get_ration_sum(selected_items):
    total = {}
    is_alleinfutter = False
    
    for item in selected_items:
        f_data = item['data']
        menge_faktor = item['Menge'] / 100.0 # Basis 100g
        
        if f_data.get('Alleinfutter?', False):
            is_alleinfutter = True
            
        for col in f_data.index:
            if any(unit in col for unit in ["(g)", "(mg)", "(µg)", "(IE)", "kcal"]):
                val = pd.to_numeric(f_data[col], errors='coerce')
                if not pd.isna(val):
                    total[col] = total.get(col, 0.0) + (val * menge_faktor)
    return total, is_alleinfutter

# --- 3. UI ---
st.title("⚖️ Experten-Rationscheck")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Datenbank nicht geladen. Bitte in Modul 4 die Daten laden.")
    st.stop()

tab_plan, tab_analyse = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Analyse & Beratung"])

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tier-Profil")
        p_name = st.text_input("Name", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2)
        
    with c2:
        st.subheader("🥣 Komponenten")
        sel_names = st.multiselect("Zutaten aus Datenbank", st.session_state.futter_archiv["Name"].tolist())
        akt_ration = []
        for name in sel_names:
            col_x, col_y = st.columns([3,1])
            with col_y:
                m = st.number_input(f"Gramm", 0, 5000, 100, key=f"m_{name}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            akt_ration.append({"Name": name, "Menge": m, "data": f_data})

# --- ANALYSE-BERECHNUNG ---
if akt_ration:
    totals, has_alleinfutter = get_ration_sum(akt_ration)
    
    with tab_analyse:
        if has_alleinfutter:
            st.success("✅ Diese Ration enthält ein markiertes Alleinfutter/Diätfutter. Die Grundversorgung ist primär hierüber gedeckt.")
        
        st.subheader(f"Nährstoff-Check für {p_name}")
        
        # Beispiel-Auswertung für Hauptwerte (weitere analog ergänzen)
        cols = st.columns(3)
        check_nutrients = [("Protein (g)", 5.0), ("Calcium (mg)", 80.0), ("Phosphor (mg)", 60.0)]
        
        stoff_gew = p_gew**0.75
        for i, (n_name, factor) in enumerate(check_nutrients):
            bed = factor * stoff_gew
            ist = totals.get(n_name, 0.0)
            ratio = ist / bed if bed > 0 else 1.0
            
            status = "optimal" if 0.9 <= ratio <= 1.2 else ("mangel" if ratio < 0.9 else "ueberschuss")
            with cols[i % 3]:
                st.markdown(f"""<div class="card {status}">{n_name}<br>{round(ist,1)} / {round(bed,1)}</div>""", unsafe_allow_html=True)
                st.markdown(f"""<div class="advice-box">💡 Tipp: {"Mehr Fleischanteil" if ratio < 0.9 and "Protein" in n_name else "Anpassung prüfen."}</div>""", unsafe_allow_html=True)

        st.divider()
        st.writ

![image](https://storage.googleapis.com/ai-resource-bucket/AI_Mavl/target_file/1798198301.7358272-4844842a06e5cd75eaf6bebb8a3da5c1.jpg)
