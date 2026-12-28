"""Build standalone case studies from the reviewed public portfolio cards."""

import json
from pathlib import Path
import re
from html import escape, unescape
from case_exhibits import case_exhibit, DECISIONS
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

CARDS = re.compile(r'<details\b[^>]*\bclass="case-card"[^>]*>.*?</details>', re.S)
PERMALINK = re.compile(r'<p class="case-permalink"><a [^>]*>[^<]*</a></p>')
EXHIBIT = re.compile(r'<figure class="case-exhibit(?: [^"]*)?">.*?</figure>', re.S)
VISUAL_SLOT = re.compile(r'<div class="fact fact--visual case-exhibit-slot">.*?</dd></div>', re.S)
PRIOR_VISUAL = re.compile(r'<div class="fact fact--visual">.*?</dd></div>', re.S)
SCHEMA = re.compile(r'(<script type="application/ld\+json" id="profile-schema">\s*)(\{.*?\})(\s*</script>)', re.S)
SPECIAL = "case-rocket-margin"
# Existing partner project codes give way to descriptive, anonymous public addresses.
SLUGS = {SPECIAL: "product-mix-margin", "case-rocket-it-strategy": "agribusiness-digital-portfolio",
         "case-rocket-data": "manufacturing-management-reporting", "case-rocket-vet-forms": "veterinary-records",
         "case-rocket-ai-1c": "procurement-ai", "case-rocket-online": "online-sales-strategy"}


# These brief engagements support one decision and a personal contribution.
# Leave out a separate deliverable list when it would restate the same evidence.
BRIEFS = {
    "case-glonass-international", "case-coal-fleet-efficiency", "case-boutique-competitive-research",
    "case-warehouse-sublease-model", "case-bakery-distributor-bi", "case-mos-product-funnel",
    "case-bank-lean-construction", "case-defi-fundraising",
}


# Programme pages and their supporting studies share one list entry and keep their original URLs.
PROGRAMMES = {
    "case-rocket-it-strategy": ("case-rocket-margin", "case-rocket-data", "case-nationwide-price-monitoring",
                               "case-rocket-ai-1c", "case-rocket-vet-forms", "case-rocket-online"),
    "case-glonass-strategy": ("case-glonass-office", "case-glonass-satellite", "case-glonass-uav",
                              "case-glonass-logistics", "case-glonass-international"),
    "case-b2b-saas": ("case-it-pricing-benchmark",),
    "case-yandex-sales": ("case-yandex-client-portfolios", "case-yandex-sales-efficiency",
                          "case-yandex-client-development"),
}
PARENT = {child: key for key, group in PROGRAMMES.items() for child in group}
RELATIONS = re.compile(r'<div class="fact fact--scope case-relations">.*?</dd></div>', re.S)


def project_links(data, lang, page=False):
    """The same hierarchy opens nearby work in the dialog or on an addressable article."""
    if not data['links']:
        return ''
    back = data['id'] in PARENT
    if back:
        label = 'Main project' if lang == 'en' else 'Основной проект'
    elif len(data['links']) == 1:
        label = 'Pricing analysis' if lang == 'en' else 'Ценовой анализ'
    else:
        label = 'Workstreams' if lang == 'en' else 'Направления работы'
    items = []
    for key, name, lead in data['links']:
        target = f'href="../../{case_path(key)}"' if page else f'href="#{key}" aria-haspopup="dialog"'
        summary = '' if back else f'<span>{escape(lead)}</span>'
        items.append(f'<a {target}><strong>{escape(name)}</strong>{summary}</a>')
    links = f'<div class="case-family">{"".join(items)}</div>'
    if page:
        return f'<section class="case-relations"><h2>{label}</h2>{links}</section>'
    return f'<div class="fact fact--scope case-relations"><dt>{label}</dt><dd>{links}</dd></div>'


def describe_project(work, key, home):
    if key in PARENT:
        work['isPartOf'] = {'@id': home + '#' + PARENT[key]}
    elif key in PROGRAMMES:
        work['hasPart'] = [{'@id': home + '#' + child} for child in PROGRAMMES[key]]


def case_path(key):
    if not re.fullmatch(r'case-[a-z0-9]+(?:-[a-z0-9]+)*', key):
        raise ValueError(f"Invalid public case ID: {key}")
    return "cases/" + SLUGS.get(key, key.removeprefix("case-")) + "/"


