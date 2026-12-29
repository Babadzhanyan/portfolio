"""Render bilingual service pages and their links on the two portfolio homepages."""
import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

from nbsp import typeset
from build_cases import VERSION, sample_actions, sample_gallery, sample_link, SERVICE_SHEETS, CARDS, SPECIAL, full_case_page, project_intro, case_page, case_path, link_catalogue, sitemap_with_cases, case_contacts, coaching_link

ROOT = Path(__file__).resolve().parent
PUBLIC = "https://babadzhanyan.github.io/portfolio/"
FACTS = json.loads((ROOT / "services/content.json").read_text())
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
    "mentoring": '<path fill="#94d0ae" d="M4 13h37a8 8 0 0 1 8 8v22H22L11 53V43H4z"/><path d="M33 26h43v30h-7v10L57 56H33z"/>',
    "strategy": '<path fill="#5c9b83" d="M3 62V48l21-12v26z"/><path fill="#92d3ad" d="M29 62V35l21-12v39z"/><path d="M55 62V22l21-12v52z"/>',
    "deals": '<circle cx="27" cy="36" r="24" fill="#6dae93"/><circle cx="53" cy="36" r="24" fill="#99cfb2"/><path d="M40 15.825a24 24 0 0 1 0 40.35 24 24 0 0 1 0-40.35Z"/>',
    "efficiency": '<path fill="#59937f" d="M6 38a32 32 0 0 0 64 0H54a16 16 0 0 1-32 0Z"/><path fill="#9ad7b9" d="M6 34h16a16 16 0 0 1 16-16V2A32 32 0 0 0 6 34Z"/><path d="M42 2v32h32A32 32 0 0 0 42 2Z"/>',
    "transformation": '<path fill="#5a9886" d="M3 49l37 19 37-19-37-19Z"/><path fill="#94d0ae" d="M3 34l37 19 37-19-37-19Z"/><path d="M3 19 40 1l37 18-37 19Z"/>'
}


def icon(key):
    return f'<svg aria-hidden="true" focusable="false" width="80" height="72" viewBox="0 0 80 72" fill="#def5cf">{ICONS[key]}</svg>'


