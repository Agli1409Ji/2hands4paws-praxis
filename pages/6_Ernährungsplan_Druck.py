import streamlit as st

st.title("📄 Analyse & Ernährungsplan")

if 'aktuelle_ration' not in st.session_state:
    st.warning("Bitte stellen Sie zuerst eine Ration im Modul 'Rations-Rechner' zusammen.")
else:
    p = st.session_state.patient
    st.write(f"### Auswertung für {p['name']} (Halter: {p.get('halter', 'k.A.')})")
    
    # Hier kommt die Ampel-Logik für alle 40+ Nährstoffe
    st.info("📊 Alle Nährstoffe im Vergleich zum Bedarf (NRC/FEDIAF)...")
    
    # Druck-Button
    st.markdown("""
    <style>
    @media print { .no-print { display: none !important; } }
    </style>
    """, unsafe_allow_html=True)
    
    if st.button("🖨️ Ernährungsplan drucken", key="print_btn"):
        st.write("Druck wird vorbereitet...")
        # Hier JS-Befehl für window.print()
