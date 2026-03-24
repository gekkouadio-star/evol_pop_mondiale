import streamlit as st
import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
import pandas as pd
import time
from datetime import datetime
import pytz  # <--- AJOUT pour le fuseau horaire

# --- CONFIGURATION ---
st.set_page_config(page_title="Live World Pop 2026", layout="wide")

# Style pour les compteurs
st.markdown("""
    <style>
    .stMetric { background-color: #f8f9fa; padding: 15px; border-radius: 10px; border-left: 5px solid #007BFF; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌍 Observatoire de la Population Mondiale en Temps Réel")

# Espace réservé pour la date dynamique
date_place = st.empty()
st.write("---")

# --- SCRAPING DE L'HISTORIQUE ---
@st.cache_data
def obtenir_historique():
    url = "https://fr.wikipedia.org/wiki/Population_mondiale"
    header = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=header)
    soup = BeautifulSoup(res.content, "html.parser")
    
    tab = soup.find_all("table")[2]
    lignes = tab.find_all("tr")
    ans, pops = [], []
    
    for l in lignes[1:-1]:
        c = l.find_all("td")
        if len(c) >= 2:
            try:
                annee = int(c[0].text.strip())
                if annee >= 1955:
                    ans.append(annee)
                    pops.append(int(c[1].text.replace("\xa0", "")))
            except: continue
    
    df_c = pd.DataFrame({
        'Continent': ['Asie', 'Afrique', 'Europe', 'Am. Nord', 'Am. Sud', 'Océanie'],
        'Population': [4776000000, 1493000000, 742000000, 610000000, 439000000, 46000000]
    }).sort_values(by='Population', ascending=False)
    
    return ans, pops, df_c

ans, pops, df_c = obtenir_historique()

# --- LOGIQUE ÉVOLUTIVE (2026) ---
v_pop = 8260540000
v_naiss = 32150400
v_deces = 14580200
step_n, step_d, step_p = 4.3, 1.9, 2.4

ans_complet = ans + [2026]
pops_complet = pops + [v_pop]

# --- AFFICHAGE DES COMPTEURS ---
st.subheader("Statistiques en direct")
nj_place = st.empty() 

col1, col2, col3 = st.columns(3)
p_place = col1.empty()
n_place = col2.empty()
d_place = col3.empty()

st.write("### Objectif : 9 Milliards d'humains")
prog_bar = st.empty()
prog_text = st.empty()
st.write("---")

# --- AFFICHAGE DES GRAPHIQUES ---
c_left, c_right = st.columns(2)

with c_left:
    st.subheader("Évolution de 1955 à 2026")
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    ax1.plot(ans_complet, pops_complet, color='#1E88E5', marker='o', markersize=4)
    ax1.fill_between(ans_complet, pops_complet, color='#1E88E5', alpha=0.1)
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax1.set_xlim(1955, 2026)
    st.pyplot(fig1)

with c_right:
    st.subheader("Répartition par Continent")
    couleurs_custom = ['#2ca02c', '#92d050', '#ffff00', '#ffc000', '#ff8000', '#d62728']
    fig2, ax2 = plt.subplots(figsize=(7, 7))
    ax2.pie(df_c['Population'], labels=df_c['Continent'], autopct='%1.1f%%', startangle=140, colors=couleurs_custom, wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    st.pyplot(fig2)

# --- BOUCLE LIVE ---
# On définit le fuseau horaire une fois
tz_paris = pytz.timezone('Europe/Paris')

while True:
    # 1. Mise à jour de l'heure précise (France)
    maintenant = datetime.now(tz_paris)
    
    # 2. Mise à jour des valeurs numériques
    v_pop += step_p
    v_naiss += step_n
    v_deces += step_d
    
    # 3. Calcul journalier précis
    sec_depuis_minuit = (maintenant.hour * 3600) + (maintenant.minute * 60) + maintenant.second
    naiss_aujourdhui = sec_depuis_minuit * step_n
    
    # --- MISE À JOUR VISUELLE ---
    date_place.write(f"Mise à jour en continu • **{maintenant.strftime('%d %B %Y - %H:%M:%S')}**")
    
    nj_place.metric(f"Naissances aujourd'hui ({maintenant.strftime('%d %b')})", f"{int(naiss_aujourdhui):,}".replace(",", " "))
    
    p_place.metric("Population Totale", f"{int(v_pop):,}".replace(",", " "))
    n_place.metric("Naissances (2026)", f"{int(v_naiss):,}".replace(",", " "), delta="+ Live")
    d_place.metric("Décès (2026)", f"{int(v_deces):,}".replace(",", " "), delta="- Live", delta_color="inverse")
    
    pourcentage = min(v_pop / 9000000000, 1.0)
    prog_bar.progress(pourcentage)
    prog_text.write(f"Nous sommes à **{pourcentage*100:.6f}%** du chemin vers les 9 milliards.")
    
    time.sleep(1)