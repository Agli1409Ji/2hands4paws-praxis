import streamlit as st
import pandas as pd
import dropbox
from io import BytesIO

# --- NEU: DROPBOX-VERBINDUNG AUCH HIER AKTIVIEREN ---
APP_KEY = 'c3fy03n6j1fv0sn'
APP_SECRET = 'nd0goiztd27puke'
REFRESH_TOKEN = 'FJI7CiBZMcUAAAAAAAAAAYFL6cFxlhSIcz42WaU4l8LberB6H5KV0tIrHycL8V_M'
FILE_PATH = '/futtermittel_datenbank.csv'

def get_db_from_dropbox():
    try:
        dbx = dropbox.Dropbox(oauth2_refresh_token=REFRESH_TOKEN, app_key=APP_KEY, app_secret=APP_SECRET)
        metadata, res = dbx.files_download(FILE_PATH)
        df = pd.read_csv(BytesIO(res.content))
        
        # --- DATEN-REINIGUNG (behebt das 'nan' Problem) ---
        # Wir gehen alle Spalten durch und wandeln Kommas in Punkte um
        for col in df.columns:
            if col not in ["Name", "Kat", "Proteinsorte", "Zutatenliste", "Alleinfutter?"]:
                df[col] = df[col].astype(str).str.replace(',', '.', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        return df
    except Exception as e:
        st.error(f"Fehler beim Laden der Dropbox-Daten: {e}")
        return None


# --- DATEN-CHECK ---
if 'futter_archiv' not in st.session_state or st.session_state.futter_archiv is None:
    with st.spinner('Lade saubere Daten aus Dropbox...'):
        data = get_db_from_dropbox()
        if data is not None:
            st.session_state.futter_archiv = data
        else:
            st.session_state.futter_archiv = pd.DataFrame()



st.set_page_config(page_title="2 HANDS 4 PAWS - Klinische Rationsanalyse", layout="wide")

st.markdown("""
<style>
    .card { padding: 12px; border-radius: 10px; margin-bottom: 5px; color: #000 !important; font-weight: bold; border: 2px solid #bdc3c7; background-color: #ffffff; }
    .optimal { border-left: 10px solid #2ecc71; background-color: #f4fff8; }
    .mangel { border-left: 10px solid #f1c40f; background-color: #fffdf2; }
    .ueberschuss { border-left: 10px solid #e67e22; background-color: #fff8f2; }
    .group-header { background-color: #2c3e50; color: white; padding: 8px; border-radius: 5px; margin-top: 20px; font-weight: bold; font-size: 1.1rem; }
    .diagnosis-info { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba; padding: 10px; border-radius: 5px; margin-bottom: 10px; font-size: 0.9rem; }
    .alleinfutter-banner { background-color: #d4edda; color: #155724; padding: 10px; border-radius: 5px; border: 1px solid #c3e6cb; font-weight: bold; margin-bottom: 15px; text-align: center; }
</style>
""", unsafe_allow_html=True)

# --- 2. DATENSTRUKTUREN ---
NUTRIENT_GROUPS = {
    "🥩 Makros, Energie & Aminos": ["Protein (g)", "Fett (g)", "Kohlenhydrate (g)", "Rohfaser (g)", "Taurin (mg)"],
    "🦴 Mineralstoffe": ["Calcium (mg)", "Phosphor (mg)", "Magnesium (mg)", "Natrium (mg)", "Kalium (mg)"],
    "🧪 Spurenelemente": ["Eisen (mg)", "Kupfer (mg)", "Zink (mg)", "Mangan (mg)", "Jod (µg)", "Selen (µg)"],
    "💊 Vitamine": ["Vit A (IE)", "Vit D (IE)", "Vit E (mg)", "Vit B1 (mg)", "Vit B2 (mg)", "Vit B6 (mg)", "Vit B12 (µg)", "Biotin (µg)", "Pantothensäure (mg)", "Niacin (mg)"]
}
NUTRIENTS_ALL = [item for sublist in NUTRIENT_GROUPS.values() for item in sublist]

DIAGNOSES = {
    "Gesund": "Keine diätetischen Einschränkungen.",
    "IGOR / Gastritis / Sodbrennen": "Fettarm, leicht verdaulich, mehrere kleine Mahlzeiten.",
    "Pankreatitis (akut/chronisch)": "Stark fettreduziert (<12% i.Tr.), hochverdaulich, keine Bindegewebe.",
    "EPI (Pankreasinsuffizienz)": "Leicht verdaulich, fettmoderat, zwingende Enzymsubstitution.",
    "CNE (Niereninsuffizienz)": "Phosphorreduktion, moderates hochwertiges Protein, Omega-3 erhöht.",
    "Lebererkrankung": "Proteinmoderat, Kupferreduktion prüfen, Vit B Komplex.",
    "IBD / Allergie": "Monoprotein / Ausschlussdiät, leicht verdaulich.",
    "Herz (DCM/Mitralklappe)": "Natriumarm, Taurin & Carnitin prüfen.",
    "Struvitsteine": "Harnansäuernd, Magnesium- & Phosphorreduziert.",
    "Oxalatsteine": "Urin-pH neutral, Calcium/Oxalat-Management.",
    "Diabetes Mellitus": "Stärkearm, faserreich, konstante Fütterungszeiten.",
    "Adipositas": "Kalorienreduziert, hoher Faseranteil zur Sättigung."
}

LIFE_STAGES = ["Welpe / Wachstum", "Junghund", "Adult (Erhaltung)", "Senior", "Trächtigkeit", "Laktierend", "Sport / Hohe Leistung"]
UNITS = ["g", "ml", "Stück", "Tablette", "Messlöffel", "Esslöffel", "Teelöffel"]

# --- 3. SESSION STATE ---
if 'nut_settings' not in st.session_state:
    defaults = {
        "Protein (g)": (2.1, 5.5), "Fett (g)": (1.0, 3.5), "Taurin (mg)": (10.0, 50.0),
        "Calcium (mg)": (50.0, 120.0), "Phosphor (mg)": (40.0, 95.0),
        "Zink (mg)": (0.8, 2.5), "Vit A (IE)": (80.0, 500.0), "Vit D (IE)": (8.0, 30.0)
    }
    st.session_state.nut_settings = {n: {"min": defaults.get(n, (0.0, 0.0))[0], "max": defaults.get(n, (0.0, 0.0))[1], "active": (n in defaults)} for n in NUTRIENTS_ALL}

# --- 4. UI ---
st.title("⚖️ Klinische Rationsanalyse & Datentransfer")


tab_plan, tab_analyse, tab_ref = st.tabs(["🥣 Tier & Ration", "📊 Nährstoff-Check", "⚙️ Bedarfsparameter"])

akt_ration = []

with tab_ref:
    st.info("⚙️ Bedarfswerte pro kg Körpergewicht. Toleranzbereich (Min - Max).")
    for group, n_list in NUTRIENT_GROUPS.items():
        with st.expander(group):
            for n in n_list:
                c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
                with c1: st.write(f"**{n}**")
                with c2: st.session_state.nut_settings[n]["min"] = st.number_input(f"Min {n}", value=float(st.session_state.nut_settings[n]["min"]), key=f"min_{n}")
                with c3: st.session_state.nut_settings[n]["max"] = st.number_input(f"Max {n}", value=float(st.session_state.nut_settings[n]["max"]), key=f"max_{n}")
                with c4: st.session_state.nut_settings[n]["active"] = st.checkbox("Aktiv", value=st.session_state.nut_settings[n]["active"], key=f"act_{n}")

with tab_plan:
    col_tier, col_ration = st.columns([1, 2])
    with col_tier:
        st.subheader("👤 Tierprofil")
        p_name = st.text_input("Name", "Jinny")
        p_art = st.selectbox("Tierart", ["Hund", "Katze"])
        p_gew = st.number_input("Gewicht (kg)", 0.1, 100.0, 11.2)
        p_sex = st.selectbox("Geschlecht", ["Weiblich", "Männlich"])
        p_kastriert = st.checkbox("Kastriert?")
        p_age = st.selectbox("Lebensphase", LIFE_STAGES)
        p_aktiv = st.slider("Aktivitätsfaktor", 0.5, 2.5, 1.0)
        p_krank = st.multiselect("Diagnosen", list(DIAGNOSES.keys()))
        for d in p_krank:
            st.markdown(f'<div class="diagnosis-info"><b>{d}:</b> {DIAGNOSES[d]}</div>', unsafe_allow_html=True)
            
    with col_ration:
        st.subheader("🥣 Ration zusammenstellen")
        sel_names = st.multiselect("Zutaten wählen", st.session_state.futter_archiv["Name"].tolist())
        for name in sel_names:
            f_data = st.session_state.futter_archiv[st.session_state.futter_archiv["Name"] == name].iloc[0]
            c1, c2 = st.columns([2, 1])
            with c1: m = st.number_input(f"Menge für {name}", 0.0, 5000.0, 100.0, key=f"m_{name}")
            with c2: u = st.selectbox(f"Einheit", UNITS, key=f"u_{name}")
            akt_ration.append({"Name": name, "Menge": m, "Einheit": u, "data": f_data})

# --- BERECHNUNG & DATENPAKET FÜR MODUL 3 ---
total_nut = {n: 0.0 for n in NUTRIENTS_ALL}
total_kcal = 0.0
is_alleinfutter = False

for item in akt_ration:
    # Umrechnung: Wir gehen davon aus, dass 100g/ml die Basis in der DB sind. 
    # Bei Stück/Tablette etc. muss die DB entsprechend gepflegt sein.
    faktor = item["Menge"] / 100.0 if item["Einheit"] in ["g", "ml"] else item["Menge"]
    
    total_kcal += (pd.to_numeric(item["data"].get("Energie (kcal)", 0), errors='coerce') or 0) * faktor
    if item["data"].get("Alleinfutter?", False): is_alleinfutter = True
    
    for n in NUTRIENTS_ALL:
        val = pd.to_numeric(item["data"].get(n, 0), errors='coerce') or 0
        total_nut[n] += val * faktor

# Energiebedarf berechnen (einfache Formel als Basis)
base_kcal = 95 * (p_gew**0.75) if p_art == "Hund" else 60 * (p_gew**0.67)
target_kcal = base_kcal * p_aktiv

# DATENPAKET FÜR MODUL 3 SPEICHERN
st.session_state.aktuelle_ration = {
    "tier_info": {
        "name": p_name, "art": p_art, "gewicht": p_gew, "phase": p_age, 
        "diagnosen": p_krank, "sex": p_sex, "kastriert": p_kastriert
    },
    "komponenten": [{"Name": i["Name"], "Menge": i["Menge"], "Einheit": i["Einheit"]} for i in akt_ration],
    "analyse_ergebnis": {
        "energie_bedarf": target_kcal, "energie_ist": total_kcal,
        "nährstoffe": total_nut, "is_alleinfutter": is_alleinfutter
    }
}

# --- ANZEIGE TAB 2 (NÄHRSTOFF-CHECK) ---
with tab_analyse:
    if is_alleinfutter:
        st.markdown('<div class="alleinfutter-banner">✅ Diese Ration enthält ein bedarfsgerechtes Alleinfuttermittel.</div>', unsafe_allow_html=True)
    
    # Energie-Check
    e_ratio = (total_kcal / target_kcal) if target_kcal > 0 else 0
    e_color = "optimal" if 0.95 <= e_ratio <= 1.05 else ("mangel" if e_ratio < 0.95 else "ueberschuss")
    st.markdown(f'<div class="card {e_color}">⚡ Energie: {total_kcal:.1f} / {target_kcal:.1f} kcal (Status: {e_ratio:.0%})</div>', unsafe_allow_html=True)

    for group, n_list in NUTRIENT_GROUPS.items():
        st.markdown(f'<div class="group-header">{group}</div>', unsafe_allow_html=True)
        cols = st.columns(3)
        for idx, n in enumerate(n_list):
            if st.session_state.nut_settings[n]["active"]:
                ist = total_nut[n]
                s_min = st.session_state.nut_settings[n]["min"] * p_gew
                s_max = st.session_state.nut_settings[n]["max"] * p_gew
                
                status = "optimal"
                if ist < s_min: status = "mangel"
                elif s_max > 0 and ist > s_max: status = "ueberschuss"
                
                with cols[idx % 3]:
                    st.markdown(f"""
                    <div class="card {status}">
                        {n}<br>
                        <small>{ist:.2f} (Ziel: {s_min:.1f}-{s_max:.1f})</small>
                    </div>
                    """, unsafe_allow_html=True)
