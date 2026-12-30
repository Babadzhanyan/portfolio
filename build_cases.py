"""Build standalone case studies from the reviewed public portfolio cards."""

import json
from pathlib import Path
import re
from html import escape, unescape
from case_exhibits import case_exhibit, DECISIONS, BRANCHES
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
            f'<img alt="" loading="lazy" decoding="async" width="1920" height="1470" src="{assets}overview-{lang}.png">'
            f'<span><small>{label}</small><strong>{title}</strong><b>{action}</b></span></a>')
    demo = "Open dashboard" if lang == "en" else "Открыть дашборд"
    link += (f'<div class="sample-links"><a class="hr-preview" data-event="sample_open" data-placement="case-hr-shifts" href="{prefix}blog/hr-analytics/index.html?dashboard=shifts&amp;from=shifts">'
             f'{demo}</a></div>')
    if page:
        return link
    caption = "Further reading" if lang == "en" else "Подробнее о проекте"
    return f'<div class="fact case-preview"><dt class="sr-only">{caption}</dt><dd>{link}</dd></div>'


def sample_gallery(lang):
    en = lang == "en"
    base = "../" if en else ""
    article = "blog/hr-analytics/index.html"

    def t(ru, english):
        return english if en else ru

    views = [
        ("shifts", "shifts", "Смены", "Shifts",
         "Где нужны 12 замен?", "Where are the 12 gaps in the roster?",
         "30 ноября на смену вышли 232 человека. Четверо работали в логистике сверх плана. Остальные 228 закрыли плановые позиции",
         "On 30 November, 232 people clocked in. Four filled extra positions in logistics, leaving 228 to cover scheduled positions",
         "228 из 240", "228 of 240",
         "Смена укомплектована на 95%. На линии А нужно пять замен, на Б – четыре, на В – три. Начальник смены подбирает людей по квалификации",
         "Coverage is 95%. Line A needs five replacements, B needs four and C needs three. The shift lead matches available staff to each role"),
        ("coverage", "overview", "Участки", "Teams",
         "Где проверить график в первую очередь?", "Which team needs a roster review first?",
         "В ноябре на одного сотрудника линии А пришлось 11,1 часа сверхурочной работы. В среднем по компании – 5,5 часа",
         "In November, overtime averaged 11.1 hours per person on line A. The company average was 5.5 hours",
         "10 месяцев", "10 months",
         "На линии А переработки выше среднего с февраля. Здесь стоит испытать новый график и сравнить часы переработки на тысячу изделий с соседними линиями",
         "Line A has been above average since February. Pilot a new roster here and track overtime per thousand units on adjacent lines too"),
        ("decision", "overtime", "Переработки", "Overtime",
         "Что стоит за ростом переработок?", "What drove the rise in overtime?",
         "В ноябре сотрудники отработали сверхурочно 5 280 часов против 4 560 годом ранее. На производстве прибавилось 1 320 часов, в сервисе ещё 360",
         "November overtime rose to 5,280 hours from 4,560 a year earlier. Production added 1,320 hours and service teams added 360",
         "+720 часов", "+720 hours",
         "Логистика и управление сократили переработки на 960 часов. Проверить график на производстве и повторить сравнение при том же объёме выпуска",
         "Logistics and administration cut 960 hours. Review production schedules and compare hours again at the same output volume"),
    ]
    switches, panels = [], []
    for i, (key, page, ru, eng, q, question, why, reason, n, number, act, action) in enumerate(views):
        href = f"{article}?dashboard={page}&amp;from=home-{key}"
        if key == "coverage":
            href += "&amp;team=0"
        title = t(q, question)
        switches.append(f'<input type="radio" name="hr-scenario" id="show-{key}" aria-controls="scene-{key}"'
                        f'{" checked" if not i else ""}><label for="show-{key}">{t(ru, eng)}</label>')
        panels.append(
            f'<div id="scene-{key}" class="hr-scene">'
            f'<h4>{title}</h4>'
            f'<a class="hr-screen" href="{href}" data-event="sample_open" data-placement="home-hr-{key}-preview" tabindex="-1" aria-hidden="true">'
            f'<img src="{base}assets/hr-case/{key}-{lang}.png?v={VERSION}" alt="" loading="lazy" decoding="async"></a>'
            f'<div class="hr-reason">{t(why, reason)}</div>'
            f'<div class="hr-answer"><strong>{t(n, number)}</strong>{t(act, action)}</div>'
            f'<div class="example-links"><a class="primary" href="{href}" data-event="sample_open" data-placement="home-hr-{key}">{t("Открыть дашборд", "Open dashboard")}</a>'
            f'<a href="{article}#screens" data-event="service_open" data-placement="home-hr-{key}-story">{t("Как я его разработал", "How I built it")}</a></div></div>')

    examples = [
        ("margin", "Производство", "Production",
         "Какой заказ поставить на упаковку?", "Which order gets the packing line?",
         "За два часа упаковки разделка даёт 24 тыс. рублей маржи, другой заказ – 30 тыс. При полной загрузке линии выбираем заказ с большей маржой за час",
         "Two hours of packing time yield RUB 24,000 in contribution from poultry cuts or RUB 30,000 from another order. At full capacity, give the line to the order with the higher contribution per hour",
         "Моя команда выделила четыре направления роста маржи. Для первого пилота мы предложили сменить упаковку",
         "My team identified four ways to improve margins and proposed a packaging change for the first pilot"),
        ("deal", "Сделка", "Acquisition",
         "Какой платёж выдержит завод?", "How much debt can the plant service?",
         "При денежном потоке 12 млн рублей за квартал и коэффициенте покрытия 1,5 лимит платежа составляет 8 млн рублей. Из запланированных 10 млн рублей стоит перенести 2 млн рублей",
         "Quarterly cash flow of RUB 12m and a coverage ratio of 1.5 cap debt service at RUB 8m. Defer RUB 2m of the planned RUB 10m payment",
         "Инвестиционный и кредитный комитеты одобрили обоснование покупки молочного бизнеса стоимостью около $16 млн",
         "The investment and credit committees approved the acquisition case for a dairy business valued at about $16m"),
        ("steel", "Металлургия", "Steel",
         "Когда пересмотреть годовой план?", "When should the mill revise its annual target?",
         "Рост с 20 до 21 плавки даёт ещё 50 тонн в сутки. Включать 16 тыс. тонн в годовой план стоит, когда все смены смогут держать этот темп 320 суток в рамках бюджета",
         "Moving from 20 to 21 heats adds 50 tonnes a day. Plan for 16,000 extra tonnes a year once all shifts can sustain this pace for 320 days within budget",
         "Команда увеличила годовой темп выпуска стали на 100 тыс. тонн, или 10%",
         "The team increased annualised steel output by 100,000 tonnes, or 10%"),
        ("growth", "Подписки", "Subscriptions",
         "Как дата запуска влияет на план продаж?", "How does the launch date affect the sales target?",
         "Для 6 млн рублей выручки при цене 5 тыс. рублей в месяц нужны 100 подписок с января, 200 с июля или 400 с октября. План продаж зависит от числа оплаченных месяцев",
         "At RUB 5,000 per month, RUB 6m in revenue takes 100 subscriptions starting in January, 200 in July or 400 in October. Base sales targets on paid months",
         "Акционеры утвердили стратегию с целью увеличить выручку с $24 млн до $120 млн к 2030 году",
         "Shareholders approved a strategy targeting revenue growth from $24m to $120m by 2030"),
        ("ai", "ИИ в закупках", "AI in procurement",
         "Когда запускать ИИ для заполнения карточек?", "When are AI-generated product records ready to use?",
         "В 200 полях число правок снизилось с 24 до 8. Один артикул указывал на другой товар. Условие запуска после повторной проверки – 40 верных артикулов и до 10 правок",
         "Corrections fell from 24 to 8 per 200 fields. One product code pointed to the wrong item. Retest before rollout and require 40 correct codes and at most 10 edits",
         "Команда запустила внутренний чат и инструмент для закупок. Закупщики проверяют карточки на своих примерах",
         "The team launched an internal chat and a procurement tool. Buyers check drafts against their own examples"),
        ("portfolio", "Цифровизация", "Digital portfolio",
         "Что запустить первым при одной команде?", "Which project should a shared team start first?",
         "За полгода старт с отчётности даёт 570 тыс. рублей экономии, с закупок – 540 тыс. рублей. Закупки выйдут вперёд при экономии свыше 120 тыс. рублей в месяц",
         "Starting with reporting saves RUB 570,000 over six months versus RUB 540,000 for procurement. Prioritise procurement if monthly savings exceed RUB 120,000",
         "Руководство получило проект ИТ-стратегии на 2027–2029 годы и модель сравнения инициатив по ожидаемому эффекту",
         "Management received a draft IT strategy for 2027–2029 and a model to rank initiatives by expected impact"),
        ("sales", "Продажи", "Sales",
         "Где проще вернуть выручку?", "Which accounts offer the best chance to recover sales?",
         "За одно и то же время можно вернуть 320 тыс. рублей от новых клиентов или 300 тыс. от действующих. Расчёт опирается на 80% от 400 тыс. рублей и 50% от 600 тыс.",
         "For the same effort, start with new accounts. Recovering 80% of RUB 400,000 yields RUB 320,000. Existing accounts offer RUB 300,000 at a 50% recovery rate on RUB 600,000",
         "Подразделение увеличило годовые продажи медийной рекламы на $2,8 млн",
         "The business unit increased annual display advertising sales by $2.8m"),
        ("team", "Численность", "Staffing",
         "Сколько людей добавить на пике?", "How much cover does the team need at peak demand?",
         "На 1 080 заявок нужно 540 часов при ресурсе 480 часов. На месяц хватит половины ставки. При стабильных 1 200 заявках потребуется полная ставка",
         "A peak of 1,080 requests takes 540 hours against 480 available. Add half a role for the month. At a sustained 1,200 requests, add a full role",
         "Модели для семи функций показали потенциал сокращения численности на 10–30%",
         "Workforce models for seven functions identified a potential 10–30% reduction in staffing requirements"),
    ]
    assert {row[0] for row in examples} == set(SHEETS)
    rows = []
    for key, ru, eng, q, question, demo, calc, result, outcome in examples:
        sample = SHEETS[key][lang]
        url = sample['url'].split('/portfolio/')[-1].removeprefix('en/')
        path = f'{base}files/examples/{key}-{lang}'
        rows.append(
            f'<details class="example-row" id="example-{key}"><summary><span>{t(ru, eng)}</span>{t(q, question)}</summary>'
            f'<div class="example-body"><img width="900" height="1612" loading="lazy" src="{path}.png?v={VERSION}" alt="">'
            f'<div><small>{t("Условный расчёт", "Illustrative figures")}</small>'
            f'<strong>{escape(sample["title"])}</strong>{t(demo, calc)}'
            f'<div class="example-links"><a class="primary" href="{path}.pdf?v={VERSION}" data-placement="home-{key}" data-event="sample_open">'
            f'{t("Открыть расчёт", "View calculation")} <span>PDF</span></a></div></div>'
            f'<div><small>{t("Результат проекта", "Project outcome")}</small>{t(result, outcome)}'
            f'<div class="example-links"><a href="{url}" data-event="service_open" data-placement="gallery-{key}-case">'
            f'{t("Разбор проекта", "Case study")}</a></div></div>'
            f'{sheet_actions(key, lang, "gallery")}</div></details>')
    return (
        f'<div class="client-examples"><div class="example-meta"><h3>{t("HR-дашборд в Apache Superset", "HR dashboard in Apache Superset")}</h3>'
        f'<span>{t("Демоданные за ноябрь 2024 года", "Sample data for November 2024")}</span></div>'
        f'<fieldset><legend class="sr-only">{t("Выберите раздел дашборда", "Select a dashboard view")}</legend>'
        f'{"".join(switches)}{"".join(panels)}</fieldset>'
        f'<div class="hr-delivery">{t("В проекте кадровая служба получила пять разделов отчётности и две рабочие книги. В демо можно менять фильтры, раскрывать строки и выгружать данные", "The HR team received five reporting sections and two workbooks. Try the filters, drill down into individual rows or export the sample data")}</div>'
        f'<div class="example-meta"><h3>{t("Модели и расчёты", "Models and calculations")}</h3>'
        f'<a href="{base}files/examples/examples-{lang}.pdf?v={VERSION}" data-event="sample_open" data-placement="home-book">'
        f'{t("Все 8 примеров в PDF", "All 8 examples in one PDF")}</a></div>'
        f'{"".join(rows)}</div>')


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
        label = 'Открыть разбор' if lang == 'ru' else 'Explore the case'
        question = DECISIONS[case_path(key).split('/')[1]][int(lang == "en")][0]
        link = f'<p class="case-permalink"><a href="{prefix}{case_path(key)}" data-question="{escape(question)}">{label}</a></p>'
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


