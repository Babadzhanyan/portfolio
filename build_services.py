"""Render bilingual service pages and their links on the two portfolio homepages."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

from nbsp import typeset
from build_cases import CARDS, SPECIAL, full_case_page, case_page, case_path, link_catalogue, sitemap_with_cases, telegram_link

ROOT = Path(__file__).resolve().parent
PUBLIC = "https://babadzhanyan.github.io/portfolio/"
FACTS = json.loads((ROOT / "services/content.json").read_text())
VERSION = json.loads((ROOT / "version.json").read_text())["assets"]
LABELS = {
    "ru": dict(name="Константин Бабаджанян", home="Главная", short="К. Бабаджанян", practice="Консалтинговое бюро Константина Бабаджаняна",
               services="Консалтинговые услуги", skip="К содержанию", resume="Резюме", lang="Язык страницы",
               outputs="Что получит ваша команда", proof="Опыт по этой задаче", more="Все проекты по направлению",
               telegram="Написать в Telegram", email="По электронной почте", discuss="Обсудить проект", other="Другие услуги",
               nav="Навигация", legal="Правовая информация", privacy="Обработка данных", terms="Условия работы",
               photograph="Константин Бабаджанян выступает на конференции"),
    "en": dict(name="Konstantin Babadzhanyan", home="Home", short="K. Babadzhanyan", practice="Konstantin Babadzhanyan’s independent consulting practice",
               services="Consulting services", skip="Skip to content", resume="CV", lang="Page language",
               outputs="What your team receives", proof="Relevant experience", more="Explore projects in this area",
               telegram="Message on Telegram", email="Send an email", discuss="Discuss a project", other="Other services",
               nav="Navigation", legal="Legal information", privacy="Privacy policy (in Russian)", terms="Engagement terms (in Russian)",
               photograph="Konstantin Babadzhanyan speaking at a conference")
}
# Small, self-contained illustrations keep the same language on the service page.
ICONS = {
    "strategy": '<path fill="#5c9b83" d="M3 62V48l21-12v26z"/><path fill="#92d3ad" d="M29 62V35l21-12v39z"/><path d="M55 62V22l21-12v52z"/>',
    "deals": '<circle cx="27" cy="36" r="24" fill="#6dae93"/><circle cx="53" cy="36" r="24" fill="#99cfb2"/><path d="M40 15.825a24 24 0 0 1 0 40.35 24 24 0 0 1 0-40.35Z"/>',
    "efficiency": '<path fill="#59937f" d="M6 38a32 32 0 0 0 64 0H54a16 16 0 0 1-32 0Z"/><path fill="#9ad7b9" d="M6 34h16a16 16 0 0 1 16-16V2A32 32 0 0 0 6 34Z"/><path d="M42 2v32h32A32 32 0 0 0 42 2Z"/>',
    "transformation": '<path fill="#5a9886" d="M3 49l37 19 37-19-37-19Z"/><path fill="#94d0ae" d="M3 34l37 19 37-19-37-19Z"/><path d="M3 19 40 1l37 18-37 19Z"/>'
}


def icon(key):
    return f'<svg aria-hidden="true" focusable="false" width="80" height="72" viewBox="0 0 80 72" fill="#def5cf">{ICONS[key]}</svg>'


def page(slug, lang):
    en = lang == "en"
    data = FACTS[slug][lang]
    label = LABELS[lang]
    path = f"services/{slug}/"
    url = PUBLIC + ("en/" if en else "") + path
    title = f"{data['search_title']} | {label['name']}"
    description = data["lead"]
    mail = "mailto:babadzhanyan.k.s@gmail.com?subject=" + quote(data["name"])
    tg = "https://t.me/kostya_younker?text=" + quote(data["contact"])
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type":"WebPage", "@id":url + "#webpage", "url":url, "name":title,
             "description":description, "inLanguage":lang, "mainEntity":{"@id":url + "#service"},
             "isPartOf":{"@id":PUBLIC + "#website"}},
            {"@type":"Service","@id":url + "#service", "url":url, "name":data["name"],
             "serviceType":data["name"], "description":description,
             "brand":{"@id":PUBLIC + "#practice-brand"},
             "provider":{"@type":"Person","@id":PUBLIC + "#person","name":label["name"],"url":PUBLIC + ("en/career/" if en else "career/")}},
            {"@type":"Brand","@id":PUBLIC + "#practice-brand","name":label["practice"],"url":PUBLIC}
        ]
    }
    outputs = "".join(f"<li><h3>{escape(name)}</h3><p>{escape(detail)}</p></li>" for name, detail in data["outputs"])
    examples = []
    for key, name, detail in data["proof"]:
        href = "../../" + case_path(key)
        examples.append(f'<li><h3><a data-event="service_case_open" data-placement="service-{slug}" href="{href}">{escape(name)}</a></h3><p>{escape(detail)}</p></li>')
    article = '<a href="../../blog/proverka-prognoza-prodavtsa/">Как проверить прогноз продавца перед покупкой бизнеса</a>' if slug == "deals" and not en else ""
    body = f'''<div class="service-intro">
<div><a class="service-parent" href="../../#advisory">{label["services"]}</a>
<h1>{escape(data["name"])}</h1><p class="service-lead">{escape(description)}</p>
<a class="service-button" href="#contact">{label["discuss"]}</a></div>
<figure class="service-evidence">{icon(slug)}<strong>{escape(data["metric"])}</strong><figcaption>{escape(data["caption"])}</figcaption></figure>
</div>
<section class="service-scope"><h2>{label["outputs"]}</h2><ul>{outputs}</ul></section>
<section class="service-proof"><h2>{label["proof"]}</h2><ul>{''.join(examples)}</ul><div class="service-reading"><a href="../../?areas={slug}#services">{label["more"]}</a>{article}</div></section>
<section class="service-contact" id="contact"><div><h2>{escape(data["ask"])}</h2><p>{escape(data["brief"])}</p></div>
<div class="service-actions"><a class="service-button" data-event="contact_click" data-channel="telegram" data-placement="service-{slug}" href="{tg}">{label["telegram"]}</a><a data-event="contact_click" data-channel="email" data-placement="service-{slug}" href="{mail}">{label["email"]}</a></div></section>'''
    return document(lang, path, title, description, graph, body, "website", slug)


def document(lang, path, title, description, graph, body, og_type, slug):
    en = lang == "en"
    root = "../../../" if en else "../../"
    label = LABELS[lang]
    url_ru, url_en = PUBLIC + path, PUBLIC + "en/" + path
    url = url_en if en else url_ru
    alt_path = "../../../" + path if en else "../../en/" + path
    share = PUBLIC + f"share-portfolio-{lang}-20261121.jpg"
    schema_json = json.dumps(graph, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    related = "".join(f'<a href="../../services/{key}/">{escape(val[lang]["name"])}</a>' for key, val in FACTS.items() if key != slug)
    alternate = "ru" if en else "en"
    language_links = "".join(
        f'<span aria-current="page">{code.upper()}</span>' if code == lang else
        f'<a hreflang="{alternate}" lang="{alternate}" href="{alt_path}">{code.upper()}</a>'
        for code in ("ru", "en")
    )
    styles = "\n".join(f'<link rel="stylesheet" href="{root}assets/{name}.css?v={VERSION}">' for name in ("site", "editorial", "typography", "service-page"))
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#124b38">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="ru" href="{url_ru}"><link rel="alternate" hreflang="en" href="{url_en}"><link rel="alternate" hreflang="x-default" href="{url_ru}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:image" content="{share}"><meta property="og:image:alt" content="{label["photograph"]}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.ico?v={VERSION}">
<link rel="icon" type="image/png" sizes="16x16" href="{root}favicon-16.png?v={VERSION}">
<link rel="icon" type="image/png" sizes="32x32" href="{root}favicon-32.png?v={VERSION}">
<link rel="apple-touch-icon" sizes="180x180" href="{root}apple-touch-icon.png?v={VERSION}">
{styles}
<script defer src="{root}assets/site.js?v={VERSION}"></script>
<script type="application/ld+json">{schema_json}</script>
</head><body class="design-system editorial-site service-page">
<a class="service-skip" href="#main">{label["skip"]}</a>
<header class="service-nav"><div class="wrap">
<a class="service-brand" href="../../"><span>{label["name"]}</span><span>{label["short"]}</span></a>
<nav aria-label="{label["nav"]}"><a href="../../career/">{label["resume"]}</a><span class="service-lang" role="group" aria-label="{label["lang"]}">{language_links}</span></nav>
</div></header>
<main id="main" tabindex="-1"><div class="wrap">{body}</div></main>
<footer class="service-footer"><nav class="wrap" aria-label="{label["other"]}"><strong>{label["other"]}</strong>{related}</nav>
<nav class="wrap" aria-label="{label["legal"]}"><a href="{root}oferta.html">{label["terms"]}</a><a href="{root}privacy.html">{label["privacy"]}</a></nav></footer>
</body></html>
'''


def offers(lang):
    titles = {
        "ru": ("Стратегия роста", "Сделки M&A", "Эффективность", "Трансформация"),
        "en": ("Growth strategy", "M&A advisory", "Operations", "Transformation")
    }
    names = dict(zip(("strategy", "deals", "efficiency", "transformation"), titles[lang]))
    links = []
    for slug, entry in FACTS.items():
        d = entry[lang]
        links.append(f'<a class="practice-offer" data-event="service_open" data-placement="home-{slug}" href="services/{slug}/">{icon(slug)}<h3>{escape(names[slug])}</h3><p>{escape(d["question"])}</p></a>')
    title = "Задачи бизнеса" if lang == "ru" else "How I can help"
    guide = "Выберите задачу, чтобы увидеть подход и примеры проектов" if lang == "ru" else "Choose a service to see my approach and examples of past work"
    return f'<section class="section" id="advisory"><div class="wrap"><h2><span class="section-title-text">{title}</span></h2><p class="practice-guide">{guide}</p><div class="practice-offers">' + "\n".join(links) + '</div></div></section>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify rendered files against their source")
    check = parser.parse_args().check
    stale = []
    expected_cases = None
    for lang in LABELS:
        folder = ROOT / ("en" if lang == "en" else "")
        home = folder / "index.html"
        source = home.read_text()
        start = "<!-- consulting services -->"
        end = "<!-- /consulting services -->"
        before, sep, tail = source.partition(start)
        if not sep or end not in tail:
            raise ValueError(f"Service section markers missing from {home}")
        content = before + start + "\n" + offers(lang) + "\n" + end + tail.split(end, 1)[1]
        # The catalogue dialog and printable case share the same accessible chart.
        article = (folder / "cases/product-mix-margin/index.html").read_text()
        figure = re.search(r'<figure class="pnl-waterfall" id="pnl-waterfall">.*?</figure>', article, re.S)
        if not figure:
            raise ValueError("Management P&L case is missing its waterfall")
        chart = figure[0].replace(' id="pnl-waterfall"', '', 1)
        career = folder / "career/index.html"
        pages = {home: content, career: career.read_text()}
        for path, markup in pages.items():
            pages[path], count = re.subn(r'(<!-- case waterfall -->).*?(<!-- /case waterfall -->)',
                                         lambda match: match[1] + chart + match[2], markup, flags=re.S)
            if count != 1:
                raise ValueError(f"Expected one P&L chart in {path}")
        # Career opens the same cards locally, one directory below the home page.
        by_id = {re.search(r'<details\b[^>]*\bid="([^"]+)"', m[0])[1]: m[0] for m in CARDS.finditer(pages[home])}
        def career_card(match):
            key = re.search(r'<details\b[^>]*\bid="([^"]+)"', match[0])[1]
            return by_id[key].replace('href="cases/', 'href="../cases/')
        pages[career] = CARDS.sub(career_card, pages[career])
        pages[home], cards = link_catalogue(pages[home], lang, False, PUBLIC)
        pages[career], career_cards = link_catalogue(pages[career], lang, True, PUBLIC)
        if set(cards) != set(career_cards) or (expected_cases is not None and set(cards) != expected_cases):
            raise ValueError("The home and career catalogues must cover the same cases in both languages")
        expected_cases = set(cards)
        if len({case_path(key) for key in cards}) != len(cards):
            raise ValueError("Duplicate case address")
        for key, data in cards.items():
            if key == SPECIAL:
                link = telegram_link(lang, PUBLIC + ("en/" if lang == "en" else "") + case_path(key))
                details = full_case_page(article, data, lang)
                details, count = re.subn(r'(<p class="pnl-lead">.*?</p>)(?:<a class="case-contact".*?</a>)?</header>',
                                         lambda match: match[1] + link + "</header>", details, flags=re.S)
                if count != 1:
                    raise ValueError("Missing or duplicate P&L introduction")
                pages[folder / case_path(key) / "index.html"] = details
            else:
                pages[folder / case_path(key) / "index.html"] = case_page(data, lang, PUBLIC, FACTS, LABELS[lang]['name'], document)
        if lang == "en":
            sitemap = ROOT / "sitemap.xml"
            pages[sitemap] = sitemap_with_cases(sitemap.read_text(), cards, PUBLIC)
        for slug in FACTS:
            pages[folder / "services" / slug / "index.html"] = page(slug, lang)
        if lang == "ru":
            # These pages are edited directly and share the same publication checks.
            for target in [ROOT / "cases/product-mix-margin/index.html", *ROOT.glob("*.html"), *ROOT.glob("blog/**/index.html")]:
                if target not in pages:
                    pages[target] = target.read_text()
        for target, html in pages.items():
            if lang == "ru":
                html = typeset(html)
            if target.is_file() and target.read_text() == html:
                continue
            if check:
                stale.append(str(target.relative_to(ROOT)))
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(html)
    if stale:
        raise SystemExit("Regenerate these pages: " + ", ".join(stale))


if __name__ == "__main__":
    main()
