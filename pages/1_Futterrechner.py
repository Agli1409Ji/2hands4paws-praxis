import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

st.set_page_config(page_title="2 HANDS 4 PAWS - Futterrechner Pro", page_icon="🐾", layout="wide")

# CSS: Druckansicht und Kontrast
st.markdown("""
<style>
    .main-header { color: #16a085; font-size: 2.2rem; font-weight: bold; margin-bottom: 0px; }
    .sub-header { color: #2c3e50; font-size: 1.1rem; margin-bottom: 20px; }
    .section-title { color: #16a085; border-bottom: 2px solid #16a085; padding-bottom: 5px; margin-top: 15px; margin-bottom: 15px; }
    
    .praxis-warn-box {
        background-color: #fff3cd !important;
        border-left: 6px solid #e67e22 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #1a252f !important;
        font-weight: 500 !important;
    }
    .praxis-solution-box {
        background-color: #fbeee6 !important;
        border-left: 6px solid #d35400 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #1a252f !important;
        font-weight: 500 !important;
    }
    .praxis-ok-box {
        background-color: #d4edda !important;
        border-left: 6px solid #27ae60 !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        border-radius: 4px !important;
        color: #155724 !important;
        font-weight: 500 !important;
    }
    @media print {
        [data-testid="stSidebar"], .no-print, header, footer { display: none !important; }
        body, .main { background: white !important; color: black !important; }
    }
</style>
""", unsafe_allow_html=True)

# Header
col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("https://storage.googleapis.com/ai-resource-bucket/aichat_android/d86ec92da2436b70a693107bbe3ecb39.png", width=130)
with col_title:
    st.markdown('<div class="main-header">2 HANDS 4 PAWS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tierheilpraxis & Ernährungsberatung • Rationskalkulator nach FEDIAF</div>', unsafe_allow_html=True)

# Datenbank (Alleinfuttermittel sind mit bedarfsdeckenden FEDIAF-Standardwerten vorbelegt)
if "feed_db" not in st.session_state:
    st.session_state.feed_db = {
        "Rindermuskelfleisch (mager)": {
            "kat": "Fleisch", "hersteller": "Metzger", "typ": "Einzelfutter",
            "kcal": 115, "feuchte": 74.0, "rf": 0.0, "ra": 1.1, "protein": 21.0, "fett": 3.0,
            "ca": 10, "p": 190, "mg": 22, "na": 65, "k": 340, "fe": 2.5, "cu": 0.15, "zn": 4.5, "mn": 0.02, "i": 3.0, "se": 18.0,
            "vit_a": 20, "vit_d": 5, "vit_e": 0.5
        },
        "Hühnerbrust (mager)": {
            "kat": "Fleisch", "hersteller": "Metzger", "typ": "Einzelfutter",
            "kcal": 105, "feuchte": 75.0, "rf": 0.0, "ra": 1.2, "protein": 23.0, "fett": 1.5,
            "ca": 11, "p": 200, "mg": 28, "na": 60, "k": 320, "fe": 0.9, "cu": 0.06, "zn": 1.0, "mn": 0.02, "i": 5.0, "se": 15.0,
            "vit_a": 25, "vit_d": 4, "vit_e": 0.3
        },
        "Rinderleber": {
            "kat": "Innereien", "hersteller": "Metzger", "typ": "Einzelfutter",
            "kcal": 135, "feuchte": 71.0, "rf": 0.0, "ra": 1.4, "protein": 20.0, "fett": 3.8,
            "ca": 8, "p": 350, "mg": 18, "na": 80, "k": 330, "fe": 7.0, "cu": 4.50, "zn": 4.0, "mn": 0.30, "i": 12.0, "se": 40.0,
            "vit_a": 38000, "vit_d": 40, "vit_e": 0.8
        },
        "Kartoffeln (gekocht)": {
            "kat": "Kohlenhydrate", "hersteller": "-", "typ": "Einzelfutter",
            "kcal": 70, "feuchte": 78.0, "rf": 1.4, "ra": 0.9, "protein": 1.8, "fett": 0.1,
            "ca": 6, "p": 50, "mg": 20, "na": 2, "k": 410, "fe": 0.8, "cu": 0.10, "zn": 0.3, "mn": 0.15, "i": 1.5, "se": 1.0,
            "vit_a": 0, "vit_d": 0, "vit_e": 0.1
        },
        "Nassfutter Sensitiv (Alleinfutter)": {
            "kat": "Nassfutter", "hersteller": "Vet-Concept", "typ": "Alleinfutter",
            "kcal": 102, "feuchte": 78.0, "rf": 0.5, "ra": 2.1, "protein": 10.5, "fett": 6.0,
            "ca": 280, "p": 220, "mg": 25, "na": 140, "k": 210, "fe": 3.5, "cu": 0.35, "zn": 3.0, "mn": 0.40, "i": 15.0, "se": 8.0,
            "vit_a": 3000, "vit_d": 200, "vit_e": 3.0
        },
        "Trockenfutter Adult (Alleinfutter)": {
            "kat": "Trockenfutter", "hersteller": "Premium Standard", "typ": "Alleinfutter",
            "kcal": 365, "feuchte": 9.0, "rf": 2.5, "ra": 6.8, "protein": 24.0, "fett": 13.0,
            "ca": 1200, "p": 950, "mg": 100, "na": 350, "k": 650, "fe": 12.0, "cu": 1.20, "zn": 14.0, "mn": 1.50, "i": 45.0, "se": 25.0,
            "vit_a": 14000, "vit_d": 1200, "vit_e": 12.0
        },
        "Seealgenmehl": {
            "kat": "Supplement", "hersteller": "Lunderland", "typ": "Ergänzung",
            "kcal": 0, "feuchte": 10.0, "rf": 8.0, "ra": 22.0, "protein": 6.0, "fett": 2.0,
            "ca": 1800, "p": 150, "mg": 700, "na": 3000, "k": 2500, "fe": 40.0, "cu": 0.5, "zn": 2.0, "mn": 1.5, "i": 50000.0, "se": 10.0,
            "vit_a": 0, "vit_d": 0, "vit_e": 10.0
        },
        "Vitamin Optimix Barf": {
            "kat": "Supplement", "hersteller": "Futtermedicus", "typ": "Ergänzung",
            "kcal": 0, "feuchte": 5.0, "rf": 0.5, "ra": 70.0, "protein": 0.0, "fett": 0.0,
            "ca": 18000, "p": 0, "mg": 2000, "na": 4000, "k": 0, "fe": 150.0, "cu": 15.0, "zn": 150.0, "mn": 10.0, "i": 400.0, "se": 80.0,
            "vit_a": 100000, "vit_d": 10000, "vit_e": 100.0
        }
    }