def project_intro(lang):
    return ("Hi Konstantin,\n\nI’d like to discuss a similar project. What would you need to estimate the scope and timeline?"
            if lang == "en" else "Константин, добрый день!\n\nХочу обсудить похожий проект. Что подготовить для оценки объёма работ и сроков?")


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
    draft = "https://t.me/kostya_younker?text=" + quote(f"{project_intro(lang)}\n\n{title}\n{url}", safe="")
    sampled = url.rstrip("/").split("/")[-1] in CASE_SHEETS
    intro = ""
    if sampled:
        caption = "Discuss a project" if lang == "en" else "Обсудить проект"
        intro = f'<span id="project" tabindex="-1"><small>{caption}</small>{escape(title)}</span>'
    mail = case_email(lang, title, url)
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
    if len(steps) != 6 or not question.endswith("?") or len(set(steps)) != len(steps):
        raise ValueError(f"Incomplete decision analysis for {key} {lang}")
    def copy(text):
        text = escape(text)
        if not en:
            text = re.sub(r'\b(в|во|к|ко|с|со|у|из|и|а|о|об|от|до|за|на|по|для|при|или|под|над|без|через|перед) (?=\S)', r'\1' + '\u00a0', text, flags=re.I)
        return text
    # Each pair links one part of the decision to its test or next action.
    headings = BRANCHES[slug][int(en)]
    followups = ("Where to start", "How to test it", "Next step") if en else ("С чего начать", "Как проверить", "Следующий шаг")
    branches = []
    for i, (name, followup) in enumerate(zip(headings, followups)):
        branches.append(
            f'<dl><div><dt>{copy(name)}</dt><dd>{copy(steps[2*i])}</dd></div>'
            f'<div><dt>{followup}</dt><dd>{copy(steps[2*i+1])}</dd></div></dl>')
    intro = 'Illustrative decision tree' if en else 'Пример разбора решения'
    return ('<section class="case-method" id="test-question" tabindex="-1" aria-labelledby="decision-title">'
            f'<div class="decision-root"><div class="method-kicker">{intro}</div>'
            f'<h2 id="decision-title">{copy(question)}</h2></div>'
            f'<div class="decision-tree">{"".join(branches)}</div></section>')


