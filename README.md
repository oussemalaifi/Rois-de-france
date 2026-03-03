# Monarchies Françaises — Tableau de bord Webscraping

## Structure du projet
- `scraper.py` : Code d'extraction Wikipedia  
- `data_kings.json` : Données extraites (45 monarques)  
- `dashboard_final.html` : Tableau de bord interactif (fichier unique)  
- `README.md` : Ce fichier  

---

## Scraper (`scraper.py`)

### Approche technique
- Bibliothèques : `requests`, `BeautifulSoup4`, `lxml`
- Source : Wikipedia FR (`fr.wikipedia.org`)
- Politesse : délai de 0.4s entre chaque requête

### Données collectées par monarque
- `name` / `dynasty` : Identité et maison royale
- `birth_year` / `death_year` : Années de vie
- `reign_start` / `reign_end` / `reign_duration` : Règne en années
- `father` / `mother` : Parents avec lien Wikipedia
- `spouses` : Liste des époux et épouses
- `children` : Liste des enfants
- `predecessor` / `successor` : Liens dynastiques
- `coronation` : Date et lieu du sacre
- `burial` : Lieu de sépulture
- `summary` : Introduction biographique (extrait Wikipedia)

### Extraction
Le scraper parse la table `infobox` de chaque page Wikipedia. Il utilise des labels multiples pour chaque champ (ex: "Père", "Father", "Pere") afin d'assurer la robustesse. Les relations familiales sont extraites comme des liens internes Wikipedia avec leur texte. Un nettoyage des annotations `[1]` et des espaces multiples est appliqué systématiquement.

### Couverture
7 dynasties, 45 monarques, de Clovis (481) à Napoléon III (1870).

---

## Tableau de bord (`dashboard_final.html`)

### Onglets
1. **Vue d'ensemble** : durée de règne, répartition par dynastie, âge au règne, familles
2. **Chronologie** : timeline horizontale 481-1870, bandes colorées par dynastie
3. **Dynasties** : durée totale et moyenne, succession chronologique
4. **Statistiques** : palmarès longs/courts règnes, enfants, mariages
5. **Fiches Rois** : grille filtrable par dynastie et recherche, fiches détaillées en modal

### Technologies
- D3.js v7 pour toutes les visualisations SVG interactives
- HTML5 / CSS3 / JavaScript vanilla, aucun framework
- Fichier unique autonome (données JSON embarquées)
- Typographies : Cinzel + Crimson Pro (Google Fonts)

---

## Exécution

```bash
pip install requests beautifulsoup4 lxml
python scraper.py          # genère data_kings.json
# Ouvrir dashboard_final.html dans un navigateur
```
# Rois-de-france