# Sidebar: Patient
st.sidebar.header("🐾 Patientendaten")
tierart = st.sidebar.selectbox("Tierart", ["Hund", "Katze"])
tier_name = st.sidebar.text_input("Name", "Balu")
alter = st.sidebar.number_input("Alter (Jahre)", 0.5, 25.0, 5.0, 0.5)
gewicht = st.sidebar.number_input("Gewicht (kg)", 1.0, 100.0, 15.0, 0.5)
aktivitaet = st.sidebar.selectbox("Aktivität", ["Normal", "Wenig aktiv / Kastriert", "Sehr aktiv / Sport"])

# Energiebedarf
exp = 0.75 if tierart == "Hund" else 0.67
fakt = 95 if tierart == "Hund" else 75
if aktivitaet == "Wenig aktiv / Kastriert":
    fakt *= 0.85
elif aktivitaet == "Sehr aktiv / Sport":
    fakt *= 1.25

bedarf_kcal = fakt * (gewicht ** exp)
bedarf_ca = gewicht * 80 if tierart == "Hund" else gewicht * 60
bedarf_p = gewicht * 60 if tierart == "Hund" else gewicht * 50
bedarf_zn = gewicht * 1.0
bedarf_i = gewicht * 15.0
bedarf_vit_d = gewicht * 10.0

st.markdown(f"### Tagesration für **{tier_name}** ({tierart}, {gewicht} kg)")
st.caption(f"Täglicher Richtwert Energie: **{round(bedarf_kcal)} kcal** | Mindest-Calcium: **{round(bedarf_ca)} mg** | Mindest-Phosphor: **{round(bedarf_p)} mg**")

# Rations-Eingabe
st.markdown('<div class="section-title">1. Futtermittel zusammenstellen (Menge in Gramm)</div>', unsafe_allow_html=True)

ration_zutaten = {}
c1, c2, c3 = st.columns(3)
all_feeds = list(st.session_state.feed_db.keys())

for idx, feed_name in enumerate(all_feeds):
    col = c1 if idx % 3 == 0 else (c2 if idx % 3 == 1 else c3)
    with col:
        menge = st.number_input(f"{feed_name} (g)", min_value=0.0, max_value=2000.0, value=0.0, step=10.0, key=f"f_{idx}")
        if menge > 0:
            ration_zutaten[feed_name] = menge