# Interview coaching has its own landing page. It is separate from the four business filters.
MENTORING = {
    "ru": {
        "name": "Подготовка к кейс-интервью",
        "search_title": "Подготовка к кейс-интервью и разбор бизнес-задач",
        "lead": "Разберём кейс из моего атласа или вашу рабочую задачу. Проверим расчёты, отрепетируем минутную рекомендацию и ответы на вопросы интервьюера",
        "outputs": [
            ("Схема решения", "Запишем, какой выбор предстоит сделать и какие факторы могут изменить вывод"),
            ("Два сценария", "Сравним базовый расчёт с альтернативным и найдём порог, при котором решение меняется"),
            ("Обратная связь", "Отметим сильную часть ответа и выберем один навык для самостоятельной тренировки"),
        ],
        "ask": "Какую задачу разберём?",
        "brief": "Пришлите описание роли или условие задачи и свой ход решения. Для рабочих примеров замените названия и цифры условными",
        "contact": "Хочу разобрать своё решение и проверить расчёты. Сколько стоит встреча, сколько она длится и что подготовить?",
        "example": "Стоит ли покупать новую линию?",
        "prompt": "Учебный пример. Линия стоит 12 млн рублей. Компания готова вложиться, если линия окупится за три года или быстрее",
        "cash": "{} млн рублей в год",
        "years": "{} года",
        "answer": "Мой ответ на интервью",
        "reason": "Рекомендую покупку, если линия принесёт хотя бы 4 млн рублей дополнительного чистого денежного потока в год. Сначала проверю, хватит ли заказов для такой загрузки",
        "basis": "Простой срок окупаемости равен сумме инвестиций, делённой на постоянный дополнительный чистый денежный поток за год",
        "labels": dict(services="Консультация и менторство", discuss="Обсудить занятие", outputs="Что останется после встречи"),
        "link": "Пример ответа",
        "materials": {
            "atlas": "Мой атлас кейс-интервью",
            "scope": "14 типов задач в 18 отраслях",
            "open": "Открыть кейс аптечной сети",
            "heading": "Как вернуть прибыль аптечной сети?",
            "original": "Открыть в полном размере",
            "close": "Закрыть",
            "pages": [
                [
                    "Условие",
                    "Прибыль сети из 400 аптек упала с 1,9 до 1 млрд рублей. Совет директоров хочет вернуть её к 1,8 млрд"
                ],
                [
                    "Структура",
                    "Сначала выясняем причину падения прибыли. Затем сравниваем варианты роста по эффекту, вложениям и окупаемости"
                ],
                [
                    "Расчёт",
                    "Прибыль упала на 900 млн рублей. Снижение валовой маржи объясняет 720 млн (80%). Убыток 120 аптек составил 150 млн рублей"
                ],
                [
                    "Ответ",
                    "В учебном примере план даёт 850 млн рублей дополнительной прибыли в год при вложениях 1,1 млрд"
                ]
            ],
            "label": "Учебный пример",
            "practice": "Практика и преподавание",
            "projects": "Защита решений",
            "project": "На примерах из моих проектов по сделкам и цифровизации учу объяснять заказчику, сколько принесёт решение и при каких условиях оно окупится",
            "link": "Кейсы из моей практики",
            "training": "Провёл тренинг по Excel в Yakov & Partners",
            "bi": "Для курса по Power BI в МТС разрабатывал задания и проверял работы слушателей",
            "mts": "МТС",
            "experts": "Две годовые программы",
            "more": "Где я учился",
            "courses": [
                "School of Finance и School of Consulting",
                "Корпоративный цикл тренингов",
                "Базовый курс и практика структурирования",
                "Подготовка к кейс-интервью",
                "Базовая программа"
            ],
            "egor": "Егор Гиренко"
        },
    },
    "en": {
        "name": "Case interview coaching",
        "search_title": "Case interview coaching and business problem solving",
        "lead": "Practise a one-minute recommendation for your next interview. We’ll use a case from my atlas or a decision you face at work to test the logic, check the numbers and rehearse follow-up questions",
        "outputs": [
            ("A decision framework", "Map the choice you face and identify which factors could change your recommendation"),
            ("Two scenarios", "Compare your base case with an alternative and find the point at which your decision changes"),
            ("Personal feedback", "Identify what works in your answer and choose one skill to practise next"),
        ],
        "ask": "What would you like to work on?",
        "brief": "Share the role or the case prompt and your initial thinking. Use fictional names and figures for examples from work",
        "contact": "I’d like to test my reasoning and calculations. What’s your fee, how long is a session and what should I bring?",
        "example": "Should we buy a new production line?",
        "prompt": "Practice case. A production line costs RUB 12 million. The company requires a simple payback period of three years or less",
        "cash": "RUB {} million a year",
        "years": "{} years",
        "answer": "How I’d answer in an interview",
        "reason": "I’d invest if the line generates at least RUB 4 million in additional net cash flow a year. First, I’d check whether the order book supports that level of production",
        "basis": "Simple payback equals the upfront investment divided by a constant annual incremental net cash flow",
        "labels": dict(services="Consulting and mentoring", discuss="Discuss a session", outputs="What you’ll take away"),
        "link": "See a sample answer",
        "materials": {
            "atlas": "My case interview atlas",
            "scope": "14 types of problems across 18 industries",
            "open": "View the pharmacy case",
            "heading": "How can a pharmacy chain restore profits?",
            "original": "Open full-size page",
            "close": "Close",
            "pages": [
                [
                    "Brief",
                    "Annual operating profit across 400 pharmacies fell from RUB 1.9bn to RUB 1bn. How can the chain reach RUB 1.8bn by the end of 2028?"
                ],
                [
                    "Structure",
                    "Identify why profit fell. Compare five options against a RUB 3bn budget and a three-year payback limit for each initiative"
                ],
                [
                    "Analysis",
                    "Lower gross margin explains 80% of the decline, or RUB 720m out of RUB 900m. Separately, 120 pharmacies lost RUB 150m in the latest year"
                ],
                [
                    "Answer",
                    "Investing RUB 1.1bn could lift annual operating profit to RUB 1.85bn. If nearby stores retain just 15% of affected sales, profit falls short of target by RUB 110m"
                ]
            ],
            "label": "Practice case",
            "practice": "Consulting and teaching experience",
            "projects": "Defending a recommendation",
            "project": "We use examples from deals I’ve worked on and software teams I lead to explain what a decision is worth and when the investment will pay off",
            "link": "Browse my projects",
            "training": "I ran an Excel training session at Yakov & Partners",
            "bi": "I designed assignments and reviewed students’ work for a Power BI course for MTS",
            "mts": "MTS",
            "experts": "Two year-long programmes",
            "more": "My training",
            "courses": [
                "School of Finance and School of Consulting",
                "Corporate training series",
                "Case interview fundamentals and structuring drills",
                "Case interview preparation",
                "Core programme"
            ],
            "egor": "Egor Girenko"
        },
    }
}


