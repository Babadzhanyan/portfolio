"""Build standalone case studies from the reviewed public portfolio cards."""

import json
import re
from html import escape, unescape
from case_exhibits import case_exhibit
from urllib.parse import urlsplit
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
    "case-glonass-international": {
        "ru": ("Выход ГЛОНАСС на международные рынки", "Компания получила коммерческие предложения для Индии и стран Африки",
               "", "Отвечал за проработку возможностей развития бизнеса и подготовил предложение для каждого рынка"),
        "en": ("International business development at GLONASS", "The company received commercial proposals for India and African markets",
               "", "I assessed the growth opportunities and prepared a proposal for each market")},
    "case-coal-fleet-efficiency": {
        "ru": ("Использование автопарка угольных предприятий", "Проектная команда получила оценку использования машин для стратегической сессии",
               "Какую загрузку обеспечивает действующий парк техники?", "В роли бизнес-аналитика-стажёра McKinsey провёл операционную диагностику и подготовил материалы для обсуждения"),
        "en": ("Fleet utilisation at a coal business", "The project team received a fleet assessment for its strategy workshop",
               "How intensively was the business using its existing vehicles?", "As a business analyst intern at McKinsey, I carried out the operational review and prepared the workshop materials")},
    "case-boutique-competitive-research": {
        "ru": ("Позиционирование консалтингового бутика", "Команда получила сравнение конкурентов для выбора своей позиции на рынке",
               "", "Изучил конкурентное окружение и подготовил аналитические материалы для разработки стратегии"),
        "en": ("Market positioning for a consulting boutique", "The team received a competitor comparison to guide its market positioning",
               "", "I researched competing firms and prepared the analysis for the boutique’s strategy work")},
    "case-warehouse-sublease-model": {
        "ru": ("Экономика складской субаренды", "Команда может сравнивать варианты субаренды при разных исходных условиях",
               "", "Самостоятельно построил финансовую модель с изменяемыми параметрами"),
        "en": ("Warehouse sublease economics", "The team can compare sublease options under different assumptions",
               "", "I built a financial model with adjustable inputs")},
    "case-bakery-distributor-bi": {
        "ru": ("Управленческая отчётность дистрибьютора хлебобулочной продукции", "Руководство получило обзор продаж и ключевых показателей дистрибуции для регулярного разбора результатов",
               "", "Самостоятельно разработал отчётность в Power BI"),
        "en": ("Management reporting for a bakery distributor", "Managers can review sales and distribution performance through a single set of reports",
               "", "I designed and built the reporting in Power BI")},
    "case-mos-product-funnel": {
        "ru": ("Пользовательская воронка сервиса mos.ru", "Команда может разбирать путь пользователей по этапам и сопоставлять его с маркетинговыми показателями сервиса",
               "", "Построил продуктовую воронку и подготовил инструмент маркетинговой аналитики"),
        "en": ("The user funnel for a mos.ru service", "The team can follow users through the service and review each stage alongside its marketing metrics",
               "", "I built the product funnel and marketing analytics tool")},
    "case-bank-lean-construction": {
        "ru": ("Бережливое строительство в банке", "Строительное подразделение получило финансовое обоснование для решения о внедрении бережливых методов",
               "", "Рассчитал потенциальный экономический эффект для строительной функции"),
        "en": ("Lean construction at a bank", "The construction team received a financial assessment to inform its decision on adopting lean methods",
               "", "I calculated the potential economic impact on the construction function")},
    "case-defi-fundraising": {
        "ru": ("Инвестиции в американский блокчейн-проект", "Привлёк 500 тыс. долларов на развитие проекта децентрализованных финансов в США", "", ""),
        "en": ("Fundraising for a US decentralised finance project", "I raised $500,000 in investment capital to fund the project’s development", "", "")},
}