# Summenbildung
summen = {"kcal": 0.0, "protein": 0.0, "fett": 0.0, "feuchte": 0.0, "ca": 0.0, "p": 0.0, "zn": 0.0, "i": 0.0, "vit_d": 0.0}
hat_alleinfutter = False

for name, menge in ration_zutaten.items():
    daten = st.session_state.feed_db[name]
    if daten.get("typ") == "Alleinfutter":
        hat_alleinfutter = True
    faktor = menge / 100.0
    for k in summen:
        summen[k] += daten.get(k, 0.0) * faktor

# Anzeige
st.markdown('<div class="section-title">2. Analyse & Auswertung</div>', unsafe_allow_html=True)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Energie geliefert", f"{round(summen['kcal'])} kcal", delta=f"{round(summen['kcal'] - bedarf_kcal)} kcal")
m2.metric("Rohprotein", f"{round(summen['protein'], 1)} g")
m3.metric("Rohfett", f"{round(summen['fett'], 1)} g")
m4.metric("Feuchtigkeit", f"{round(summen['feuchte'], 1)} g")

# Diagnostik
st.markdown('<div class="section-title">3. Praxis-Diagnostik: Nährstoff-Balance</div>', unsafe_allow_html=True)

if summen["kcal"] == 0:
    st.info("Tragen Sie oben bei den Futtermitteln Mengen ein, um die Bedarfsdeckung zu prüfen.")
else:
    defizite = []
    
    # Ca/P Verhältnis
    if summen["p"] > 0:
        ratio = summen["ca"] / summen["p"]
        if ratio < 1.1:
            defizite.append(f"<b>Ungünstiges Ca/P-Verhältnis ({ratio:.2f}:1):</b> Zu viel Phosphor im Verhältnis zu Calcium. Gefahr für Nebenschilddrüse und Nieren.")
        elif ratio > 1.6:
            defizite.append(f"<b>Hohes Ca/P-Verhältnis ({ratio:.2f}:1):</b> Hoher Calciumüberschuss.")
    
    # Nährstoffdeckung (bei Alleinfutter separat gewürdigt)
    if not hat_alleinfutter:
        if summen["ca"] < bedarf_ca:
            defizite.append(f"<b>Calcium-Defizit:</b> Nur {round(summen['ca'])} mg von benötigten {round(bedarf_ca)} mg erreicht. Lösung: Eierschalenpulver, Algenkalk oder Knochenmehl ergänzen.")
        if summen["i"] < bedarf_i:
            defizite.append(f"<b>Jod-Defizit:</b> Nur {round(summen['i'])} µg von benötigten {round(bedarf_i)} µg vorhanden. Lösung: Seealgenmehl (Ascophyllum nodosum) ergänzen.")
        if summen["vit_d"] < bedarf_vit_d:
            defizite.append(f"<b>Vitamin D-Defizit:</b> Nur {round(summen['vit_d'])} IE von benötigten {round(bedarf_vit_d)} IE erreicht. Lösung: Dorschlebertran oder fetten Seefisch (Lachs) einplanen.")
    else:
        st.markdown('<div class="praxis-ok-box">✅ <b>Bedarfsdeckendes Alleinfutter:</b> Das enthaltene Fertigfutter ist nach FEDIAF-Richtlinien formuliert und deckt die Grundversorgung an Vitaminen und Spurenelementen bereits ab.</div>', unsafe_allow_html=True)

    if defizite:
        for d in defizite:
            st.markdown(f'<div class="praxis-warn-box">⚠️ {d}</div>', unsafe_allow_html=True)
    elif not hat_alleinfutter and summen["ca"] >= bedarf_ca:
        st.markdown('<div class="praxis-ok-box">✅ <b>Optimal ausbalanciert:</b> Alle Kernparameter liegen im bedarfsdeckenden Bereich.</div>', unsafe_allow_html=True)

# Drucken
st.markdown("---")
components.html("""
<div style="text-align: center;">
    <button onclick="window.parent.print()" style="
        background-color: #16a085;
        color: white;
        font-size: 1.1rem;
        font-weight: bold;
        padding: 12px 28px;
        border: none;
        border-radius: 8px;
        cursor: pointer;
        box-shadow: 0 4px 6px rgba(0,0,0,0.15);
    ">
        🖨️ Diesen Plan drucken / als PDF speichern
    </button>
</div>
""", height=70)