def exercise_actions(lang, key, title):
    path = f"?example={key}"
    return sample_actions(lang, path + "&intent=project#contact", path + "#contact", key, title)


def coaching_materials(lang, text):
    root = "../../../img/" if lang == "en" else "../../img/"

    def mark(file, alt):
        return f'<img class="school-mark" src="{root}logos/{file}" alt="{escape(alt)}" loading="lazy">'

    def panel(key, heading, content):
        return (f'<dialog class="mentor-panel" id="{key}" aria-labelledby="{key}-heading">'
                f'<header><h2 id="{key}-heading">{heading}</h2><form method="dialog">'
                f'<button autofocus aria-label="{text["close"]}"><svg width="20" height="20" viewBox="0 0 20 20" '
                f'aria-hidden="true"><path d="M4 4l12 12M4 16L16 4" fill="none" stroke="currentColor" '
                f'stroke-width="2" stroke-linecap="round"/></svg></button></form></header>{content}</dialog>')

    atlas_root = root + ("en/" if lang == "en" else "")
    pages = []
    for key, (title, finding) in zip(("brief", "structure", "margin", "decision"), text["pages"], strict=True):
        pages.append(f'<button type="button" data-page="{atlas_root}atlas-{key}.png" data-finding="{escape(finding)}">{escape(title)}</button>')
    sample = atlas_root + ("atlas-brief.png" if lang == "en" else "atlas-margin.png")
    preview = (f'<a id="pharmacy" class="atlas-preview" href="{sample}" data-mentor="case-atlas" aria-haspopup="dialog">'
               f'<strong>{text["atlas"]}</strong><span>{text["scope"]}</span>'
               f'<img src="{sample}" alt="" width="1680" height="1189" fetchpriority="high" decoding="sync">'
               f'<span>{text["open"]}<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
               f'stroke-width="2" aria-hidden="true"><path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6"/></svg></span></a>')
    atlas = panel("case-atlas", f'<span>{text["label"]}</span>{text["heading"]}',
                  f'<div class="atlas-steps" role="group" aria-label="{text["label"]}">{"".join(pages)}</div>'
                  f'<p aria-live="polite"></p><a href="{sample}" target="_blank" rel="noopener">'
                  f'<img width="1680" height="1189" alt="">{text["original"]}</a>' + exercise_actions(lang, "pharmacy", text["heading"]))
    experts = mark("experts.svg", "The Experts")
    providers = [experts, "Fless", mark("crafting-cases.png", "Crafting Cases"), "Case Prep", text["egor"]]
    courses = "".join(f'<div><dt>{provider}</dt><dd>{detail}</dd></div>'
                      for provider, detail in zip(providers, text["courses"], strict=True))
    training = panel("training", text["more"], f"<dl>{courses}</dl>")
    experience = (f'<section class="mentor-practice" aria-labelledby="mentor-title">'
                  f'<h2 id="mentor-title">{text["practice"]}</h2><div class="mentor-record">'
                  f'<div><h3>{text["projects"]}</h3><p>{text["project"]}</p>'
                  f'<a href="../../?all=1#services">{text["link"]}</a></div>'
                  f'<div><p>{mark("yakov.svg", "Yakov & Partners")}<span>{text["training"]}</span></p>'
                  f'<p>{mark("mts.svg", text["mts"])}<span>{text["bi"]}</span></p></div></div>'
                  f'<div class="mentor-training">{experts}<span>{text["experts"]}</span>'
                  f'<button type="button" data-mentor="training" aria-haspopup="dialog">{text["more"]}</button></div></section>')
    return preview, experience + training + atlas