# Single-page teaching examples use illustrative inputs and link back to the real project.
VERSION = json.loads((Path(__file__).parent / "version.json").read_text())["assets"]
SHEETS = json.loads((Path(__file__).parent / "files/examples/manifest.json").read_text())
SHEET_LINK = re.compile(r'<a class="work-sample".*?</a>(?:<div class="sample-links".*?</div>)?', re.S)
CASE_SHEETS = {s["ru"]["url"].rstrip("/").split("/")[-1]: key for key, s in SHEETS.items()}
RELATED_SHEETS = {
    "consumer-buy-side": "deal", "yandex-client-development": "sales",
    "yandex-client-portfolios": "sales", "pulp-hse-workforce": "team",
    "manufacturing-management-reporting": "portfolio", "online-sales-strategy": "portfolio",
}
SERVICE_SHEETS = {"strategy": "growth", "deals": "deal", "efficiency": "margin", "transformation": "ai"}


def sample_actions(lang, project, lesson, placement, title):
    en = lang == "en"
    def action(intent, path, text):
        return (f'<a href="{escape(path)}" data-event="service_open" data-placement="{placement}-{intent}" '
                f'aria-label="{text} – {escape(title)}">{text}</a>')
    return ('<div class="sample-links">'
            + action("project", project, "Discuss a project" if en else "Обсудить проект")
            + action("lesson", lesson, "Book a session" if en else "Записаться на занятие") + '</div>')


def sheet_actions(key, lang, place):
    sample = SHEETS[key][lang]
    slug = sample["url"].rstrip("/").split("/")[-1]
    base = {"home": "", "career": "../", "article": "../../", "service": "../../", "gallery": ""}[place]
    project = f'{base}cases/{slug}/#project'
    lesson = f'{base}services/mentoring/?case={slug}&sheet=1#contact'
    return sample_actions(lang, project, lesson, f"{place}-{key}", sample["title"])


def sample_link(key, lang, base, place, related=False):
    if not key:
        return ""
    sample = SHEETS[key][lang]
    path = f'{base}files/examples/{key}-{lang}'
    label = "Worked example with illustrative data" if lang == "en" else "Пример на условных данных"
    if related:
        label = "Example from another project using illustrative figures" if lang == "en" else "Пример из другого проекта на условных данных"
    action = "Open PDF" if lang == "en" else "Открыть PDF"
    return (f'<a class="work-sample" href="{path}.pdf?v={VERSION}" data-event="sample_open" data-placement="{place}-{key}">'
            f'<img alt="" loading="lazy" decoding="async" width="900" height="1612" src="{path}.png?v={VERSION}">'
            f'<span><small>{label}</small><strong>{escape(sample["title"])}</strong>'
            f'<span>{escape(sample["summary"])}</span><b>{action}</b></span></a>' + sheet_actions(key, lang, place))


def sample_for_case(case_id, lang, place):
    slug = case_path(case_id).split("/")[1]
    prefix = {"home": "", "career": "../", "article": "../../"}[place]
    key = CASE_SHEETS.get(slug) or RELATED_SHEETS.get(slug)
    return sample_link(key, lang, prefix + ("../" if lang == "en" else ""), place, slug not in CASE_SHEETS)


def hr_preview(key, lang, page=False, prefix=""):
    if key != "case-rocket-data":
        return ""
    if page:
        prefix = "../../"
    assets = prefix + ("../" if lang == "en" else "") + "assets/hr-case/"
    if lang == "en":
        label = "HR dashboard in Apache Superset"
        title = "Change the roster or hire more people?"
        action = "Read the case study"
    else:
        label = "HR-дашборд в Apache Superset"
        title = "Изменить график смен или расширить штат?"
        action = "Читать разбор"
    link = (f'<a class="work-sample hr-preview" href="{prefix}blog/hr-analytics/">'
            f'<img alt="" loading="lazy" decoding="async" width="1920" height="1302" src="{assets}overview-{lang}.png">'
            f'<span><small>{label}</small><strong>{title}</strong><b>{action}</b></span></a>')
    if page:
        return link
    caption = "Further reading" if lang == "en" else "Подробнее о проекте"
    return f'<div class="fact case-preview"><dt class="sr-only">{caption}</dt><dd>{link}</dd></div>'


