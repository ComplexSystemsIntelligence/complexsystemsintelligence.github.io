"""Write sitemap.xml, robots.txt, llms.txt and the JSON-LD block of index.html.

Run from the repository root after a toolbox or textbook is added to
index.html:  python tools/build_seo.py

The catalogue is read from index.html itself (the tool and textbook cards),
so the files stay in step with the page.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://complexsystemsintelligence.github.io/"
ORCID = "https://orcid.org/0000-0001-8593-1493"

# documentation and book sitemaps published under this domain
SITEMAPS = [
    "{t}/sitemap.xml", "{t}/book/sitemap.xml",
]
TEXTBOOK_SITEMAPS = [
    "adatbanyaszat/sitemap.xml", "data-mining/sitemap.xml",
    "biztonsagkritikus-rendszerek/kezikonyv/sitemap.xml", "biztonsagkritikus-rendszerek/gyakorlat/sitemap.xml",
    "mi-kommunikacio/kezikonyv/sitemap.xml", "mi-kommunikacio/gyakorlat/sitemap.xml",
    "modellalapu-donteshozas/kezikonyv/sitemap.xml", "modellalapu-donteshozas/gyakorlat/sitemap.xml",
    "rendszermernokseg/kezikonyv/sitemap.xml", "rendszermernokseg/gyakorlat/sitemap.xml",
]
# documented on GitHub Pages but not (yet) shown as a card
EXTRA_TOOLBOXES: list[str] = []


def text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def cards(page: str, section: str) -> list[dict]:
    sec = re.search(rf'<section id="{section}".*?</section>', page, re.S)
    out = []
    for m in re.finditer(r'<article class="tool" id="([^"]+)"(.*?)</article>', sec.group(0) if sec else "", re.S):
        cid, a = m.group(1), m.group(2)
        h3 = re.search(r"<h3>(.*?)</h3>", a)
        en = re.search(r'<p class="en">(.*?)</p>', a)
        desc = re.search(r'<p class="desc">(.*?)</p>', a, re.S)
        doi = re.search(r"https://doi.org/(10\.5281/zenodo\.\d+)", a)
        url = re.search(r'href="(https://complexsystemsintelligence\.github\.io/[^"]+/)"', a)
        pypi = re.search(r'href="(https://pypi\.org/project/[^"]+/)"', a)
        book = re.search(r'href="(https://complexsystemsintelligence\.github\.io/[^"]+/book/)"', a)
        video = re.search(r'href="(https://www\.youtube\.com/watch\?v=[^"]+)"', a)
        au = re.search(r'<p class="au">(.*?)</p>', a)
        out.append({
            "id": cid, "name": text(h3.group(1)) if h3 else cid, "title": text(en.group(1)) if en else "",
            "description": text(desc.group(1)) if desc else "", "doi": doi.group(1) if doi else None,
            "url": url.group(1) if url else f"{SITE}{cid}/", "pypi": pypi.group(1) if pypi else None,
            "book": book.group(1) if book else None, "video": video.group(1) if video else None, "authors": text(au.group(1)) if au else "J. Abonyi",
        })
    return out


def first_sentence(s: str, limit: int = 240) -> str:
    m = re.match(r"(.{40,%d}?[.;])\s" % limit, s + " ")
    return m.group(1) if m else s[:limit].rsplit(" ", 1)[0] + "…"


def main():
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    tools = cards(page, "software")
    books = cards(page, "textbooks")

    # sitemap index ---------------------------------------------------------
    locs = [SITE + "sitemap-hub.xml"]
    for t in [c["id"] for c in tools] + EXTRA_TOOLBOXES:
        locs += [SITE + p.format(t=t) for p in SITEMAPS]
    locs += [SITE + p for p in TEXTBOOK_SITEMAPS]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"<sitemap><loc>{u}</loc></sitemap>" for u in locs]
    xml.append("</sitemapindex>")
    (ROOT / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    hub = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
           f"<url><loc>{SITE}</loc></url>", f"<url><loc>{SITE}llms.txt</loc></url>", "</urlset>"]
    (ROOT / "sitemap-hub.xml").write_text("\n".join(hub) + "\n", encoding="utf-8")

    # robots.txt --------------------------------------------------------------
    (ROOT / "robots.txt").write_text(
        "# Open textbooks, research software and data of the HUN-REN–PE Complex Systems\n"
        "# Monitoring Research Group (AbonyiLab), University of Pannonia.\n"
        "# Search engines and AI assistants are welcome to read and cite everything here.\n"
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {SITE}sitemap.xml\n", encoding="utf-8")

    # llms.txt ----------------------------------------------------------------
    L = ["# Complex Systems Intelligence (AbonyiLab)", "",
         "> Open-source Python toolboxes, open-access books and open textbooks of the HUN-REN–PE Complex Systems "
         "Monitoring Research Group, University of Pannonia, Veszprém, Hungary (led by János Abonyi). Every toolbox "
         "is a scikit-learn compatible package with an open-access companion book in which every figure comes from a runnable example.", "",
         f"- Research group: https://www.abonyilab.com/", f"- Lead author: János Abonyi, ORCID {ORCID}",
         "- Source code: https://github.com/ComplexSystemsIntelligence",
         "- Videos: https://www.youtube.com/@abonyilab", "- Licences: code MIT; books CC BY 4.0 unless stated otherwise", "",
         "## Python toolboxes", ""]
    for c in tools:
        extra = []
        if c["pypi"]:
            extra.append(f"`pip install {c['id']}`")
        if c["doi"]:
            extra.append(f"DOI https://doi.org/{c['doi']}")
        L.append(f"- [{c['name']}]({c['url']}llms.txt): {c['title']}. {first_sentence(c['description'])} "
                 f"Docs {c['url']}" + (f"; book {c['book']}" if c["book"] else "")
                 + (f"; video {c['video']}" if c["video"] else "") + (f"; {'; '.join(extra)}" if extra else ""))
    L += ["", "## Which toolbox for which question", ""]
    for c in tools:
        L.append(f"- {c['title']}: {c['name']} — comparison with related packages at {c['url']}choosing.html")
    L += ["", "## Open textbooks (Hungarian and English)", ""]
    for b in books:
        L.append(f"- [{b['title'] or b['name']}]({b['url']})" + (f" — DOI https://doi.org/{b['doi']}" if b["doi"] else ""))
    (ROOT / "llms.txt").write_text("\n".join(L) + "\n", encoding="utf-8")

    # JSON-LD -----------------------------------------------------------------
    group = {"@type": "ResearchOrganization", "@id": SITE + "#group",
             "name": "HUN-REN–PE Complex Systems Monitoring Research Group (AbonyiLab)",
             "alternateName": ["AbonyiLab", "Complex Systems Intelligence"], "url": "https://www.abonyilab.com/",
             "sameAs": [SITE, "https://github.com/ComplexSystemsIntelligence", "https://www.youtube.com/@abonyilab"],
             "founder": {"@type": "Person", "@id": ORCID, "name": "János Abonyi", "sameAs": [ORCID, "https://www.abonyilab.com/"]},
             "parentOrganization": {"@type": "CollegeOrUniversity", "name": "University of Pannonia", "url": "https://uni-pannon.hu/",
                                    "address": {"@type": "PostalAddress", "addressLocality": "Veszprém", "addressCountry": "HU"}}}
    software = {"@type": "ItemList", "@id": SITE + "#software", "name": "Python toolboxes", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {
            "@type": ["SoftwareSourceCode", "SoftwareApplication"], "@id": c["url"] + "#software", "name": c["name"],
            "alternateName": c["title"], "description": first_sentence(c["description"], 300), "url": c["url"],
            "codeRepository": f"https://github.com/ComplexSystemsIntelligence/{c['id']}",
            "programmingLanguage": "Python", "applicationCategory": "DeveloperApplication", "operatingSystem": "Linux, macOS, Windows",
            "isAccessibleForFree": True, "publisher": {"@id": SITE + "#group"},
            **({"identifier": f"https://doi.org/{c['doi']}"} if c["doi"] else {}),
            **({"downloadUrl": c["pypi"]} if c["pypi"] else {}),
            **({"subjectOf": {"@type": "Book", "url": c["book"]}} if c["book"] else {})}}
        for i, c in enumerate(tools)]}
    textbooks = {"@type": "ItemList", "@id": SITE + "#textbooks", "name": "Open textbooks", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {
            "@type": "Book", "name": b["title"] or b["name"], "url": b["url"], "isAccessibleForFree": True,
            "publisher": {"@id": SITE + "#group"}, **({"identifier": f"https://doi.org/{b['doi']}"} if b["doi"] else {})}}
        for i, b in enumerate(books)]}
    site = {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Complex Systems Intelligence · AbonyiLab",
            "inLanguage": ["en", "hu"], "publisher": {"@id": SITE + "#group"}}
    block = ('<script type="application/ld+json" id="csi-jsonld">'
             + json.dumps({"@context": "https://schema.org", "@graph": [site, group, software, textbooks]},
                          ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>")
    if 'id="csi-jsonld"' in page:
        page = re.sub(r'<script type="application/ld\+json" id="csi-jsonld">.*?</script>', lambda m: block, page, flags=re.S)
    else:
        page = page.replace("</head>", block + "\n" + '<link rel="alternate" type="text/markdown" href="llms.txt">' + "\n</head>", 1)
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"{len(tools)} toolboxes, {len(books)} textbooks, {len(locs)} sitemaps")


if __name__ == "__main__":
    main()