def practice_case(data, lang):
    """Illustrative cash flows in millions of roubles, annual periods, a common zero baseline."""
    rows = []
    for cash in (4, 3):
        years, remainder = divmod(12, cash)
        if remainder:
            raise ValueError("The teaching example uses whole years")
        rows.append(f'<div class="payback-row"><dt>{data["cash"].format(cash)}</dt>'
                    f'<dd><svg aria-hidden="true" focusable="false" width="160" height="16" viewBox="0 0 160 16" preserveAspectRatio="none">'
                    f'<rect width="{years * 40}" height="16" rx="3"/></svg><strong>{data["years"].format(years)}</strong></dd></div>')
    return (f'<section class="service-proof practice-case" id="example" aria-labelledby="example-title">'
            f'<h2 id="example-title">{data["example"]}</h2><p>{data["prompt"]}</p>'
            f'<figure><dl>{"".join(rows)}</dl><figcaption>{data["basis"]}</figcaption></figure>'
            f'<h3>{data["answer"]}</h3><p>{data["reason"]}</p>{exercise_actions(lang, "payback", data["example"])}</section>')


def coaching_links(markup, lang, career=False):
    """Link the hero and contact section to the localized session overview."""
    data = MENTORING[lang]
    path = "../services/mentoring/" if career else "services/mentoring/"
    title = data["name"] if career else ("Как проходит занятие" if lang == "ru" else "How a session works")
    where = "career" if career else "home"
    link = (f'<a class="mentoring-preview" href="{path}" data-event="service_open" '
            f'data-placement="{where}-mentoring">{title}</a>')
    if career:
        anchor = r'(<a href="\.\./index.html">[^<]+</a>)'
    else:
        label = "Менторство" if lang == "ru" else "Mentoring"
        hero = (f'<a id="mentoring" aria-label="{label} – {title.lower()}" '
                f'data-event="service_open" data-placement="hero-mentoring" href="{path}">{label}</a>')
        markup, count = re.subn(r'<a\b[^>]*\bid="mentoring"[^>]*>[^<]+</a>', hero, markup)
        if count != 1:
            raise ValueError(f"Expected one mentoring link on the {lang} home page")
        anchor = r'(<p class="contact-prompt"><strong>(?:Подготовка|Case interview)[^<]*</strong>[^<]*</p>)'
    updated, count = re.subn(anchor + r'(?:<a class="mentoring-preview"[^>]+>[^<]+</a>)?', lambda m: m[1]+link, markup)
    if count != 1:
        raise ValueError(f"Expected one link to the mentoring page in {where} ({lang})")
    return updated