def sample_gallery(lang):
    en = lang == "en"
    base = "../" if en else ""
    lead = ("These one-page worksheets use illustrative figures" if en else
            "Задачи из проектов с расчётами на условных данных")
    collection = "All 8 worksheets in one PDF" if en else "Все 8 примеров в одном PDF"
    featured = [
        ("deal", "Покупка завода", "Проверка долговой нагрузки", "Plant acquisition", "Debt service capacity"),
        ("margin", "Маржа производства", "Выбор между двумя заказами", "Production margins", "Comparing two orders"),
        ("steel", "Выпуск стали", "Проверка суточного плана", "Steel output", "Testing a change in output"),
    ]
    blocks = []
    for key, title, action, title_en, action_en in featured:
        sample = SHEETS[key][lang]
        url = sample['url'].split('/portfolio/')[-1].removeprefix('en/')
        path = f'{base}files/examples/{key}-{lang}'
        details = 'View project' if en else 'Кейс'
        blocks.append(
            f'<li><img width="900" height="1612" loading="lazy" decoding="async" src="{path}.png?v={VERSION}" alt="">'
            f'<span><strong>{title_en if en else title}</strong><span>{action_en if en else action}</span></span>'
            f'<div class="sample-actions"><a class="sample-page" data-event="sample_open" data-placement="home-{key}" '
            f'href="{path}.pdf?v={VERSION}" aria-label="{"Open PDF" if en else "Открыть PDF"} – {title_en if en else title}">'
            f'<b>{"Open PDF" if en else "Открыть PDF"}</b></a>'
            f'<a class="sample-project" href="{url}" aria-label="{details} – {title_en if en else title}">{details}</a></div>{sheet_actions(key, lang, "gallery")}</li>')
    return (f'<div class="sample-library"><p>{lead}</p><ul>{"".join(blocks)}</ul>'
            f'<a class="sample-book" data-event="sample_open" data-placement="home-book" '
            f'href="{base}files/examples/examples-{lang}.pdf?v={VERSION}">{collection}</a></div>')


def plain(markup):
    return " ".join(unescape(re.sub(r'<[^>]*>', '', markup)).split())


def field(pattern, source):
    match = re.search(pattern, source, re.S)
    if not match or not plain(match[1]):
        raise ValueError(f"Missing case field: {pattern}")
    return plain(match[1])


def card_content(markup):
    key = re.search(r'<details\b[^>]*\bid="([^"]+)"', markup)[1]
    previous_figure = re.search(r'(<figure class="proof-visual(?: [^"]*)?">.*?</figure>)', markup, re.S)
    fields = {name: field(r'<div class="fact fact--' + name + r'">.*?<dd>(.*?)</dd>', markup)
              for name in ("situation", "task", "action", "result")}
    fields['abstract'] = fields['action'].rstrip(".") + ". " + fields['result']
    return dict(fields, public_figure=previous_figure[1] if previous_figure else '', id=key, title=field(r'<strong class="case-title">(.*?)</strong>', markup),
                lead=field(r'<span class="case-context">(.*?)</span>', markup),
                industries=re.search(r' data-industries="([^"]+)"', markup)[1].split(),
                areas=re.search(r' data-categories="([^"]+)"', markup)[1].split(),
                artifacts=[(plain(title), [plain(item) for item in re.findall(r'<li>(.*?)</li>', components, re.S)])
                           for title, components in re.findall(
                               r'<div class="artifact-copy">\s*<strong>(.*?)</strong>\s*<div class="artifact-map">.*?'
                               r'<ul class="artifact-components">(.*?)</ul>', markup, re.S)])


