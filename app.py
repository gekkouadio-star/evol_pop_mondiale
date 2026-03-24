import requests
from bs4 import BeautifulSoup
from matplotlib import pyplot as plt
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
    année = int(cellules[0].text)
    population = int(cellules[1].text.replace("\xa0", ""))
    années.append(année)
    populations.append(population)
plt.plot(années, populations)
plt.show()