def case_email(lang, subject, url):
    label = "Discuss by email" if lang == "en" else "Обсудить по почте"
    body = f"{project_intro(lang)}\n\n{subject}\n{url}".replace("\n", "\r\n")
    mail = "mailto:babadzhanyan.k.s@gmail.com?subject=" + quote(subject, safe="") + "&amp;body=" + quote(body, safe="")
    return f'''<a class="case-contact" href="{mail}" data-event="contact_click" data-channel="email" data-placement="case"><svg aria-hidden="true" focusable="false" class="action-symbol" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2ZM3 6l9 7 9-7"/></svg>{label}</a>'''


def project_link(lang):
    label = "Discuss a project" if lang == "en" else "Обсудить проект"
    return f'<a class="service-button" href="#project-options">{label}</a>'


def study_heading(data, lang, service, area):
    en = lang == "en"
    explore = "Decision tree" if en else "Схема решения"
    return f'''<header class="study-heading"><div><a class="service-parent" href="../../services/{area}/">{escape(service)}</a>
<h1>{escape(data["title"])}</h1></div>
<div class="case-outcome"><div class="case-outcome-label">{'Outcome' if en else 'Результат'}</div><p class="service-lead case-study-summary">{escape(data["result"])}</p></div>
<div class="study-jumps">{project_link(lang)}<a href="#test-question">{explore}</a></div></header>'''


