# French monarchies

Forty-five monarchs, from Clovis to Napoleon III, extracted from Wikipedia and explored in a D3.js dashboard. The interface is in French.

![Dashboard of the French monarchies](docs/apercu.png)

## At a glance

- **Collection**: a Python scraper reads the infobox of each page (reign, parents, spouses, children, coronation, burial)
- **Data**: 45 monarchs and 7 dynasties, from 481 to 1870, stored as JSON
- **Dashboard**: a single HTML file with the data included and no framework

## The five views

| View | Content |
|---|---|
| Overview | Length of reigns, breakdown by dynasty |
| Timeline | From 481 to 1870 |
| Dynasties | Total and average length, succession |
| Statistics | Longest and shortest reigns, children, marriages |
| Monarchs | Search, filter by dynasty, detailed profile |

## Technical choices

- Infobox labels vary from page to page, so each field accepts several wordings
- `[1]` notes and repeated spaces are cleaned during extraction
- A 0.4 s pause between requests goes easy on Wikipedia's servers

## Run it

Open `dashboard_final.html` in a browser. To collect the data again:

```bash
pip install requests beautifulsoup4 lxml
python scraper.py
```

**Stack**: Python, BeautifulSoup, D3.js, HTML/CSS
