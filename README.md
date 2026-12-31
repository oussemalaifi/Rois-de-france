# Monarchies françaises

Quarante-cinq monarques, de Clovis à Napoléon III, extraits de Wikipédia et explorés dans un tableau de bord D3.js.

![Tableau de bord des monarchies françaises](docs/apercu.png)

## En bref

- **Collecte** : un scraper Python lit l'infobox de chaque page (règne, parents, conjoints, enfants, sacre, sépulture)
- **Données** : 45 monarques, 7 dynasties, de 481 à 1870, au format JSON
- **Restitution** : un seul fichier HTML, données incluses, sans framework

## Les cinq vues

| Vue | Contenu |
|---|---|
| Vue d'ensemble | Durée des règnes, répartition par dynastie |
| Chronologie | Frise de 481 à 1870 |
| Dynasties | Durée totale et moyenne, succession |
| Statistiques | Règnes les plus longs et les plus courts, enfants, mariages |
| Fiches rois | Recherche, filtre par dynastie, fiche détaillée |

## Choix techniques

- Les libellés des infobox varient d'une page à l'autre : chaque champ accepte plusieurs intitulés
- Les notes `[1]` et les espaces multiples sont nettoyés à l'extraction
- Une pause de 0,4 s sépare les requêtes pour ménager les serveurs de Wikipédia

## Lancer le projet

Ouvrir `dashboard_final.html` dans un navigateur. Pour refaire la collecte :

```bash
pip install requests beautifulsoup4 lxml
python scraper.py
```

**Stack** : Python, BeautifulSoup, D3.js, HTML/CSS
