import streamlit as st
import requests
from bs4 import BeautifulSoup
from matplotlib import pyplot as plt

# --- CONFIGURATION STREAMLIT ---
st.set_page_config(page_title="Data Population Mondiale")
st.title("📊 Évolution de la Population Mondiale")
st.write("Données extraites en temps réel depuis Wikipédia.")

# --- TON CODE (Inchangé dans sa logique) ---
url = "https://fr.wikipedia.org/wiki/Population_mondiale"
mon_entete = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"}

response = requests.get(url, headers=mon_entete)
structure = BeautifulSoup(response.content, "html.parser")
tableau = structure.find_all("table")
tableau = tableau[2]
lignes = tableau.find_all("tr")

années, populations = [], []

for ligne in lignes[1:-1]:
    cellules = ligne.find_all("td")
    # On vérifie juste qu'il y a des cellules pour éviter les erreurs
    if len(cellules) >= 2:
        année = int(cellules[0].text)
        population = int(cellules[1].text.replace("\xa0", ""))
        années.append(année)
        populations.append(population)

# --- AFFICHAGE DANS STREAMLIT ---
fig, ax = plt.subplots() # On crée une figure proprement pour Streamlit
ax.plot(années, populations, marker='o', linestyle='-', color='b')
ax.set_xlabel("Années")
ax.set_ylabel("Population")

st.pyplot(fig) # C'est ici que la magie opère !

# Optionnel : Afficher le tableau de données sous le graphique
if st.checkbox("Afficher les données brutes"):
    st.write(dict(zip(années, populations)))