def coaching_topics(cards):
    # Only public catalogue titles can enter an enquiry. Ignore arbitrary URL text.
    topics = {case_path(key).split('/')[1]: card['title'] for key, card in cards.items()}
    data = json.dumps(topics, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return f'<script type="application/json" id="coaching-topics">{data}</script>'


def contact_block(data, lang, placement, anchor="contact"):
    label = LABELS[lang]
    subject = data.get("headline", data["name"])
    greeting = "Hi Konstantin," if lang == "en" else "Константин, добрый день!"
    message = greeting + "\n\n" + data["contact"]
    mail = "mailto:babadzhanyan.k.s@gmail.com?subject=" + quote(subject, safe="")
    mail += "&amp;body=" + quote(message.replace("\n", "\r\n"), safe="")
    tg = "https://t.me/kostya_younker?text=" + quote(message, safe="")
    return (f'<section class="service-contact" id="{anchor}" aria-labelledby="{anchor}-title">'
            f'<div><h2 id="{anchor}-title">{escape(data["ask"])}</h2><p>{escape(data["brief"])}</p></div>'
            f'<div class="service-actions" role="group" aria-labelledby="{anchor}-title">'
            f'<a class="service-button" data-event="contact_click" data-channel="telegram" data-placement="service-{placement}" href="{tg}">{label["telegram"]}</a>'
            f'<a data-event="contact_click" data-channel="email" data-placement="service-{placement}" href="{mail}">{label["email"]}</a></div></section>')


def page(slug, lang, cards):
    en = lang == "en"
    coaching = slug == "mentoring"
    data = MENTORING[lang] if coaching else FACTS[slug][lang]
    label = {**LABELS[lang], **data.get("labels", {})}
    parent = "contact" if coaching else "advisory"
    name = data.get("headline", data["name"])
    preview = (f'<a class="example-link" href="#example">{data["link"]}</a>' if coaching else "")
    path = f"services/{slug}/"
    url = PUBLIC + ("en/" if en else "") + path
    title = f"{data['search_title']} – {label['name']}"
    description = data["lead"]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type":"WebPage", "@id":url + "#webpage", "url":url, "name":title,
             "description":description, "inLanguage":lang, "mainEntity":{"@id":url + "#service"},
             "isPartOf":{"@id":PUBLIC + "#website"}},
            {"@type":"Service","@id":url + "#service", "url":url, "name":name,
             "serviceType":name, "description":description,
             "brand":{"@id":PUBLIC + "#practice-brand"},
             "provider":{"@type":"Person","@id":PUBLIC + "#person","name":label["name"],"url":PUBLIC + ("en/career/" if en else "career/")}},
            {"@type":"Brand","@id":PUBLIC + "#practice-brand","name":label["practice"],"url":PUBLIC}
        ]
    }
    outputs = "".join(f"<li><h3>{escape(name)}</h3><p>{escape(detail)}</p></li>" for name, detail in data["outputs"])
    examples = []
    for key, case_title, detail in data.get("proof", ()):
        href = "../../" + case_path(key)
        examples.append(f'<li><h3><a data-event="service_case_open" data-placement="service-{slug}" href="{href}">{escape(case_title)}</a></h3><p>{escape(detail)}</p></li>')
    article = '<a href="../../blog/proverka-prognoza-prodavtsa/">Как проверить прогноз продавца перед покупкой бизнеса</a>' if slug == "deals" and not en else ""
    evidence = coaching_topics(cards) + practice_case(data, lang) if coaching else f'''<section class="service-proof"><h2>{label["proof"]}</h2><ul>{''.join(examples)}</ul><div class="service-reading"><a href="../../?areas={slug}#services">{label["more"]}</a>{article}</div></section>'''
    if coaching:
        spotlight, materials = coaching_materials(lang, data["materials"])
        evidence = materials + evidence
    else:
        spotlight = f'<figure class="service-evidence">{icon(slug)}<strong>{escape(data["metric"])}</strong><figcaption>{escape(data["caption"])}</figcaption></figure>'
    if slug == "transformation":
        key = "case-rocket-ai-1c"
        case_title = "Testing the procurement tool" if en else "Приёмка ИИ в закупках"
        preview = (f'<a class="example-link" data-event="service_case_open" data-placement="intro-{slug}" '
                   f'href="../../{case_path(key)}">{escape(data["link"])}</a>')
        # Keep the practice-wide portfolio value separate from the procurement pilot.
        evidence += spotlight
        spotlight = (f'<aside class="service-highlight">{icon(slug)}<h2>{escape(case_title)}</h2>'
                     f'<p>{escape(data["role"])}</p></aside>')
        contact = contact_block(data["pilot"], lang, "ai-pilot") + contact_block(data, lang, slug, "portfolio-contact")
    else:
        contact = contact_block(data, lang, slug)
    if not coaching:
        evidence = sample_link(SERVICE_SHEETS[slug], lang, "../../../" if en else "../../", "service") + evidence
    body = f'''<div class="service-intro">
<div><a class="service-parent" href="../../#{parent}">{label["services"]}</a>
<h1>{escape(name)}</h1><p class="service-lead">{escape(description)}</p>
<a class="service-button" href="#contact">{label["discuss"]}</a>{preview}</div>
{spotlight}
</div>
<section class="service-scope"><h2>{label["outputs"]}</h2><ul>{outputs}</ul></section>
{evidence}
{contact}'''
    return document(lang, path, title, description, graph, body, "website", slug)