def study_contact(lang, contacts):
    title = "Discuss a similar project" if lang == "en" else "Обсудить похожую задачу"
    return f'<div class="study-conversation"><h2>{title}</h2>{contacts}</div>'


def full_case_page(article, data, lang, url, script, service_name, contacts):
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
    article, count = re.subn(r'(<meta (?:name="description"|property="og:description") content=")[^"]*(")',
                             lambda m: m[1] + escape(data['result']) + m[2], article)
    if count != 2:
        raise ValueError("Missing or duplicate P&L descriptions")

    # Keep the authored comparison, waterfall and notes intact between the shared blocks.
    intro = r'<header class="(?:pnl-intro|study-heading)">.*?</header>(?:<section class="case-relations">.*?</section>)?'
    article, count = re.subn(intro, lambda m: study_heading(data, lang, service_name, "efficiency"), article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L introduction")
    article = SHEET_LINK.sub("", article)
    end = (r'(?:<section class="case-method".*?</section>\s*)?'
           r'(?:<div class="study-conversation">.*?</div></div>\s*)?'
           r'(?:<section class="case-relations">.*?</section>\s*)?'
           r'(<nav class="pnl-next"[^>]*>)(?:<a class="service-button"[^>]*>.*?</a>)?')
    tail = (sample_for_case(data["id"], lang, "article") + decision_method(data["id"], lang)
            + study_contact(lang, contacts) + project_links(data, lang, page=True))
    article, count = re.subn(end, lambda m: tail + '\n' + m[1], article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L navigation")
    slug = case_path(data["id"]).split("/")[1]
    link = f'href="../../#{data["id"]}"'
    if article.count(link) != 1:
        raise ValueError("Missing or duplicate P&L catalogue link")
    article = article.replace(f'<a {link}', f'<a data-catalogue-return {link}')
    article, count = re.subn(r'(<nav class="pnl-next"[^>]*>.*?)(?:<a class="case-coaching".*?</a>)?</nav>',
                             lambda m: m[1] + coaching_link(lang, slug) + "</nav>", article, flags=re.S)
    if count != 1:
        raise ValueError("Missing or duplicate P&L navigation")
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
{study_heading(data, lang, services[area][lang]['name'], area)}
{hr_preview(data['id'], lang, page=True)}
{case_exhibit(data['id'], lang) or data['public_figure']}{"".join(sections)}
{study_contact(lang, contacts)}
{project_links(data, lang, page=True)}
<div class="service-actions"><a data-catalogue-return href="../../#{data['id']}">{labels[3]}</a>{coaching_link(lang, path.split('/')[1])}</div>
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