SHORT_STAR = {
    'case-coal-fleet-efficiency': {'ru': ('Угольные предприятия готовились к стратегической сессии', 'Оценить загрузку действующего автопарка'), 'en': ('The coal business was preparing for a strategy workshop', 'Assess utilisation across the existing fleet')},
    'case-boutique-competitive-research': {'ru': ('Консалтинговый бутик разрабатывал стратегию', 'Определить своё место среди конкурентов'), 'en': ('A consulting boutique was developing its strategy', 'Establish its position relative to competing firms')},
    'case-glonass-international': {'ru': ('ГЛОНАСС оценивал возможности за рубежом', 'Сформировать предложение для каждого рынка'), 'en': ('GLONASS was exploring international expansion', 'Define a commercial offer for each market')},
    'case-warehouse-sublease-model': {'ru': ('Команда оценивала проект складской субаренды', 'Проверить, как условия проекта влияют на его экономику'), 'en': ('The team was assessing a warehouse sublease', 'Test how changes in the terms would affect the economics')},
    'case-bakery-distributor-bi': {'ru': ('Дистрибьютор пересматривал управленческую отчётность', 'Дать руководителям единый обзор продаж и показателей дистрибуции'), 'en': ('A bakery distributor was reviewing its management reporting', 'Give managers one view of sales and distribution performance')},
    'case-mos-product-funnel': {'ru': ('Команда развивала цифровой сервис mos.ru', 'Понять, как пользователи проходят этапы сервиса'), 'en': ('The team was developing a public service on mos.ru', 'Show how users progress through the service')},
    'case-bank-lean-construction': {'ru': ('Банк выбирал подход к организации строительства', 'Оценить экономику внедрения бережливых методов'), 'en': ('A bank was reviewing its approach to construction', 'Estimate the financial case for adopting lean methods')},
    'case-defi-fundraising': {'ru': ('Американский проект в сфере децентрализованных финансов готовился к развитию', 'Обеспечить проект внешним капиталом'), 'en': ('A US decentralised finance project was preparing for growth', 'Secure external funding for development')},
}