def link_catalogue(source, lang, career, base):
    """Keep the existing details/modal intact and add a native link inside its result."""
    prefix = "../" if career else ""
    captured = {}

    def add_link(match):
        markup = re.sub(r'<div class="fact (?:case-sample|case-preview)">.*?</dd></div>', '', match[0], flags=re.S)
        markup = EXHIBIT.sub('', PERMALINK.sub('', VISUAL_SLOT.sub('', markup)))
        data = card_content(markup)
        key = data['id']
        if key in captured:
            raise ValueError(f"Duplicate case: {key}")
        captured[key] = data
        sample = sample_for_case(key, lang, "career" if career else "home")
        if sample:
            caption = "Worksheet" if lang == "en" else "Пример расчёта"
            slot = f'<div class="fact case-sample"><dt class="sr-only">{caption}</dt><dd>{sample}</dd></div>'
            markup, found = re.subn(r'</dl>(?=\s*</div>\s*</details>$)', lambda m: slot + m[0], markup)
            if found != 1:
                raise ValueError(f"Missing worksheet slot for {key}")
        if key == SPECIAL:
            if f'href="{prefix}{case_path(key)}"' not in markup:
                raise ValueError("Missing link to the full P&L case")
            return markup
        label = 'Открыть страницу проекта' if lang == 'ru' else 'Open case study'
        link = f'<p class="case-permalink"><a href="{prefix}{case_path(key)}">{label}</a></p>'
        exhibit = case_exhibit(key, lang)
        if exhibit:
            # Reuse the visual area at full width. Keep the result and its link concise.
            markup = PRIOR_VISUAL.sub('', markup, count=1)
            caption = 'Project exhibit' if lang == 'en' else 'Схема проекта'
            exhibit = f'<div class="fact fact--visual case-exhibit-slot"><dt class="sr-only">{caption}</dt><dd>{exhibit}</dd></div>'
        preview = hr_preview(key, lang, prefix=prefix)
        return re.sub(r'(<div class="fact fact--result">.*?<dd>.*?)(</dd></div>)',
                      lambda m: m[1] + link + m[2] + preview + exhibit, markup, count=1, flags=re.S)

    markup = CARDS.sub(add_link, RELATIONS.sub('', source))
    for key, data in captured.items():
        related = (PARENT[key],) if key in PARENT else PROGRAMMES.get(key, ())
        data['links'] = [(k, captured[k]['title'], captured[k]['lead']) for k in related]

    def connect(match):
        fragment = match[0]
        key = re.search(r'<details\b[^>]*\bid="([^"]+)"', fragment)[1]
        links = project_links(captured[key], lang)
        if not links:
            return fragment
        # The four STAR fields remain consecutive in the source.
        return re.sub(r'(<div class="fact fact--result">.*?</dd></div>)',
                      lambda m: m[1] + links, fragment, count=1, flags=re.S)

    markup = CARDS.sub(connect, markup)
    total = len(captured) - len(PARENT)
    markup = re.sub(r'((?:id="catalogueShowAll"|class="career-all-projects")[^>]*>(?:Все|All) )\d+',
                    lambda m: m[1] + str(total), markup)
    if not career:
        for field_name, key, label in [('areas', 'stream', 'stream-tab-count'),
                                       ('industries', 'industry', 'industry-count')]:
            def counter(match):
                projects = {PARENT.get(k, k) for k, item in captured.items() if match[2] in item[field_name]}
                return match[1] + str(len(projects))
            markup = re.sub(r'(data-' + key + r'="([^"]+)".*?class="' + label + r'">)\d+', counter, markup, flags=re.S)
    public_home = base + ("en/" if lang == "en" else "")
    def link_schema(match):
        graph = json.loads(match[2])
        for work in graph['@graph']:
            if work.get('@type') == 'Person' and work.get('@id') == base + '#person':
                work['url'] = public_home + 'career/'
            if work.get('@type') == 'ItemList' and not career and work['@id'].endswith('#project-list'):
                work['numberOfItems'] = total
                work['itemListElement'] = [
                    {'@type': 'ListItem', 'position': pos, 'item': {'@id': public_home + '#' + k}}
                    for pos, k in enumerate((k for k in captured if k not in PARENT), 1)]
            key = urlsplit(work.get('@id', '')).fragment
            if key in captured and work.get('@type') == 'CreativeWork':
                data = captured[key]
                describe_project(work, key, public_home)
                work.update(name=data['title'], description=data['result'], abstract=data['abstract'])
                work['url'] = public_home + case_path(key)
                work['mainEntityOfPage'] = {'@id': work['url'] + '#webpage'}
        return match[1] + json.dumps(graph, ensure_ascii=False, indent=2) + match[3]
    markup, count = SCHEMA.subn(link_schema, markup)
    if not captured or count != 1:
        raise ValueError("Missing public portfolio case catalogue or schema")
    return markup, captured


