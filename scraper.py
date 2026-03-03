"""
scraper.py — Extraction des données sur les rois de France depuis Wikipedia
Projet : Tableau de bord des monarchies françaises
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import time

BASE_URL = "https://fr.wikipedia.org"
HEADERS = {"User-Agent": "Mozilla/5.0 (educational project, webscraping course)"}

# ─── Utilitaires ────────────────────────────────────────────────────────────

def get_soup(url):
    """Récupère et parse une page Wikipedia."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        time.sleep(0.4)  # politesse
        return BeautifulSoup(resp.text, "lxml")
    except Exception as e:
        print(f"  ⚠ Erreur {url}: {e}")
        return None

def clean_text(text):
    """Nettoie le texte : supprime notes, espaces multiples, etc."""
    if not text:
        return None
    text = re.sub(r'\[\w+\]', '', text)       # [1], [note 2], etc.
    text = re.sub(r'\s+', ' ', text).strip()
    return text or None

def parse_date(text):
    """Extrait une année depuis un texte de date."""
    if not text:
        return None
    m = re.search(r'(\d{3,4})', text)
    return int(m.group(1)) if m else None

def extract_infobox_value(infobox, labels):
    """Cherche une valeur dans l'infobox selon plusieurs labels possibles."""
    for row in infobox.find_all("tr"):
        th = row.find("th")
        td = row.find("td")
        if th and td:
            label = clean_text(th.get_text())
            if label and any(l.lower() in label.lower() for l in labels):
                return td
    return None

def extract_person_links(td):
    """Extrait les noms et liens de personnes depuis une cellule."""
    persons = []
    if not td:
        return persons
    for a in td.find_all("a", href=True):
        name = clean_text(a.get_text())
        href = a["href"]
        if name and href.startswith("/wiki/") and ":" not in href:
            persons.append({"name": name, "url": BASE_URL + href})
    # Si aucun lien, prendre le texte brut
    if not persons:
        text = clean_text(td.get_text())
        if text:
            persons.append({"name": text, "url": None})
    return persons

# ─── Extraction d'une page roi ────────────────────────────────────────────