def site_script(lang):
    root = "../../../" if lang == "en" else "../../"
    return f'<script defer src="{root}assets/site.js?v={VERSION}"></script>'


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
    locales = ""
    if slug == "mentoring":
        primary, alternate_locale = ("en_US", "ru_RU") if en else ("ru_RU", "en_US")
        locales = (f'<meta property="og:locale" content="{primary}">'
                   f'<meta property="og:locale:alternate" content="{alternate_locale}">')
    styles = "\n".join(f'<link rel="stylesheet" href="{root}assets/{name}.css?v={VERSION}">' for name in ("site", "editorial", "typography", "service-page"))
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#124b38">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="ru" href="{url_ru}"><link rel="alternate" hreflang="en" href="{url_en}"><link rel="alternate" hreflang="x-default" href="{url_ru}">
{locales}<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:image" content="{share}"><meta property="og:image:alt" content="{label["photograph"]}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.ico?v={VERSION}">
<link rel="icon" type="image/png" sizes="16x16" href="{root}favicon-16.png?v={VERSION}">
<link rel="icon" type="image/png" sizes="32x32" href="{root}favicon-32.png?v={VERSION}">
<link rel="apple-touch-icon" sizes="180x180" href="{root}apple-touch-icon.png?v={VERSION}">
{styles}
{site_script(lang)}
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


# Each service pairs one decision with one project that demonstrates the outcome.
EXAMPLES = {
    "strategy": ("case-b2b-saas", ("Цель $120 млн", "План по выручке к 2030 году утвердили акционеры ИТ-компании"), ("$120m target", "Shareholders approved the software company’s revenue plan for 2030")),
    "deals": ("case-apparel-sell-side", ("≈ $2 млн", "Стоимость бизнеса при продаже бренда одежды"), ("≈ $2m", "Valuation of the clothing business I helped sell")),
    "efficiency": ("case-steel-transformation", ("+10%", "Прирост годового темпа выпуска стали на заводе, где я запустил проектный офис"), ("+10%", "Increase in annualised steel output at the plant where I set up the project office")),
    "transformation": ("case-rocket-ai-1c", ("55 секунд", "Медиана времени до выгрузки файла для 1С в 30 испытаниях ИИ"), ("55 seconds", "Median time to generate a product file for 1C across 30 AI tests")),
}


def offer_art(slug):
    """Folded forms in a local palette. The captions supply the evidence."""
    shapes = {
        "strategy": '<path d="M8 76V60L38 44V60Z M40 59V38L70 22V43Z M72 42V18L102 2V26Z"/><path fill="#20664e" d="M8 76L38 60L59 70L29 86Z M40 59L70 43L91 53L61 69Z M72 42L102 26L123 36L93 52Z"/><path fill="#94c9a9" d="M38 60V44L40 43V59L59 68V70ZM70 43V23L72 22V42L91 51V53Z"/>',
        "deals": '<g transform="rotate(-23 64 46)"><path fill-rule="evenodd" d="M52 11a35 35 0 1 1 0 70a35 35 0 1 1 0-70 M52 26a20 20 0 1 0 0 40a20 20 0 1 0 0-40"/><path fill="#31765e" fill-rule="evenodd" d="M82 11a35 35 0 1 1 0 70a35 35 0 1 1 0-70 M82 26a20 20 0 1 0 0 40a20 20 0 1 0 0-40"/><path d="M52 11a35 35 0 0 1 35 35H72a20 20 0 0 0-20-20Z"/></g>',
        "efficiency": '<g transform="rotate(-18 64 46)"><path d="M62 7A39 39 0 1 0 103 48H81A17 17 0 1 1 62 29Z"/><path fill="#2e755d" d="M67 1V23A25 25 0 0 1 92 43H114A47 47 0 0 0 67 1Z"/><path fill="#9ad6b5" d="M67 29V43H85A19 19 0 0 0 67 29Z"/></g>',
        "transformation": '<path fill="#124837" d="M8 59L64 32L120 59L64 86Z"/><path fill="#528f72" d="M8 59L64 86V91L8 64Z"/><path fill="#60ab89" d="M8 44L64 17L120 44L64 71Z"/><path fill="#9ad6b5" d="M8 44L64 71V76L8 49Z"/><path d="M8 29L64 2L120 29L64 56Z"/><path fill="#75ba99" d="M8 29L64 56V61L8 34Z"/>'
    }
    return (f'<svg aria-hidden="true" focusable="false" width="128" height="94" viewBox="0 0 128 94" fill="url(#fold-{slug})">'
            f'<defs><linearGradient id="fold-{slug}" x1="0%" y1="0%" x2="95%" y2="95%">'
            '<stop stop-color="#b5e5c4"/><stop offset=".45" stop-color="#5ca383"/><stop offset="1" stop-color="#103c30"/>'
            f'</linearGradient></defs>{shapes[slug]}</svg>')


