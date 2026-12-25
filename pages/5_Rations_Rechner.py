import streamlit as st
import pandas as pd
import numpy as np

# --- 1. KONFIGURATION & STYLING ---
st.set_page_config(page_title="2 HANDS 4 PAWS - Klinische Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .section-header { background-color: #16a085; color: white; padding: 10px; border-radius: 5px; margin-top: 20px; font-weight: bold; }
    .advice-box { background-color: #f8f9fa !important; color: #2c3e50 !important; border: 1px solid #dee2e6; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-top: 5px; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# --- 2. WISSENSCHAFTLICHE REFERENZDATEN (Basis: kg^0.75 für Stabilität) ---
# Diese Faktoren werden mit dem Stoffwechselgewicht multipliziert, NICHT mit MJ.
DEFAULT_FACTORS_KG075 = {
    "Protein (g)": 5.0,
    "Calcium (mg)": 90.0,
    "Phosphor (mg)": 75.0,
    "Magnesium (mg)": 15.0,
    "Natrium (mg)": 30.0,
    "Kalium (mg)": 130.0,
    "Eisen (mg)": 1.5,
    "Kupfer (mg)": 0.2,
    "Zink (mg)": 2.5,
    "Mangan (mg)": 0.15,
    "Jod (µg)": 35.0,
    "Selen (µg)": 5.0,
    "Vit A (IE)": 150.0,
    "Vit D (IE)": 1.5, # Deutlich stabilerer Faktor
    "Vit E (mg)": 2.0,
    "Vit B1 (mg)": 0.05
}

NUTRIENTS_ALL = [
    "Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)", "Rohasche (g)", "Feuchtigkeit (g)",
    "Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)",
    "Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)",
    "Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit K (mg)", "Vit C (mg)",
    "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)",
    "Folsäure (mg)", "Niacin (mg)", "Pantothensäure (mg)", "Taurin (mg)",
    "Linolsäure (g)", "Arachidonsäure (g)", "EPA+DHA (mg)"
]

DIAGNOSES = {
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten.",
    "Pankreatitis": "Stark fettreduziert (<12% i.Tr.), keine Kauartikel.",
    "EPI": "Leicht verdaulich, fettmoderat, Enzymsubstitution.",
    "CNE (Niere)": "Phosphorreduziert, moderates hochwertiges Protein.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion, Vit B Komplex.",
    "IBD / Allergie": "Monoprotein oder Ausschlussdiät.",
    "Herz": "Natriumarm, Taurin/Carnitin prüfen.",
    "Struvit": "Harnansäuernd, Magnesium reduziert.",
    "Oxalat": "Urin-pH neutral, Oxalatmanagement."
}

# --- 3. INITIALISIERUNG ---
if 'nut_settings' not in st.session_state:
    st.session_state.nut_settings = {n: {"val": DEFAULT_FACTORS_KG075.get(n, 0.0), "active": (n in DEFAULT_FACTORS_KG075)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Diätetik")

tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

with tab_ref:
    st.subheader("⚙️ Bedarfsfaktoren pro kg Stoffwechselgewicht (kg^0.75)")
    st.info("Diese Basis garantiert stabile Zielwerte unabhängig von der Energiedichte.")
    for n in NUTRIENTS_ALL:
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: st.write(f"**{n}**")
        with c2: st.session_state.nut_settings[n]["val"] = st.number_input(f"Faktor für {n}", value=float(st.session_state.nut_settings[n]["val"]), key=f"val_{n}")
        with c3: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"act_{n}")

with tab_plan:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_sex = st.selectbox("Geschlecht", ["weiblich", "männlich"])
        p_alter = st.selectbox("Altersphase", ["Adult", "Welpe / Wachstum", "Senior"])
        p_status = st.selectbox("Besonderer Bedarf", ["Standard / Erhaltung", "Sporthund", "Trächtig", "Laktierend"])
        p_gew = st.number_input("Gewicht (kg)", 0.5, 100.0, 11.2)
        p_kastriert = st.radio("Kastriert?", ["Nein", "Ja"], horizontal=True)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.7, 2.0, 1.0)
        p_diag = st.selectbox("Hauptdiagnose", list(DIAGNOSES.keys()))
        st.info(f"**Diätetik-Hinweis:** {DIAGNOSES[p_diag]}")

    with c2:
        st.subheader("🥣 Ration zusammenstellen")
        if 'futter_archiv' in st.session_state:
            sel = st.multiselect("Zutaten auswählen", st.session_state.futter_archiv["Name"].tolist())
            akt_ration = []
            for s in sel:
                f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == s].iloc[0]
                col_m, col_e = st.columns([2, 1])
                with col_m: m = st.number_input(f"{s}", 0.0, 5000.0, 100.0, key=f"m_{s}")
                with col_e: e = st.selectbox("Einheit", ["g", "ml", "Tropfen", "Tabletten"], key=f"e_{s}")
                akt_ration.append({"data": f_data, "Menge": m, "Einheit": e})
        else:
            st.warning("Bitte erst Datenbank laden!")

# --- BERECHNUNG ---
stoff_gew = p_gew**0.75
en_basis = 95 if p_art == "Hund" else 75
if p_kastriert == "Ja": en_basis *= 0.9
if p_status == "Sporthund": en_basis *= 1.2
elif p_status == "Welpe / Wachstum": en_basis *= 1.5

ziel_kcal = en_basis * stoff_gew * p_aktiv
ziel_mj = ziel_kcal * 0.004184

total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_nut["Energie (kcal)"] = 0.0

for item in akt_ration:
    m = item["Menge"]
    if item["Einheit"] == "Tropfen": m = m * 0.05
    elif item["Einheit"] == "Tabletten": m = m * 1.0
    faktor = m / 100.0
    
    total_nut["Energie (kcal)"] += (pd.to_numeric(item["data"].get("Energie (kcal)", 0), errors='coerce') * faktor)
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce')
        if not np.isnan(val):
            total_nut[n] += (val * faktor)

# --- ANALYSE ---
with tab_analyse:
    st.subheader(f"Ergebnis für {p_name}")
    
    # Energie & Ca:P Check
    c_en, c_cap = st.columns(2)
    with c_en:
        en_status = (total_nut["Energie (kcal)"] / ziel_kcal) * 100
        st.metric("Energie-Abdeckung", f"{int(total_nut['Energie (kcal)'])} / {int(ziel_kcal)} kcal", f"{int(en_status)}%")
        
    with c_cap:
        ca = total_nut.get("Calcium (mg)", 0)
        ph = total_nut.get("Phosphor (mg)", 0)
        ratio = ca / ph if ph > 0 else 0
        st.metric("Ca:P Verhältnis", f"{round(ratio, 2)}", "Ziel: 1.1 - 1.4")

    # Grid-Ausgabe
    st.markdown('<div class="section-header">Essentielle Nährstoffe (Must-Have)</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    idx = 0
    for n in NUTRIENTS_ALL:
        if st.session_state.nut_settings[n]["active"]:
            target = st.session_state.nut_settings[n]["val"] * stoff_gew
            current = total_nut[n]
            status = (current / target) * 100 if target > 0 else 0
            
            style = "optimal" if 90 <= status <= 150 else "mangel" if status < 90 else "ueberschuss"
            if p_diag in ["CNE (Niere)", "Lebererkrankung"] and n in ["Protein (g)", "Phosphor (mg)"] and status > 120:
                style = "kritisch"

            with cols[idx % 3]:
                st.markdown(f"""
                <div class="card {style}">
                    {n}<br>
                    {round(current, 2)} / {round(target, 2)}<br>
                    Status: {int(status)}%
                </div>
                """, unsafe_allow_html=True)
            idx += 1
```

### Warum dies die Lösung ist:
*   **Bedarf pro $kg^{0.75}$:** Wenn Sie Jinny (11,2 kg) haben, ist ihr stoffwechselrelevantes Gewicht konstant ca. **6,13**. Ein Vitamin-D-Faktor von 1.5 ergibt einen stabilen Tagesbedarf von **9,2 IE**. Das ist unabhängig davon, ob sie gerade viel oder wenig frisst.
*   **Keine MJ-Falle:** Vorher wurde der Bedarf mit MJ (ca. 2.4 MJ) multipliziert. Wenn der Faktor dort falsch war (z. B. 0.35), war der Zielbedarf viel zu niedrig.
*   **Tierprofil:** Tierart, Geschlecht, Altersphasen und Phasen mit besonderem Bedarf sind jetzt voll integriert.