def scrape_king(url, dynasty_override=None):
    """Extrait toutes les infos pertinentes d'une page Wikipedia d'un roi."""
    soup = get_soup(url)
    if not soup:
        return None

    data = {"url": url}

    # Titre / Nom
    title = soup.find("h1", id="firstHeading")
    data["name"] = clean_text(title.get_text()) if title else None

    # Infobox
    infobox = soup.find("table", class_=re.compile(r"infobox"))
    if not infobox:
        # Certaines pages utilisent une autre classe
        infobox = soup.find("table", class_=re.compile(r"wikitable"))

    if infobox:
        # Naissance
        td_birth = extract_infobox_value(infobox, ["Naissance", "né le", "né en"])
        if td_birth:
            birth_text = clean_text(td_birth.get_text())
            data["birth_year"] = parse_date(birth_text)
            data["birth_text"] = birth_text
        else:
            data["birth_year"] = None
            data["birth_text"] = None

        # Mort
        td_death = extract_infobox_value(infobox, ["Décès", "mort le", "mort en"])
        if td_death:
            death_text = clean_text(td_death.get_text())
            data["death_year"] = parse_date(death_text)
            data["death_text"] = death_text
        else:
            data["death_year"] = None
            data["death_text"] = None

        # Règne - dates
        td_reign = extract_infobox_value(infobox, ["Règne", "Roi de France", "Roi des Francs", "Couronnement"])
        if td_reign:
            reign_text = clean_text(td_reign.get_text())
            data["reign_text"] = reign_text
            years = re.findall(r'\d{3,4}', reign_text)
            data["reign_start"] = int(years[0]) if len(years) > 0 else None
            data["reign_end"] = int(years[1]) if len(years) > 1 else None
        else:
            data["reign_text"] = None
            data["reign_start"] = None
            data["reign_end"] = None

        # Durée de règne calculée
        if data["reign_start"] and data["reign_end"]:
            data["reign_duration"] = data["reign_end"] - data["reign_start"]
        elif data["reign_start"]:
            data["reign_duration"] = 2024 - data["reign_start"]  # encore en vie (impossible)
        else:
            data["reign_duration"] = None

        # Dynastie
        td_dynasty = extract_infobox_value(infobox, ["Dynastie", "Maison"])
        if td_dynasty:
            data["dynasty"] = clean_text(td_dynasty.get_text())
        else:
            data["dynasty"] = dynasty_override

        # Père
        td_father = extract_infobox_value(infobox, ["Père", "Father", "Pere"])
        data["father"] = extract_person_links(td_father)

        # Mère
        td_mother = extract_infobox_value(infobox, ["Mère", "Mother", "Mere"])
        data["mother"] = extract_person_links(td_mother)

        # Époux/Épouse
        td_spouse = extract_infobox_value(infobox, ["Conjoint", "Épouse", "Époux", "Mariée", "Marié"])
        data["spouses"] = extract_person_links(td_spouse)

        # Enfants
        td_children = extract_infobox_value(infobox, ["Descendance", "Enfants", "Enfant", "Descendance"])
        data["children"] = extract_person_links(td_children)

        # Prédécesseur
        td_pred = extract_infobox_value(infobox, ["Prédécesseur", "Précédé par"])
        data["predecessor"] = extract_person_links(td_pred)

        # Successeur
        td_succ = extract_infobox_value(infobox, ["Successeur", "Suivi par"])
        data["successor"] = extract_person_links(td_succ)

        # Couronnement lieu
        td_cour = extract_infobox_value(infobox, ["Couronnement"])
        data["coronation"] = clean_text(td_cour.get_text()) if td_cour else None

        # Sépulture
        td_sep = extract_infobox_value(infobox, ["Sépulture", "Enterré"])
        data["burial"] = clean_text(td_sep.get_text()) if td_sep else None

    # Introduction (résumé)
    intro_paras = []
    content = soup.find("div", class_="mw-parser-output")
    if content:
        for p in content.find_all("p", recursive=False):
            text = clean_text(p.get_text())
            if text and len(text) > 60:
                intro_paras.append(text)
            if len(intro_paras) >= 2:
                break
    data["summary"] = " ".join(intro_paras) if intro_paras else None

    return data

# ─── Liste des rois depuis Wikipedia ─────────────────────────────────────

def scrape_kings_list():
    """Extrait la liste des rois depuis la page Wikipedia dédiée."""
    url = BASE_URL + "/wiki/Liste_des_rois_de_France"
    soup = get_soup(url)
    if not soup:
        return []

    kings = []
    seen_urls = set()
    current_dynasty = None

    content = soup.find("div", class_="mw-parser-output")
    if not content:
        return []

    for elem in content.find_all(["h2", "h3", "li", "tr"]):
        # Détecter les dynasties dans les titres
        if elem.name in ["h2", "h3"]:
            span = elem.find("span", class_="mw-headline")
            if span:
                txt = clean_text(span.get_text())
                # Filtrer les sections non-dynastiques
                if txt and not any(x in txt.lower() for x in ["voir aussi", "notes", "référence", "bibliographie", "lien", "sommaire"]):
                    current_dynasty = txt

        # Extraire les liens vers des rois
        if elem.name in ["li", "tr"]:
            for a in elem.find_all("a", href=True):
                href = a["href"]
                if (href.startswith("/wiki/") and
                        ":" not in href and
                        "#" not in href and
                        href not in seen_urls):
                    name = clean_text(a.get_text())
                    if name and len(name) > 2:
                        # Filtrer les liens non pertinents
                        exclude = ["liste", "monarchie", "france", "histoire", "chronologie",
                                   "fichier", "image", "portail", "catégorie", "aide"]
                        if not any(x in href.lower() for x in exclude):
                            seen_urls.add(href)
                            kings.append({
                                "name": name,
                                "url": BASE_URL + href,
                                "dynasty_hint": current_dynasty
                            })

    return kings