def case_consultation(lang):
    intro = ("Hello Konstantin,\n\nI’d like to discuss a similar project" if lang == "en"
             else "Константин, добрый день!\n\nХочу обсудить похожую задачу")
    return "https://t.me/kostya_younker?text=" + quote(intro + "\n\n", safe="")


def coaching_link(lang, slug=None):
    """The case page and the catalogue dialog share one secondary action."""
    text = "Case coaching" if lang == "en" else "Разбор с ментором"
    css = "case-coaching" if slug else "case-modal-contact"
    href = f"../../services/mentoring/?case={slug}" if slug else "services/mentoring/"
    return (f'<a class="{css}" data-draft="mentoring" data-event="service_open" '
            f'data-placement="case-mentoring" href="{href}">{text}</a>')


def case_contacts(lang, url, title):
    label = "Discuss on Telegram" if lang == "en" else "Обсудить в Telegram"
    role = "Discuss a role" if lang == "en" else "Предложить роль"
    draft = case_consultation(lang) + quote(f"{title}\n{url}", safe="")
    sampled = url.rstrip("/").split("/")[-1] in CASE_SHEETS
    intro = mail = ""
    if sampled:
        caption = "Discuss a project" if lang == "en" else "Обсудить проект"
        intro = f'<span id="project" tabindex="-1"><small>{caption}</small>{escape(title)}</span>'
        mail = case_email(lang, title, url).replace('class="service-button"', 'class="case-contact"')
    return ('<div class="case-contacts" id="project-options">' + intro +
            '<a class="case-contact" data-event="contact_click" data-channel="telegram" '
            f'data-placement="case" href="{draft}">'
            '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M20.9 3.9C18.6 4.8 5.7 9.8 2.5 11.2c-1.6.7-1.6 1.4-.3 1.8l4.7 1.5L18 7.6c.5-.3.8 0 .4.3l-9 8.1-.3 4.5q0 .7.7.1l2.5-2.5 5.1 3.7q1.5.9 1.9-.9l3-15.5q.4-2.2-1.4-1.5Z"/></svg>'
            f'{escape(label)}</a>' + mail +
            f'<a class="case-contact" data-event="career_open" data-placement="case-role" href="../../career/#contact">{role}</a></div>')


def decision_method(key, lang):
    """Show an illustrative test separately from the work and outcome on record."""
    en = lang == 'en'
    slug = case_path(key).split('/')[1]
    question, *steps = DECISIONS[slug][int(en)]
    labels = (("Drivers", "First priority", "Test plan", "Analysis", "Decision rule", "Next step") if en else
              ("Факторы", "Приоритет", "План проверки", "Анализ", "Критерий решения", "Следующий шаг"))
    if len(steps) != len(labels) or not question.endswith('?') or len(set(steps)) != len(steps):
        raise ValueError(f"Incomplete decision analysis for {key} {lang}")
    def copy(text):
        text = escape(text)
        if not en:
            text = re.sub(r'\b(в|во|к|ко|с|со|у|из|и|а|о|об|от|до|за|на|по|для|при|или|под|над|без|через|перед) (?=\S)', r'\1' + '\u00a0', text, flags=re.I)
        return text
    items = ''.join(f'<div><dt>{name}</dt><dd>{copy(step)}</dd></div>' for name, step in zip(labels, steps))
    intro = 'How I would test the decision' if en else 'Пример разбора решения'
    return (f'<section class="case-method" aria-labelledby="test-question"><div class="method-kicker">{intro}</div>'
            f'<h2 id="test-question">{copy(question)}</h2><dl>{items}</dl></section>')


def case_email(lang, subject, url):
    label = "Discuss by email" if lang == "en" else "Обсудить по почте"
    body = ("Hello Konstantin,\n\nI’d like to discuss a similar project" if lang == "en" else
            "Константин, добрый день!\n\nХочу обсудить похожую задачу")
    mail = "mailto:babadzhanyan.k.s@gmail.com?subject=" + quote(subject, safe="") + "&amp;body=" + quote(body + "\n" + url, safe="")
    return f'''<a class="service-button" href="{mail}" data-event="contact_click" data-channel="email" data-placement="case"><svg aria-hidden="true" focusable="false" class="action-symbol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2ZM3 6l9 7 9-7"/></svg>{label}</a>'''


