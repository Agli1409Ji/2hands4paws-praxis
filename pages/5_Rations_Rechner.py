import streamlit as st
import pandas as pd

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Experten Rechner", layout="wide")

st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2rem; font-weight: bold; }
    /* Ampel-Karten Design */
    .card { padding: 15px; border-radius: 10px; margin-bottom: 5px; color: #1a1a1a !important; font-weight: bold; min-height: 120px; }
    .optimal { background-color: #2ecc71; border: 2px solid #27ae60; }
    .mangel { background-color: #f1c40f; border: 2px solid #d4ac0d; }
    .ueberschuss { background-color: #e67e22; border: 2px solid #d35400; }
    .kritisch { background-color: #e74c3c; border: 2px solid #c0392b; color: white !important; }
    
    /* Lesbare Infobox */
    .advice-box { 
        background-color: #ffffff !important; 
        color: #2c3e50 !important; 
        border: 2px solid #bdc3c7; 
        padding: 8px; 
        border-radius: 5px; 
        font-size: 0.85rem; 
        margin-top: 5px;
        font-weight: normal;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. NÄHRSTOFF-MATRIX & REFERENZWERTE ---
NUTRIENT_GROUPS = {
    "Makros": ["Energie (kcal)", "Protein", "Fett", "Rohfaser"],
    "Mineralien": ["Calcium", "Phosphor", "Magnesium", "Natrium", "Kalium", "Chlorid"],
    "Spurenelemente": ["Eisen", "Kupfer", "Zink", "Mangan", "Jod", "Selen"],
    "Vitamine": ["Vit A", "Vit D", "Vit E", "Vit B1", "Vit B2", "Vit B6", "Vit B12", "Biotin", "Folsäure", "Niacin", "Pantothensäure", "Cholin"],
    "Aminosäuren": ["Taurin", "Arginin", "Lysin", "Methionin"],
    "Fettsäuren": ["Linolsäure", "Arachidonsäure", "EPA", "DHA"]
}
ALL_NUTRIENTS = [n for sub in NUTRIENT_GROUPS.values() for n in sub]

# Standard-Multiplikatoren (NRC/FEDIAF) pro kg Stoffwechselgewicht (kg^0.75)
if 'ref_multipliers' not in st.session_state:
    st.session_state.ref_multipliers = {
        "Protein": 5.0, "Calcium": 80.0, "Phosphor": 60.0, "Magnesium": 12.0,
        "Natrium": 25.0, "Kalium": 100.0, "Eisen": 1.2, "Kupfer": 0.15,
        "Zink": 2.0, "Jod": 0.03, "Selen": 0.005, "Vit A": 100.0, 
        "Vit D": 0.3, "Vit E": 1.5, "Taurin": 10.0
    }

# --- 3. BERECHNUNGSLOGIK ---
def get_expert_advice(n_name, ratio):
    if ratio < 0.9:
        tips = {
            "Calcium": "Eierschalenpulver, Algenkalk oder Knochenmehl ergänzen.",
            "Vit A": "Leberanteil (Rind/Huhn) leicht erhöhen.",
            "Jod": "Seealgenmehl präziser dosieren.",
            "Zink": "Mehr Muskelfleisch oder spezifischen Zink-Zusatz wählen.",
            "EPA": "Lachsöl oder Algenöl hinzufügen.",
            "Energie (kcal)": "Fettanteil oder Gesamtfuttermenge erhöhen."
        }
        return tips.get(n_name, "Komponente oder Supplementierung prüfen.")
    elif ratio > 1.5:
        tips = {
            "Vit A": "Vorsicht: Leberanteil reduzieren (Gefahr der Hypervitaminose).",
            "Phosphor": "Knochenanteil oder bindegewebereiches Fleisch senken.",
            "Energie (kcal)": "Fett reduzieren, Füllstoffe (Lunge/Gemüse) erhöhen."
        }
        return tips.get(n_name, "Menge dieser Nährstoffquelle im Plan senken.")
    return "Wert optimal."

# --- 4. UI ---
st.title("⚖️ Experten-Rationsrechner & Analyse")

if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv.empty:
    st.error("⚠️ Bitte zuerst in Modul 4 Futtermittel anlegen!")
    st.stop()

tab_plan, tab_ampel, tab_ref = st.tabs(["🥣 Ration planen", "📊 Nährstoff-Check & Beratung", "⚙️ Referenzwerte & Settings"])

# --- TAB 1: RATION PLANEN ---
with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Patient")
        p_name = st.text_input("Name", "Balu")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 25.0)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"])
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.2)
        p_krank = st.multiselect("Diagnosen", ["CNE", "IGOR", "IBD", "Allergie"])

    with c2:
        st.subheader("🥣 Zusammenstellung")
        selected = st.multiselect("Zutaten", st.session_state.futter_archiv["Name"].tolist())
        aktuelle_ration = []
        for s in selected:
            m = st.number_input(f"{s} (g)", 0, 5000, 100, key=f"m_{s}")
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
            aktuelle_ration.append({"data": f_data, "menge": m})

# --- TAB 2: NÄHRSTOFF-CHECK ---
with tab_ampel:
    st.subheader(f"Nährstoff-Analyse für {p_name}")
    
    # Bedarfsberechnung
    stoff_gew = p_gew**0.75
    energie_basis = 95 if p_art == "Hund" else 75
    k_faktor = 0.85 if p_kastriert == "Ja" else 1.0
    ziel_en = energie_basis * stoff_gew * p_aktiv * k_faktor
    
    # Nährstoff-Summierung
    totals = {n: 0.0 for n in ALL_NUTRIENTS}
    for item in aktuelle_ration:
        for n in ALL_NUTRIENTS:
            totals[n] += (item["data"][n] * item["menge"] / 100)

    # Anzeige in Gruppen
    for group, nutrients in NUTRIENT_GROUPS.items():
        st.write(f"### {group}")
        cols = st.columns(3)
        for i, n in enumerate(nutrients):
            target = st.session_state.ref_multipliers.get(n, 0.0) * stoff_gew
            if n == "Energie (kcal)": target = ziel_en
            
            if target > 0:
                ist = totals[n]
                ratio = ist / target
                
                # Farb-Logik
                css_class = "optimal"
                status = "Optimal"
                if ratio < 0.9: css_class, status = "mangel", "Mangel"
                if ratio < 0.5: css_class, status = "kritisch", "Kritisch!"
                if ratio > 1.2: css_class, status = "ueberschuss", "Überschuss"

                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="card {css_class}">
                        {n}<br>
                        <span style="font-size: 0.8rem;">Ist: {round(ist,2)} / Soll: {round(target,2)}</span><br>
                        Status: {status} ({round(ratio*100)}%)
                    </div>
                    <div class="advice-box">
                        💡 {get_expert_advice(n, ratio)}
                    </div>
                    """, unsafe_allow_html=True)

# --- TAB 3: REFERENZWERTE ---
with tab_ref:
    st.subheader("Wissenschaftliche Basis (NRC / FEDIAF)")
    st.write("Diese Werte definieren den Bedarf pro kg Stoffwechselgewicht ($kg^{0.75}$) pro Tag.")
    
    edited_refs = st.data_editor(st.session_state.ref_multipliers, use_container_width=True)
    if st.button("💾 Referenzwerte für diese Sitzung speichern"):
        st.session_state.ref_multipliers = edited_refs
        st.success("Referenzwerte aktualisiert!")
    
    st.info("""
    **Info zu den Quellen:**
    - **NRC (2006):** National Research Council - Standard für Mindestbedarf.
    - **FEDIAF (2024):** Europäischer Verband der Heimtierfutterindustrie - Praxisnahe Richtwerte.
    - Die Werte hier sind als 'Recommended Allowance' (Empfohlene Menge) für ausgewachsene Tiere hinterlegt.
    """)