# ─── Programme principal ──────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  WEBSCRAPER — Rois de France")
    print("=" * 60)

    # Liste manuelle des rois majeurs avec leur dynastie (pour garantir la complétude)
    # Source : https://fr.wikipedia.org/wiki/Liste_des_rois_de_France
    kings_manifest = [
        # Mérovingiens
        ("Clovis Ier", "/wiki/Clovis_Ier", "Mérovingiens"),
        ("Clotaire Ier", "/wiki/Clotaire_Ier", "Mérovingiens"),
        ("Chilpéric Ier", "/wiki/Chilp%C3%A9ric_Ier", "Mérovingiens"),
        ("Dagobert Ier", "/wiki/Dagobert_Ier", "Mérovingiens"),
        ("Clovis II", "/wiki/Clovis_II", "Mérovingiens"),
        ("Clotaire III", "/wiki/Clotaire_III", "Mérovingiens"),
        ("Childéric II", "/wiki/Child%C3%A9ric_II", "Mérovingiens"),
        ("Thierry III", "/wiki/Thierry_III", "Mérovingiens"),
        ("Clovis III", "/wiki/Clovis_III", "Mérovingiens"),
        ("Childéric III", "/wiki/Child%C3%A9ric_III", "Mérovingiens"),
        # Carolingiens
        ("Pépin le Bref", "/wiki/P%C3%A9pin_le_Bref", "Carolingiens"),
        ("Charlemagne", "/wiki/Charlemagne", "Carolingiens"),
        ("Louis le Pieux", "/wiki/Louis_le_Pieux", "Carolingiens"),
        ("Charles le Chauve", "/wiki/Charles_le_Chauve", "Carolingiens"),
        ("Louis II le Bègue", "/wiki/Louis_II_le_B%C3%A8gue", "Carolingiens"),
        ("Louis III", "/wiki/Louis_III_(roi_des_Francs)", "Carolingiens"),
        ("Carloman II", "/wiki/Carloman_II", "Carolingiens"),
        ("Charles le Gros", "/wiki/Charles_le_Gros", "Carolingiens"),
        ("Eudes Ier", "/wiki/Eudes_(roi_des_Francs)", "Robertiens"),
        ("Charles III le Simple", "/wiki/Charles_III_le_Simple", "Carolingiens"),
        ("Robert Ier", "/wiki/Robert_Ier_(roi_des_Francs)", "Robertiens"),
        ("Raoul de Bourgogne", "/wiki/Raoul_de_Bourgogne", "Robertiens"),
        ("Louis IV d'Outremer", "/wiki/Louis_IV_d%27Outremer", "Carolingiens"),
        ("Lothaire", "/wiki/Lothaire_(roi_des_Francs)", "Carolingiens"),
        ("Louis V", "/wiki/Louis_V_(roi_des_Francs)", "Carolingiens"),
        # Capétiens directs
        ("Hugues Capet", "/wiki/Hugues_Capet", "Capétiens"),
        ("Robert II le Pieux", "/wiki/Robert_II_le_Pieux", "Capétiens"),
        ("Henri Ier", "/wiki/Henri_Ier_(roi_de_France)", "Capétiens"),
        ("Philippe Ier", "/wiki/Philippe_Ier_(roi_de_France)", "Capétiens"),
        ("Louis VI le Gros", "/wiki/Louis_VI_le_Gros", "Capétiens"),
        ("Louis VII le Jeune", "/wiki/Louis_VII_le_Jeune", "Capétiens"),
        ("Philippe II Auguste", "/wiki/Philippe_II_Auguste", "Capétiens"),
        ("Louis VIII le Lion", "/wiki/Louis_VIII_le_Lion", "Capétiens"),
        ("Louis IX Saint Louis", "/wiki/Louis_IX", "Capétiens"),
        ("Philippe III le Hardi", "/wiki/Philippe_III_le_Hardi", "Capétiens"),
        ("Philippe IV le Bel", "/wiki/Philippe_IV_le_Bel", "Capétiens"),
        ("Louis X le Hutin", "/wiki/Louis_X_le_Hutin", "Capétiens"),
        ("Jean Ier le Posthume", "/wiki/Jean_Ier_le_Posthume", "Capétiens"),
        ("Philippe V le Long", "/wiki/Philippe_V_le_Long", "Capétiens"),
        ("Charles IV le Bel", "/wiki/Charles_IV_le_Bel", "Capétiens"),
        # Valois
        ("Philippe VI", "/wiki/Philippe_VI_de_Valois", "Valois"),
        ("Jean II le Bon", "/wiki/Jean_II_le_Bon", "Valois"),
        ("Charles V le Sage", "/wiki/Charles_V_le_Sage", "Valois"),
        ("Charles VI le Fou", "/wiki/Charles_VI_de_France", "Valois"),
        ("Charles VII le Victorieux", "/wiki/Charles_VII_(roi_de_France)", "Valois"),
        ("Louis XI", "/wiki/Louis_XI", "Valois"),
        ("Charles VIII", "/wiki/Charles_VIII_(roi_de_France)", "Valois"),
        ("Louis XII", "/wiki/Louis_XII", "Valois"),
        ("François Ier", "/wiki/Fran%C3%A7ois_Ier_(roi_de_France)", "Valois"),
        ("Henri II", "/wiki/Henri_II_(roi_de_France)", "Valois"),
        ("François II", "/wiki/Fran%C3%A7ois_II_(roi_de_France)", "Valois"),
        ("Charles IX", "/wiki/Charles_IX_(roi_de_France)", "Valois"),
        ("Henri III", "/wiki/Henri_III_(roi_de_France)", "Valois"),
        # Bourbons
        ("Henri IV", "/wiki/Henri_IV_(roi_de_France)", "Bourbons"),
        ("Louis XIII", "/wiki/Louis_XIII", "Bourbons"),
        ("Louis XIV", "/wiki/Louis_XIV", "Bourbons"),
        ("Louis XV", "/wiki/Louis_XV", "Bourbons"),
        ("Louis XVI", "/wiki/Louis_XVI", "Bourbons"),
        ("Louis XVII", "/wiki/Louis_XVII", "Bourbons"),
        ("Louis XVIII", "/wiki/Louis_XVIII", "Bourbons"),
        ("Charles X", "/wiki/Charles_X_(roi_de_France)", "Bourbons"),
        # Orléans
        ("Louis-Philippe Ier", "/wiki/Louis-Philippe_Ier", "Orléans"),
        # Napoléons
        ("Napoléon Ier", "/wiki/Napol%C3%A9on_Ier", "Bonaparte"),
        ("Napoléon II", "/wiki/Napol%C3%A9on_II", "Bonaparte"),
        ("Napoléon III", "/wiki/Napol%C3%A9on_III", "Bonaparte"),
    ]

    all_kings = []
    total = len(kings_manifest)

    for i, (name, path, dynasty) in enumerate(kings_manifest, 1):
        url = BASE_URL + path
        print(f"[{i:02d}/{total}] Scraping : {name} ...", end=" ")
        king_data = scrape_king(url, dynasty_override=dynasty)
        if king_data:
            # S'assurer que le nom est correct même si la page le présente différemment
            if not king_data.get("name"):
                king_data["name"] = name
            if not king_data.get("dynasty"):
                king_data["dynasty"] = dynasty
            all_kings.append(king_data)
            print(f"✓ ({king_data.get('reign_start', '?')}–{king_data.get('reign_end', '?')})")
        else:
            print("✗ Échec")

    # Sauvegarde
    output_path = "/home/claude/data_kings.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_kings, f, ensure_ascii=False, indent=2)

    print(f"\n✅ {len(all_kings)} rois extraits → {output_path}")

    # Résumé statistique
    dynasties = {}
    for k in all_kings:
        d = k.get("dynasty", "Inconnue") or "Inconnue"
        dynasties[d] = dynasties.get(d, 0) + 1
    print("\nRépartition par dynastie :")
    for d, n in sorted(dynasties.items(), key=lambda x: -x[1]):
        print(f"  {d:30s} : {n} rois")

    return all_kings

if __name__ == "__main__":
    main()