def offers(lang):
    en = lang == "en"
    names = (("Growth strategy", "M&A advisory", "Operations", "Transformation") if en else
             ("Стратегия роста", "Сделки M&A", "Эффективность", "Трансформация"))
    links = []
    for name, (slug, (key, ru, eng)) in zip(names, EXAMPLES.items(), strict=True):
        metric, caption = eng if en else ru
        label = "View case" if en else "Смотреть кейс"
        links.append(
            f'<article class="offer-pair"><a class="practice-offer" data-event="service_open" data-placement="home-{slug}" href="services/{slug}/">'
            f'{offer_art(slug)}<h3>{escape(name)}</h3><p>{escape(FACTS[slug][lang]["question"])}</p></a>'
            f'<a class="offer-proof" aria-label="{label} – {escape(name)}, {escape(metric)}. {escape(caption)}" data-event="service_case_open" data-placement="example-{slug}" href="{case_path(key)}">'
            f'<strong>{escape(metric)}</strong><span>{escape(caption)}</span><b>{label}</b></a></article>')
    title = "Decisions I help clients make" if en else "Какие решения я помогаю принять"
    contact = "Discuss a project" if en else "Обсудить задачу"
    return (f'<section class="section" id="advisory"><div class="wrap"><div class="advisory-heading">'
            f'<h2><span class="section-title-text">{title}</span></h2><a href="#contact">{contact}</a></div>'
            '<div class="practice-offers">' + "\n".join(links) + '</div></div></section>')