def project_link(lang, name, url):
    if url.rstrip("/").split("/")[-1] in CASE_SHEETS:
        label = "Discuss a project" if lang == "en" else "Обсудить проект"
        return f'<a class="service-button" href="#project-options">{label}</a>'
    return case_email(lang, name, url)


def full_case_page(article, data, lang, url, script, service_name):
    """Keep the custom P&L article and its chart, with the same headline and outcome as the card."""
    home = url.removesuffix(case_path(data["id"]))
    work_id = home + "#" + data["id"]

    def update(match):
        graph = json.loads(match[2])
        for node in graph["@graph"]:
            node["description"] = data["result"]
            if node["@type"] == "WebPage":
                node["mainEntity"] = {"@id": work_id}
            elif node["@type"] == "Article":
                node["@id"] = work_id
                node.update(url=url, headline=data["title"], abstract=data["abstract"])
                describe_project(node, data["id"], home)
        return script + "\n" + match[1] + json.dumps(graph, ensure_ascii=False, indent=2) + match[3]

    article, count = re.subn(r'(?:<script defer src="(?:\.\./){2,3}assets/site\.js\?v=[0-9.]+"></script>\s*)?'
                             r'(<script type="application/ld\+json">)(\{.*?\})(</script>)',
                             update, article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L article schema")
    if article.count("assets/site.js") != 1:
        raise ValueError("Missing or duplicate P&L site script")
    for pattern, key, expected in (
        (r'(<h1>).*?(</h1>)', "title", 1),
        (r'(<p class="pnl-lead">).*?(</p>)', "result", 1),
        (r'(<meta (?:name="description"|property="og:description") content=")[^"]*(")', "result", 2),
    ):
        article, count = re.subn(pattern, lambda m: m[1] + escape(data[key]) + m[2], article, flags=re.S)
        if count != expected:
            raise ValueError(f"Unexpected P&L article field: {pattern}")
    pattern = r'(?:<section class="case-method".*?</section>\s*)?(<nav class="pnl-next")'
    article = SHEET_LINK.sub("", article)
    # Anchor the insertion to the navigation itself so a second build replaces the first.
    article, count = re.subn(pattern,
                             lambda m: sample_for_case(data["id"], lang, "article") + decision_method(data['id'], lang) + '\n' + m[1], article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L navigation")
    # The P&L article has its own navigation. Keep the case topic when opening a mentoring session.
    parent = f'<a class="service-parent pnl-topic" href="../../services/efficiency/">{escape(service_name)}</a>'
    article, count = re.subn(r'(<header class="pnl-intro">)(?:<p class="pnl-topic">[^<]*</p>|<a class="service-parent pnl-topic"[^>]*>[^<]*</a>)',
                             lambda m: m[1] + parent, article)
    if count != 1:
        raise ValueError("Missing or duplicate P&L service link")
    article, count = re.subn(r'(<nav class="pnl-next"[^>]*>)<a class="service-button"[^>]*>.*?</a>',
                             lambda m: m[1] + project_link(lang, data["title"], url), article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L contact button")
    slug = case_path(data["id"]).split("/")[1]
    link = f'href="../../#{data["id"]}"'
    if article.count(link) != 1:
        raise ValueError("Missing or duplicate P&L catalogue link")
    article = article.replace(f'<a {link}', f'<a data-catalogue-return {link}')
    article, count = re.subn(r'(<nav class="pnl-next"[^>]*>.*?)(?:<a class="case-coaching".*?</a>)?</nav>',
                             lambda m: m[1] + coaching_link(lang, slug) + "</nav>", article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L navigation")
    family = project_links(data, lang, page=True)
    article, count = re.subn(r'(<header class="pnl-intro">.*?</header>)(?:<section class="case-relations">.*?</section>)?',
                             lambda m: m[1] + family, article, count=1, flags=re.S)
    if count != 1:
        raise ValueError("Missing P&L page header")
    return article


def case_page(data, lang, base, services, author, shell, contacts):
    en = lang == "en"
    home = base + ("en/" if en else "")
    path = case_path(data['id'])
    url = home + path
    name, summary, question, action = (data[key] for key in ('title', 'result', 'task', 'action'))
    title = name + " | " + author
    labels = (("Client brief", "My role", "Client materials", "View in portfolio")
              if en else ("Задача заказчика", "Мой вклад", "Материалы для заказчика", "Посмотреть в портфолио"))
    area = data['areas'][0]
    service = escape(services[area][lang]['name'])
    service_url = f"../../services/{area}/"
    work_id = home + "#" + data['id']
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "inLanguage": lang,
         "isPartOf": {"@id": base + "#website"}, "mainEntity": {"@id": work_id}},
        {"@type": "CreativeWork", "@id": work_id, "url": url, "name": name, "description": summary,
         "abstract": data["abstract"],
         "inLanguage": lang, "mainEntityOfPage": {"@id": url + "#webpage"},
         "author": {"@type": "Person", "@id": base + "#person", "name": author, "url": home+"career/"}}]}
    describe_project(graph["@graph"][1], data["id"], home)
    story_labels = ("Context", "Mandate", "My contribution") if en else ("Ситуация", "Задача", "Мой вклад")
    narrative = "".join(f'<div class="case-phase"><dt>{label}</dt><dd>{escape(copy)}</dd></div>'
                        for label, copy in zip(story_labels, (data["situation"], question, action)))
    sections = [f'<dl class="case-story">{narrative}</dl>', sample_for_case(data["id"], lang, "article"), decision_method(data["id"], lang)]
    if data['id'] not in BRIEFS:
        listed = []
        used = set()
        prose = ' '.join((name, summary, question, action)).casefold()
        for material, components in data['artifacts']:
            details = []
            for item in components:
                key = item.casefold()
                if key not in used and key not in prose and key not in material.casefold():
                    details.append(item)
                    used.add(key)
            if details:
                listed.append(f'<li><strong>{escape(material)}</strong><span>{escape(", ".join(details))}</span></li>')
        if listed:
            sections.append(f'<details class="case-materials"><summary>{labels[2]}</summary><ul>{"".join(listed)}</ul></details>')
    body = f'''<article class="case-study">
<header><a class="service-parent" href="{service_url}">{service}</a><h1>{escape(name)}</h1><div class="case-outcome"><div class="case-outcome-label">{'Outcome' if en else 'Результат'}</div><p class="service-lead case-study-summary">{escape(summary)}</p>{contacts}</div></header>
{hr_preview(data['id'], lang, page=True)}{project_links(data, lang, page=True)}
{case_exhibit(data['id'], lang) or data['public_figure']}{"".join(sections)}
<div class="service-actions">{project_link(lang, name, url)}<a data-catalogue-return href="../../#{data['id']}">{labels[3]}</a>{coaching_link(lang, path.split('/')[1])}</div>
</article>'''
    return shell(lang, path, title, summary, graph, body, "article", area)



def sitemap_with_cases(xml, case_ids, base, extra_pages=()):
    ns, xhtml = "http://www.sitemaps.org/schemas/sitemap/0.9", "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", ns)
    ET.register_namespace("xhtml", xhtml)
    tree = ET.fromstring(xml)
    extras = {base + prefix + path for path in extra_pages for prefix in ("", "en/")}
    for entry in list(tree):
        address = entry.findtext(f"{{{ns}}}loc")
        if address in extras or (address and any(address.startswith(base + prefix) for prefix in ("cases/", "en/cases/", "files/CV_Babadzhanyan_"))):
            tree.remove(entry)
    pairs = [(path, "en/" + path) for path in extra_pages]
    pairs += [(case_path(key), "en/" + case_path(key)) for key in case_ids]
    pairs.append(("files/CV_Babadzhanyan_RU.pdf", "files/CV_Babadzhanyan_EN.pdf"))
    for ru, en in pairs:
        for path in (ru, en):
            entry = ET.SubElement(tree, f"{{{ns}}}url")
            ET.SubElement(entry, f"{{{ns}}}loc").text = base + path
            for code, peer in (("ru", ru), ("en", en), ("x-default", ru)):
                ET.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=code, href=base + peer)
    ET.indent(tree, space="  ")
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True).decode()+"\n"