def case_path(key):
    if not re.fullmatch(r'case-[a-z0-9]+(?:-[a-z0-9]+)*', key):
        raise ValueError(f"Invalid public case ID: {key}")
    return "cases/" + SLUGS.get(key, key.removeprefix("case-")) + "/"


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
    return dict(fields, public_figure=previous_figure[1] if previous_figure else '', id=key, title=field(r'<strong class="case-title">(.*?)</strong>', markup),
                lead=field(r'<span class="case-context">(.*?)</span>', markup),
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
        markup = EXHIBIT.sub('', PERMALINK.sub('', VISUAL_SLOT.sub('', match[0])))
        data = card_content(markup)
        key = data['id']
        if key in captured:
            raise ValueError(f"Duplicate case: {key}")
        captured[key] = data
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
        return re.sub(r'(<div class="fact fact--result">.*?<dd>.*?)(</dd></div>)',
                      lambda m: m[1] + link + m[2] + exhibit, markup, count=1, flags=re.S)

    markup = CARDS.sub(add_link, source)
    public_home = base + ("en/" if lang == "en" else "")
    def link_schema(match):
        graph = json.loads(match[2])
        for work in graph['@graph']:
            key = urlsplit(work.get('@id', '')).fragment
            if key in captured and work.get('@type') == 'CreativeWork':
                work['url'] = public_home + case_path(key)
                work['mainEntityOfPage'] = {'@id': work['url'] + '#webpage'}
        return match[1] + json.dumps(graph, ensure_ascii=False, indent=2) + match[3]
    markup, count = SCHEMA.subn(link_schema, markup)
    if not captured or count != 1:
        raise ValueError("Missing public portfolio case catalogue or schema")
    return markup, captured


def case_page(data, lang, base, services, author, shell):
    en = lang == "en"
    home = base + ("en/" if en else "")
    path = case_path(data['id'])
    url = home + path
    name, summary, question, action = BRIEFS.get(data['id'], {}).get(
        lang, (data['title'], data['result'], data['task'], data['action']))
    if data['id'] == 'case-apparel-sell-side':
        name, summary, question = (("Sale of an apparel brand", "A strategic buyer acquired the business, valued at about $2 million",
                                    "The owner needed a buyer and advice on the price and terms of the sale")
                                   if en else ("Продажа бренда одежды", "Стратегический инвестор приобрёл бизнес стоимостью около 2 млн долларов",
                                               "Собственнику требовался покупатель и сопровождение переговоров о цене и условиях сделки"))
    if data['id'] == 'case-yandex-client-development':
        name, question, action = (("Client development at Yandex Advertising", "Identify growth opportunities for existing advertisers",
                                   "I led sales sprints in which managers reviewed each client’s business and prepared commercial proposals") if en else
                                  ("Развитие клиентского бизнеса в Яндекс Рекламе", "Найти возможности роста у действующих рекламодателей",
                                   "Вёл спринты с менеджерами: разбирали бизнес клиента и готовили коммерческие предложения"))
        summary = ("Programme clients finished 15 percentage points ahead of the comparison group on sales plan attainment" if en
                   else "Клиенты программы опередили группу сравнения на 15 процентных пунктов по выполнению плана продаж")
    if data['id'] == 'case-b2b-saas':
        summary = ("Shareholders approved a five-year strategy to shift to an AI-based product" if en
                   else "Акционеры утвердили пятилетнюю стратегию перехода к продукту на основе ИИ")
    title = name + " | " + author
    labels = (("Client brief", "My role", "Client materials", "Discuss a similar project", "View in portfolio")
              if en else ("Задача заказчика", "Мой вклад", "Материалы для заказчика", "Обсудить похожую задачу", "Посмотреть в портфолио"))
    area = data['areas'][0]
    service = escape(services[area][lang]['name'])
    service_url = f"../../services/{area}/"
    work_id = home + "#" + data['id']
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "inLanguage": lang,
         "isPartOf": {"@id": base + "#website"}, "mainEntity": {"@id": work_id}},
        {"@type": "CreativeWork", "@id": work_id, "url": url, "name": name, "description": summary,
         "inLanguage": lang, "mainEntityOfPage": {"@id": url + "#webpage"},
         "author": {"@type": "Person", "@id": base + "#person", "name": author, "url": home+"career/"}}]}
    context, task, role = data['situation'], question or data['task'], action or data['action']
    # Concise cases need distinct context and mandate even when the old card restated its title.
    if data['id'] in SHORT_STAR:
        context, task = SHORT_STAR[data['id']][lang]
    if data['id'] == 'case-defi-fundraising':
        role = "I led the fundraising" if en else "Отвечал за привлечение инвестиций"
    story_labels = ("Context", "Mandate", "My contribution") if en else ("Ситуация", "Задача", "Мой вклад")
    narrative = "".join(f'<div class="case-phase"><dt>{label}</dt><dd>{escape(copy)}</dd></div>'
                        for label, copy in zip(story_labels, (context, task, role)))
    sections = [f'<dl class="case-story">{narrative}</dl>']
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
<header><a class="service-parent" href="{service_url}">{service}</a><h1>{escape(name)}</h1><div class="case-outcome"><div class="case-outcome-label">{'Outcome' if en else 'Результат'}</div><p class="service-lead case-study-summary">{escape(summary)}</p></div></header>
{case_exhibit(data['id'], lang) or data['public_figure']}{"".join(sections)}
<div class="service-actions"><a class="service-button" href="{service_url}#contact">{labels[3]}</a><a href="../../#{data['id']}">{labels[4]}</a></div>
</article>'''
    return shell(lang, path, title, summary, graph, body, "article", area)



def sitemap_with_cases(xml, case_ids, base):
    ns, xhtml = "http://www.sitemaps.org/schemas/sitemap/0.9", "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", ns)
    ET.register_namespace("xhtml", xhtml)
    tree = ET.fromstring(xml)
    for entry in list(tree):
        address = entry.findtext(f"{{{ns}}}loc")
        if address and any(address.startswith(base + prefix) for prefix in ("cases/", "en/cases/", "files/CV_Babadzhanyan_")):
            tree.remove(entry)
    pairs = [(case_path(key), "en/" + case_path(key)) for key in case_ids]
    pairs.append(("files/CV_Babadzhanyan_RU.pdf", "files/CV_Babadzhanyan_EN.pdf"))
    for ru, en in pairs:
        for path in (ru, en):
            entry = ET.SubElement(tree, f"{{{ns}}}url")
            ET.SubElement(entry, f"{{{ns}}}loc").text = base + path
            for code, peer in (("ru", ru), ("en", en), ("x-default", ru)):
                ET.SubElement(entry, f"{{{xhtml}}}link", rel="alternate", hreflang=code, href=base + peer)
    ET.indent(tree, space="  ")
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True).decode()+"\n"