def project_contacts(source, lang):
    en = lang == "en"
    subject = "Project enquiry" if en else "Обсуждение проекта"
    request = ("Hi Konstantin,\n\nI’d like to discuss a project with you. What would you need to estimate the scope and timeline?"
               if en else "Константин, добрый день!\n\nХочу обсудить с вами проект. Что подготовить для оценки объёма работ и сроков?")
    def contact(match):
        tag, channel, address = match.groups()
        query = ("subject=" + quote(subject, safe="") + "&amp;body=" + quote(request.replace("\n", "\r\n"), safe="")
                 if channel == "email" else "text=" + quote(request, safe=""))
        return f'{tag}{address}?{query}"'
    source, count = re.subn(r'(<a class="home-reading-contact-link" data-channel="(\w+)"[^>]* href=")([^?"]+)[^"]*"', contact, source)
    if count != 3:
        raise ValueError(f"Expected three project channels for {lang}")
    clear = "Different project" if en else "Другая задача"
    topic = f'<div class="contact-topic" hidden><strong></strong><button type="button">{clear}</button></div>'
    source, count = re.subn(r'(?:<div class="contact-topic" hidden>.*?</button></div>)?<div class="contact-options">',
                            lambda m: topic + '<div class="contact-options">', source)
    if count != 1:
        raise ValueError(f"Expected one contact section for {lang}")
    intro = quote(project_intro(lang), safe="")
    channels = [("telegram", "Discuss on Telegram" if en else "Обсудить в Telegram"),
                ("email", "Discuss by email" if en else "Обсудить по почте")]
    links = "\n".join(f'<a class="case-modal-contact" data-draft="consultation" data-channel="{key}" '
                      f'data-event="cta_click" data-placement="case-consultation" href="#contact">{label}</a>'
                      for key, label in channels)
    source, count = re.subn(r'<div class="case-modal-foot"[^>]*>.*?(?=<a class="case-modal-contact" data-draft="mentoring")',
                            lambda m: f'<div class="case-modal-foot" data-intro="{intro}">\n<strong class="case-enquiry-topic"></strong>\n{links}\n', source, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one project dialog for {lang}")
    return source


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
        source, count = re.subn(r'<a class="case-modal-contact" data-draft="mentoring"[^>]*>[^<]+</a>',
                                lambda m: coaching_link(lang), source)
        if count != 1:
            raise ValueError(f"Expected one coaching action in {home}")
        source = project_contacts(source, lang)
        start = "<!-- consulting services -->"
        end = "<!-- /consulting services -->"
        before, sep, tail = source.partition(start)
        if not sep or end not in tail:
            raise ValueError(f"Service section markers missing from {home}")
        content = before + start + "\n" + offers(lang) + "\n" + end + tail.split(end, 1)[1]
        # Keep the worksheets inside the existing deliverables section, before its disclosures.
        content, count = re.subn(r'(<section [^>]*id="how".*?</h2>).*?(?=<div class="home-reading-supporting">)',
                                 lambda m: m[1] + sample_gallery(lang), content, flags=re.S)
        if count != 1:
            raise ValueError(f"Missing worksheet gallery in {home}")
        # The catalogue dialog and printable case share the same accessible chart.
        article = (folder / "cases/product-mix-margin/index.html").read_text()
        # This article retains its own head when the other case pages are rebuilt.
        article, count = re.subn(r'(<link\b[^>]*\bhref="(?:\.\./){2,3}[^"?#]+\.(?:css|png|ico))(?:\?v=[0-9.]+)?"',
                                 lambda match: f'{match[1]}?v={VERSION}"', article)
        if count != 9:
            raise ValueError(f"Expected five stylesheets and four icons in the {lang} P&L case")
        figure = re.search(r'<figure class="pnl-waterfall" id="pnl-waterfall">.*?</figure>', article, re.S)
        if not figure:
            raise ValueError("Management P&L case is missing its waterfall")
        chart = figure[0].replace(' id="pnl-waterfall"', '', 1)
        career = folder / "career/index.html"
        pages = {home: coaching_links(content, lang), career: coaching_links(career.read_text(), lang, career=True)}
        alternate = "ru_RU" if lang == "en" else "en_US"
        for path, markup in pages.items():
            # Home and career HTML double as sources. Rebuild the alternate regardless of attribute order.
            markup = re.sub(r"""<meta\b[^>]*\bproperty=["']og:locale:alternate["'][^>]*>[ \t]*\n?""", "", markup)
            markup, count = re.subn(r"""<meta\b[^>]*\bproperty=["']og:locale["'][^>]*>""",
                                    rf'\g<0>\n<meta property="og:locale:alternate" content="{alternate}"/>', markup)
            if count != 1:
                raise ValueError(f"Expected one primary Open Graph locale in {path}")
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
            url = PUBLIC + ("en/" if lang == "en" else "") + case_path(key)
            link = case_contacts(lang, url, data["title"])
            if key == SPECIAL:
                details = full_case_page(article, data, lang, url, site_script(lang), FACTS["efficiency"][lang]["name"])
                details, count = re.subn(r'(<p class="pnl-lead">.*?</p>)(?:<a class="case-contact".*?</a>|<div class="case-contacts"[^>]*>.*?</div>)?</header>',
                                         lambda match: match[1] + link + "</header>", details, flags=re.S)
                if count != 1:
                    raise ValueError("Missing or duplicate P&L introduction")
                pages[folder / case_path(key) / "index.html"] = details
            else:
                pages[folder / case_path(key) / "index.html"] = case_page(data, lang, PUBLIC, FACTS, LABELS[lang]['name'], document, link)
        if lang == "en":
            sitemap = ROOT / "sitemap.xml"
            pages[sitemap] = sitemap_with_cases(sitemap.read_text(), cards, PUBLIC, ("services/mentoring/",))
        for slug in (*FACTS, "mentoring"):
            pages[folder / "services" / slug / "index.html"] = page(slug, lang, cards)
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
