# complexsystemsintelligence.github.io

Source of the landing page **https://complexsystemsintelligence.github.io/** – the portal of the
open textbooks, research software and data of the
[HUN-REN–PE Complex Systems Monitoring Research Group](https://www.abonyilab.com) (AbonyiLab),
University of Pannonia, Veszprém, Hungary.

- `index.html` – the page (self-contained HTML, CSS and a small canvas script)
- `assets/` – self-hosted fonts (Raleway, IBM Plex; SIL OFL 1.1), University of Pannonia logos, book covers, social image

The site is served by GitHub Pages from the `main` branch. The textbooks themselves live in their own
repositories and are published under this domain:
[adatbanyaszat](https://complexsystemsintelligence.github.io/adatbanyaszat/),
[biztonsagkritikus-rendszerek](https://complexsystemsintelligence.github.io/biztonsagkritikus-rendszerek/),
[modellalapu-donteshozas](https://complexsystemsintelligence.github.io/modellalapu-donteshozas/),
[rendszermernokseg](https://complexsystemsintelligence.github.io/rendszermernokseg/).

The name, crest and logo of the University of Pannonia are elements of the university's visual
identity and are not covered by any open licence.

## Search engines and AI assistants

`python tools/build_seo.py` regenerates, from the cards of `index.html`, the sitemap index
(`sitemap.xml`, which points to the sitemaps of every toolbox documentation, book and textbook),
`robots.txt`, `llms.txt` and the schema.org JSON-LD block of the page. Run it after adding a
toolbox or a textbook. Each toolbox repository adds its own page metadata, Markdown twins,
`sitemap.xml` and `llms.txt` with `docs/_ext/csi_seo.py`.
