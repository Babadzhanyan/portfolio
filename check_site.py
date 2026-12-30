#!/usr/bin/env python3
"""Проверка сайта перед публикацией: самостоятельная структура языковых версий и правила стиля.

Запуск: python3 check_site.py
Ноль на выходе подтверждает готовность проверки. Строка «Дефект» указывает требуемую правку.
"""
import json
import re
import sys
import subprocess
from collections import Counter
from html.parser import HTMLParser
from functools import lru_cache
from build_cases import SHEETS, CARDS, EXHIBIT, SPECIAL, case_path, PARENT, PROGRAMMES
from case_exhibits import PATHWAYS
from nbsp import self_check as check_typography
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, quote, unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).parent
PAGES = ["index.html", "en/index.html", "career/index.html", "en/career/index.html",
         "blog/index.html", "blog/proverka-prognoza-prodavtsa/index.html", "404.html",
         "blog/hr-analytics/index.html", "en/blog/hr-analytics/index.html"]
FORBIDDEN = {"—": "длинное тире", "·": "средняя точка", "•": "маркер"}
STREAMS = ("deals", "strategy", "transformation", "efficiency")
INDUSTRIES = {"manufacturing", "consumer", "finance", "telecom", "transport",
              "realestate", "media", "technology", "public", "professional"}
CASE_IDS = {
    "case-fmcg-buy-side", "case-apparel-sell-side", "case-consumer-buy-side",
    "case-hotel-valuation", "case-glonass-strategy", "case-b2b-saas",
    "case-video-streaming-product-strategy", "case-agri-market-model",
    "case-middle-east-sustainability", "case-regional-transport-strategy",
    "case-taxi-launch-model", "case-yandex-sales", "case-steel-transformation",
    "case-telecom-analyst-training", "case-glonass-incentives",
    "case-developer-workforce", "case-uzbek-bank-kpi", "case-kazakhstan-media-bi",
    "case-rocket-it-strategy", "case-rocket-data", "case-rocket-margin",
    "case-rocket-vet-forms", "case-rocket-ai-1c", "case-rocket-online",
    "case-glonass-office", "case-glonass-satellite", "case-glonass-uav",
    "case-glonass-logistics", "case-glonass-international",
    "case-yandex-client-portfolios", "case-yandex-sales-efficiency",
    "case-yandex-client-development", "case-qsr-customer-experience",
    "case-coal-fleet-efficiency", "case-pulp-hse-workforce",
    "case-bank-lean-construction", "case-development-financial-model",
    "case-warehouse-sublease-model", "case-bakery-distributor-bi",
    "case-mos-product-funnel", "case-defi-fundraising",
    "case-boutique-competitive-research", "case-ai-recruitment",
    "case-it-pricing-benchmark", "case-nationwide-price-monitoring",
}
ALIASES = {
    "case-rocket-infra": "case-rocket-data",
    "case-rocket-finance-bi": "case-rocket-margin",
    "case-speech-analytics": "case-b2b-saas",
    "case-rocket-pmo": "case-rocket-it-strategy",
    "case-rocket-it-effectiveness": "case-rocket-it-strategy",
    "case-rocket-procurement-bi": "case-rocket-data",
    "case-rocket-sales-bi": "case-rocket-data",
    "case-rocket-hr-bi": "case-rocket-data",
    "case-rocket-migration-register": "case-rocket-data",
    "case-rocket-planning": "case-rocket-margin",
    "case-rocket-yield": "case-rocket-margin",
    "case-rocket-slaughter-report": "case-rocket-margin",
    "case-rocket-semifinished": "case-rocket-margin",
    "case-rocket-workforce-proposal": "case-rocket-margin",
    "case-rocket-vision-proposal": "case-rocket-margin",
    "case-rocket-vet-analytics": "case-rocket-vet-forms",
    "case-rocket-1c-advisory": "case-rocket-ai-1c",
    "case-rocket-legal-ai": "case-rocket-ai-1c",
    "case-rocket-pricing": "case-nationwide-price-monitoring",
}
CAREER_HIGHLIGHTS = {
    "case-glonass-office", "case-apparel-sell-side",
    "case-rocket-it-strategy", "case-rocket-ai-1c",
}
CAREER_STAGE_CASES = {
    "experience-independent": {"case-apparel-sell-side", "case-fmcg-buy-side", "case-developer-workforce"},
    "experience-glonass": {"case-glonass-strategy", "case-glonass-incentives"},
    "experience-yandex": {"case-yandex-client-portfolios"},
    "experience-yakov": {"case-agri-market-model"},
    "experience-mckinsey": {"case-uzbek-bank-kpi", "case-middle-east-sustainability"},
    "experience-early": {"case-development-financial-model", "case-telecom-analyst-training", "case-taxi-launch-model"},
}
HOME_SECTIONS = {"about", "services", "field", "how", "faq", "contact"}

defects = []


def note(msg):
    defects.append(msg)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class Element:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children, self.parts = [], []

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()

    def descendants(self):
        for child in self.children:
            yield child
            yield from child.descendants()

    def text(self):
        return " ".join(self.parts + [child.text() for child in self.children]).strip().replace("\u00a0", " ")

    def within(self, parent):
        node = self.parent
        while node:
            if node is parent:
                return True
            node = node.parent
        return False

    def ancestor(self, tag):
        node = self.parent
        while node and node.tag != tag:
            node = node.parent
        return node


class Document(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Element("document", [])
        self.stack = [self.root]
        self.feed(html)
        self.elements = list(self.root.descendants())
        self.ids = {node.attrs["id"]: node for node in self.elements if "id" in node.attrs}

    def handle_starttag(self, tag, attrs):
        node = Element(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].parts.append(data)

    def classes(self, name):
        return [node for node in self.elements if node.has_class(name)]


def require_ids(page, doc, required):
    missing = sorted(required - set(doc.ids))
    if missing:
        note(f"Дефект {page}: требуются идентификаторы {missing}")


def check_section_headings(page, doc):
    for heading in doc.elements:
        if heading.tag != "h2":
            continue
        if heading.has_class("numbered-heading") or any(
            node.has_class("section-number") or
            (node.attrs.get("aria-hidden") == "true" and node.text().strip().isdigit())
            for node in heading.descendants()
        ):
            note(f"Дефект {page}: декоративный номер раздела в заголовке {heading.text()}")


def named(node, doc):
    if node.attrs.get("aria-label", "").strip() or node.text():
        return True
    return any(doc.ids.get(ref) and doc.ids[ref].text()
               for ref in node.attrs.get("aria-labelledby", "").split())


def check_cases(page, doc):
    cards = doc.classes("case-card")
    found = {card.attrs.get("id") for card in cards}
    if len(cards) != len(CASE_IDS) or found != CASE_IDS:
        note(f"Дефект {page}: каталог требует {len(CASE_IDS)} кейсов, получено {len(cards)}, "
             f"требуются {sorted(CASE_IDS - found)}, лишние {sorted(found - CASE_IDS, key=str)}")
    names = [entry.text().casefold().strip() for entry in doc.classes("case-title")]
    if len(set(names)) != len(cards) or any(re.match(
            r"^(?:внедр\w+|руковож\w*|разработал|вёл|запустил|создал|оцени[лв]|подготовил|рассчитал|сравнил|"
            r"built|led|launched|developed|implemented|introduced|compared|designed|i)\b", title) for title in names):
        note(f"Дефект {page}: заголовкам проектов нужны уникальные именные названия")
    aliases = doc.classes("case-alias")
    actual_aliases = {node.attrs.get("id"): node.attrs.get("data-case-target") for node in aliases}
    if len(aliases) != len(ALIASES) or actual_aliases != ALIASES:
        note(f"Дефект {page}: исторические адреса требуют {len(ALIASES)} согласованных переходов к кейсам")
    for card in cards:
        case_id = card.attrs.get("id", "кейс")
        expected_parent = PARENT.get(case_id)
        if (card.attrs.get("data-parent-case") != expected_parent
                or ("hidden" in card.attrs) != bool(expected_parent)):
            note(f"Дефект {page}: раздел {case_id} требует связи с основным проектом")
        refs = [node.attrs.get("href", "").removeprefix("#") for node in card.descendants()
                if node.tag == "a" and node.attrs.get("href", "").startswith("#case-")]
        if refs != ([expected_parent] if expected_parent else list(PROGRAMMES.get(case_id, ()))):
            note(f"Дефект {page}: проверьте переходы между проектом {case_id} и его разделами")
        categories = set(card.attrs.get("data-categories", "").split())
        industries = set(card.attrs.get("data-industries", "").split())
        if not categories or categories - set(STREAMS):
            note(f"Дефект {page}: кейс {case_id} требует направления из каталога")
        if not industries or industries - INDUSTRIES:
            note(f"Дефект {page}: кейс {case_id} требует отрасли из каталога")
        if not card.attrs.get("data-company"):
            note(f"Дефект {page}: кейс {case_id} требует компанию")
        nodes = list(card.descendants())
        summaries = [node for node in card.children if node.tag == "summary"]
        if card.tag != "details" or len(summaries) != 1 or summaries[0].attrs.get("aria-haspopup") != "dialog":
            note(f"Дефект {page}: кейс {case_id} требует доступное открытие окна проекта")
        for cls in ("case-title", "case-context", "case-kicker"):
            if not any(node.has_class(cls) and node.text() for node in nodes):
                note(f"Дефект {page}: кейс {case_id} требует заполненный элемент {cls}")
        project_facts = [node for node in nodes if node.has_class("project-facts")]
        if (len(project_facts) != 1 or project_facts[0].tag != "dl"
                or not project_facts[0].has_class("project-facts--star")):
            note(f"Дефект {page}: кейс {case_id} требует единый блок project-facts--star")
            continue
        fields = [node for node in project_facts[0].children if node.has_class("fact")]
        ordered = ("fact--situation", "fact--task", "fact--action", "fact--result")
        if (len(fields) < 4 or any(not field.has_class(cls)
                                  for field, cls in zip(fields[:4], ordered))):
            note(f"Дефект {page}: кейс {case_id} требует порядок ситуация, задача, действия, результат")
        for cls in ordered + ("fact--artifacts", "fact--team"):
            matches = [node for node in fields if node.has_class(cls)]
            if len(matches) != 1:
                note(f"Дефект {page}: кейс {case_id} требует единственное поле {cls}")
                continue
            for tag in ("dt", "dd"):
                values = [node for node in matches[0].children if node.tag == tag]
                if len(values) != 1 or not values[0].text():
                    note(f"Дефект {page}: поле {cls} кейса {case_id} требует заполненный {tag}")
        own_role = [node for node in nodes if node.has_class("case-team-own")]
        if len(own_role) != 1 or not any(node.tag == "p" and node.text() for node in own_role[0].children):
            note(f"Дефект {page}: кейс {case_id} требует собственную ответственность автора")
        material_lists = [node for node in nodes if node.has_class("case-artifact-list--detailed")]
        if len(material_lists) != 1:
            note(f"Дефект {page}: кейс {case_id} требует подробный состав материалов")
        else:
            for material in material_lists[0].children:
                if material.tag != "li":
                    continue
                content = list(material.descendants())
                if not any(node.tag == "strong" and node.text() for node in content):
                    note(f"Дефект {page}: материал кейса {case_id} требует название")
                if not any(node.tag == "p" and node.text() for node in content):
                    note(f"Дефект {page}: материал кейса {case_id} требует описание")
                components = [node for node in content if node.has_class("artifact-components")]
                if len(components) != 1 or not any(node.tag == "li" and node.text() for node in components[0].children):
                    note(f"Дефект {page}: материал кейса {case_id} требует состав")
                purpose = [node for node in content if node.has_class("artifact-purpose")]
                if len(purpose) != 1 or not any(part.strip() for part in purpose[0].parts):
                    note(f"Дефект {page}: материал кейса {case_id} требует описание применения")
        for person in [node for node in nodes if node.has_class("team-person")]:
            kinds = [kind for kind in ("execution", "expertise", "client", "decision") if person.has_class("team-person--" + kind)]
            if len(kinds) != 1:
                note(f"Дефект {page}: участник кейса {case_id} требует единственную категорию")
    return cards, aliases


def check_dialog(page, doc):
    require_ids(page, doc, {"caseModal", "caseModalTitle", "shareStatus"})
    modal = doc.ids.get("caseModal")
    title = doc.ids.get("caseModalTitle")
    if not modal or modal.tag != "dialog" or modal.attrs.get("aria-labelledby") != "caseModalTitle" or not title or not title.within(modal):
        note(f"Дефект {page}: окно проекта требует dialog с собственным заголовком")
        return
    nodes = list(modal.descendants())
    closes = [node for node in nodes if node.has_class("case-modal-close")]
    if len(closes) != 1 or closes[0].tag != "button" or not named(closes[0], doc):
        note(f"Дефект {page}: окно проекта требует именованную кнопку закрытия")
    for action in ("prev", "next"):
        if not any(node.tag == "button" and node.attrs.get("data-case-nav") == action and named(node, doc) for node in nodes):
            note(f"Дефект {page}: окно проекта требует именованную кнопку {action}")
    for cls in ("case-modal-stream", "case-modal-kicker", "case-modal-facts", "case-modal-share"):
        if not any(node.has_class(cls) for node in nodes):
            note(f"Дефект {page}: окно проекта требует элемент {cls}")
    status = doc.ids.get("shareStatus")
    if not status or status.attrs.get("role") != "status" or not status.within(modal):
        note(f"Дефект {page}: окно проекта требует доступный статус копирования ссылки")


def check_home(page, html):
    doc = Document(html)
    check_section_headings(page, doc)
    channels = [a.attrs for a in doc.elements if a.attrs.get("data-draft") == "consultation"]
    if sorted(a.get("data-channel", "") for a in channels) != ["email", "telegram"]:
        note(f"Дефект {page}: нужны два канала в окне проекта")
    final = [a.attrs for a in doc.elements if a.attrs.get("data-placement") == "final"]
    if sorted(a.get("data-channel", "") for a in final) != ["email", "telegram", "whatsapp"]:
        note(f"Дефект {page}: проверьте три контакта")
    for a in final:
        query = parse_qs(urlsplit(a["href"]).query)
        mail = a["data-channel"] == "email"
        body = query.get("body" if mail else "text", [""])[0].replace("\r", "")
        if "\n\n" not in body or (mail and not query.get("subject")):
            note(f"Дефект {page}: нужен черновик обращения")
    mentor = [a.attrs for a in doc.elements if a.tag == "a" and a.attrs.get("id") == "mentoring"]
    if (len(mentor) != 1 or mentor[0].get("href") != "services/mentoring/"
            or mentor[0].get("data-event") != "service_open" or "data-channel" in mentor[0]
            or "telegram" in mentor[0].get("aria-label", "").lower()):
        note(f"Дефект {page}: кнопка менторства должна открывать страницу занятия")
    sections = {node.attrs.get("id") for node in doc.elements if node.tag == "section"}
    missing = sorted(HOME_SECTIONS - sections)
    if missing:
        note(f"Дефект {page}: требуются секции {missing}")
    require_ids(page, doc, {"main", "top", "navmenu", "offer", "tip", "industries",
                           "catalogueResults", "catalogueCount", "catalogueEmpty"}
                | {"stream-" + stream for stream in STREAMS})
    cards, _ = check_cases(page, doc)
    def project_count(key, tag):
        return len({PARENT.get(c.attrs.get("id"), c.attrs.get("id")) for c in cards
                    if tag in c.attrs.get(key, "").split()})
    show_all = doc.ids.get("catalogueShowAll")
    if not show_all or str(len(CASE_IDS - PARENT.keys())) not in show_all.text().split():
        note(f"Дефект {page}: число основных проектов в каталоге")
    check_dialog(page, doc)
    controls = [node for node in doc.elements if "data-stream" in node.attrs]
    if len(controls) != 4 or {node.attrs["data-stream"] for node in controls} != set(STREAMS):
        note(f"Дефект {page}: каталог требует четыре направления множественного выбора")
    groups = {node.ancestor("nav") for node in controls}
    if len(groups) != 1 or None in groups or not next(iter(groups)).attrs.get("aria-label", "").strip():
        note(f"Дефект {page}: направления требуют общую именованную группу")
    for control in controls:
        stream = control.attrs["data-stream"]
        if (control.tag != "button" or control.attrs.get("aria-pressed") != "false"
                or control.attrs.get("aria-controls") != "catalogueResults"
                or control.attrs.get("role") == "tab" or "aria-selected" in control.attrs
                or control.attrs.get("tabindex") == "-1" or not named(control, doc)):
            note(f"Дефект {page}: направление {stream} требует доступную кнопку множественного выбора в исходном состоянии")
        numbers = [node.text() for node in control.descendants() if node.has_class("stream-tab-count")]
        expected = project_count("data-categories", stream)
        if numbers != [str(expected)]:
            note(f"Дефект {page}: счётчик направления {stream} требует значения {expected}")
    inputs = [node for node in doc.elements if "data-industry" in node.attrs]
    if len(inputs) != 10 or {node.attrs["data-industry"] for node in inputs} != INDUSTRIES:
        note(f"Дефект {page}: каталог требует десять отраслей множественного выбора")
    for control in inputs:
        industry = control.attrs["data-industry"]
        label = control.ancestor("label")
        if (control.tag != "input" or control.attrs.get("type") != "checkbox"
                or "checked" in control.attrs or control.attrs.get("aria-controls") != "catalogueResults"
                or not label or not label.text()):
            note(f"Дефект {page}: отрасль {industry} требует именованный флажок в исходном состоянии")
        if label:
            numbers = [node.text() for node in label.descendants() if node.has_class("industry-count")]
            expected = project_count("data-industries", industry)
            if numbers != [str(expected)]:
                note(f"Дефект {page}: счётчик отрасли {industry} требует значения {expected}")
    results = doc.ids.get("catalogueResults")
    if not results or "hidden" not in results.attrs or any(not card.within(results) for card in cards):
        note(f"Дефект {page}: каталог требует исходно скрытую общую область результатов со всеми кейсами")
    count = doc.ids.get("catalogueCount")
    if not count or count.attrs.get("role") != "status" or count.attrs.get("aria-live") != "polite":
        note(f"Дефект {page}: каталог требует доступный счётчик результатов")
    empty = doc.ids.get("catalogueEmpty")
    if not empty or "hidden" not in empty.attrs or not empty.text():
        note(f"Дефект {page}: каталог требует исходно скрытое сообщение для пустой выборки")
    resets = [node for node in doc.elements if "data-reset-filters" in node.attrs]
    if len(resets) != 1 or resets[0].tag != "button" or not named(resets[0], doc):
        note(f"Дефект {page}: каталог требует именованную кнопку сброса фильтров")


ru, en = read("index.html"), read("en/index.html")

check_home("index.html", ru)
check_home("en/index.html", en)

versions = set()
for page in PAGES:
    html = read(page)
    page_ids = Counter(re.findall(r'(?<![\w-])id="([^"]+)"', html))
    duplicate_ids = [key for key, count in page_ids.items() if count > 1]
    if duplicate_ids:
        note(f"Дефект {page}: повторяются идентификаторы {duplicate_ids}")
    for relation, value in re.findall(r'\b(aria-labelledby|aria-describedby|aria-controls)="([^"]+)"', html):
        missing = sorted(set(value.split()) - set(page_ids))
        if missing:
            note(f"Дефект {page}: связь {relation} требует идентификаторы {missing}")
    versions |= set(re.findall(r"\?v=([0-9.]+)", html))
    for sym, name in FORBIDDEN.items():
        if sym in html:
            note(f"Дефект {page}: запрещённый символ {name}")
    if " а не " in html:
        note(f"Дефект {page}: противопоставление «а не»")
    if re.search(r"<main id=\"main\"(?![^>]*tabindex)", html):
        note(f"Дефект {page}: main требует tabindex=-1")
    for term in re.findall(r'<[^>]*tooltip-term[^>]*>', html):
        if "data-definition" in term and "aria-describedby" not in term:
            note(f"Дефект {page}: подсказка требует aria-describedby")
            break
if len(versions) > 1:
    note(f"Дефект версии ассетов расходятся: {sorted(versions)}")
declared_version = json.loads(read("version.json"))["assets"]
if versions != {declared_version}:
    note(f"Дефект version.json {declared_version} против data-v {sorted(versions)}")
for page in PAGES:
    html = read(page)
    if "v-reload" not in html:
        note(f"Дефект {page}: требуется самопроверка свежести")
    elif html.count("v-reload") != 2:
        note(f"Дефект {page}: самопроверка вставлена дважды")
    if f'data-v="{declared_version}"' not in html:
        note(f"Дефект {page}: data-v требует значения version.json")

def check_career(page, html):
    doc = Document(html)
    check_section_headings(page, doc)
    required = {"main", "navmenu", "profile", "projects", "path", "skills", "contact", "resume",
                "case-glonass", "case-yandex", "case-ai", "case-steel"}
    stages = set(CAREER_STAGE_CASES)
    require_ids(page, doc, required | stages)
    path_items = doc.classes("path-item")
    if len(path_items) != 6 or {node.attrs.get("id") for node in path_items} != stages:
        note(f"Дефект {page}: карьера требует шесть этапов опыта")
    for stage in path_items:
        stage_id = stage.attrs.get("id")
        nodes = list(stage.descendants())
        for cls in ("path-what", "path-where", "path-when"):
            if not any(node.has_class(cls) and node.text() for node in nodes):
                note(f"Дефект {page}: этап {stage_id} требует заполненный элемент {cls}")
        if not any(node.has_class("path-mandate") and any(part.strip() for part in node.parts) for node in nodes):
            note(f"Дефект {page}: этап {stage_id} требует описание мандата")
        rows = [node for node in nodes if node.has_class("career-result-row")]
        row_cases = [row.attrs.get("href", "").removeprefix("#") for row in rows]
        if len(row_cases) != len(set(row_cases)) or set(row_cases) != CAREER_STAGE_CASES.get(stage_id):
            note(f"Дефект {page}: этап {stage_id} требует выбранные примеры действий и результатов")
        for row in rows:
            if row.tag != "a" or any(not any(node.has_class(cls) and node.text() for node in row.children)
                                     for cls in ("career-action-copy", "career-result-copy")):
                note(f"Дефект {page}: этап {stage_id} требует действие и результат в каждой ссылке на кейс")
    skills = doc.classes("skill-card")
    if len(skills) != 3:
        note(f"Дефект {page}: карьера требует три карточки навыков, получено {len(skills)}")
    for skill in skills:
        if not any(node.has_class("skill-label") and node.text() for node in skill.descendants()):
            note(f"Дефект {page}: карточка навыков требует собственный заголовок")
    cards, aliases = check_cases(page, doc)
    check_dialog(page, doc)
    libraries = doc.classes("case-library")
    if (len(libraries) != 1 or "hidden" not in libraries[0].attrs
            or any(not node.within(libraries[0]) for node in cards + aliases)):
        note(f"Дефект {page}: карьера требует скрытую библиотеку всех {len(CASE_IDS)} кейсов и {len(ALIASES)} исторических адресов")
    for link in doc.elements:
        href = link.attrs.get("href", "")
        if link.tag != "a" or "#case-" not in href:
            continue
        target = href.partition("#")[2]
        canonical = ALIASES.get(target, target)
        if (not href.startswith("#case-") or canonical not in CASE_IDS
                or link.attrs.get("aria-haspopup") != "dialog"):
            note(f"Дефект {page}: ссылка {href} требует окно проекта на текущей странице")
    highlights = doc.classes("career-project-card")
    if (len(highlights) != len(CAREER_HIGHLIGHTS)
            or {link.attrs.get("href", "").removeprefix("#") for link in highlights} != CAREER_HIGHLIGHTS
            or any(link.tag != "a" or not named(link, doc) for link in highlights)):
        note(f"Дефект {page}: карьера требует четыре выбранных проекта")
    all_projects = doc.classes("career-all-projects")
    if (len(all_projects) != 1 or all_projects[0].tag != "a"
            or all_projects[0].attrs.get("href") != "../index.html#services"
            or str(len(CASE_IDS - PARENT.keys())) not in all_projects[0].text().split()):
        note(f"Дефект {page}: карьера требует переход в полный каталог своей языковой версии")


for page in ("career/index.html", "en/career/index.html"):
    check_career(page, read(page))

def check_locales(page, doc):
    primary, alternate = ("en_US", "ru_RU") if page.startswith("en/") else ("ru_RU", "en_US")
    for key, value in (("og:locale", primary), ("og:locale:alternate", alternate)):
        tags = [n.attrs.get("content") for n in doc.elements if n.tag == "meta" and n.attrs.get("property") == key]
        if tags != [value]:
            note(f"Дефект {page}: требуется один {key} со значением {value}")


# Общий каталог сохраняет те же направления, отрасли и компании на четырёх страницах.
catalogues = {}
for page in ("index.html", "en/index.html", "career/index.html", "en/career/index.html"):
    doc = Document(read(page))
    check_locales(page, doc)
    catalogues[page] = {
        card.attrs.get("id"): tuple(frozenset(card.attrs.get(key, "").split())
                                   for key in ("data-categories", "data-industries", "data-company"))
        for card in doc.classes("case-card")
    }
for page, catalogue in catalogues.items():
    if catalogue != catalogues["index.html"]:
        note(f"Дефект {page}: классификация кейсов требует согласования с главным каталогом")

# Каждая ссылка из услуги открывает кейс внутри выбранного направления.
for area, copies in json.loads(read("services/content.json")).items():
    for language, home in (("ru", "index.html"), ("en", "en/index.html")):
        for case_id, title, _ in copies[language]["proof"]:
            entry = catalogues[home].get(case_id)
            if not entry or area not in entry[0]:
                note(f"Дефект {language}/{area}: кейс «{title}» требует привязки к направлению")

# Согласованные тексты портфолио используют первое лицо для личного вклада.

css = read("assets/site.css")
for value in re.findall(r"letter-spacing:\s*([^;}]+)", css):
    value = value.strip()
    if value in ("0", "normal") or value.startswith("var(") or value.startswith("-"):
        continue
    note(f"Дефект положительный letter-spacing: {value}")
for value in re.findall(r"--(?:ls|tr)-[a-z0-9]+:\s*([^;}]+)", css):
    if not value.strip().startswith("-"):
        note(f"Дефект положительный трекинг в токене: {value}")

used = set(re.findall(r"var\((--[a-z0-9-]+)\s*\)", css))  # с фолбэком – не проблема
declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", css))
missing = sorted(used - declared)
if missing:
    note(f"Дефект переменные требуют объявления: {missing}")

@lru_cache(maxsize=256)
def link_targets(path, modified):
    doc = Document(path.read_text(encoding="utf-8"))
    canonical = next((n.attrs.get("href", "") for n in doc.elements
                      if n.tag == "link" and n.attrs.get("rel") == "canonical"), "")
    return urlsplit(canonical).path.rstrip("/"), set(doc.ids)


def check_links(root, page, html):
    root = root.resolve()
    page = page.resolve()
    home = root / "index.html"
    base_path = link_targets(home, home.stat().st_mtime_ns)[0] if home.exists() else ""
    for node in Document(html).elements:
        href = node.attrs.get("href")
        if href is None:
            continue
        url = urlsplit(href)
        if url.scheme or url.netloc:
            continue
        path, frag = unquote(url.path), unquote(url.fragment)
        if path.startswith("/"):
            if base_path and (path == base_path or path.startswith(base_path + "/")):
                path = path[len(base_path):]
            target = (root / path.lstrip("/")).resolve()
        else:
            target = (page.parent / path).resolve() if path else page.resolve()
        rel = page.relative_to(root)
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            note(f"Дефект {rel}: ссылка требует существующей цели {href}")
        elif frag and target.suffix.lower() == ".html" and frag not in link_targets(target, target.stat().st_mtime_ns)[1]:
            note(f"Дефект {rel}: требуется якорь {href}")


def check_case_summary(doc, label):
    article = doc.classes("case-study")
    if len(article) != 1:
        note(f"Дефект {label}: требуется одна статья")
        return
    blocks = list(article[0].descendants())
    summaries = [n for n in blocks if n.has_class("case-study-summary")]
    if len(summaries) != 1 or summaries[0].tag != "p" or not summaries[0].text():
        note(f"Дефект {label}: требуется один вводный вывод по кейсу")
    language = "en" if str(label).startswith("en/") else "ru"
    stories = doc.classes("case-story")
    pairs = [(child.tag, child.text()) for story in stories for phase in story.children for child in phase.children]
    labels = ("Context", "Mandate", "My contribution") if language == "en" else ("Ситуация", "Задача", "Мой вклад")
    if (len(stories) != 1 or stories[0].tag != "dl" or tuple(t for tag, t in pairs if tag == "dt") != labels
            or [tag for tag, _ in pairs] != ["dt", "dd"] * 3 or any(len(t.split()) < 3 for tag, t in pairs if tag == "dd")):
        note(f"Дефект {label}: требуются три смысловые пары ситуации, задачи и личного вклада")
    result = summaries[0].text() if summaries else ""
    expected_label = "Outcome" if language == "en" else "Результат"
    labels_out = doc.classes("case-outcome-label")
    if len(labels_out) != 1 or labels_out[0].text() != expected_label:
        note(f"Дефект {label}: требуется обозначить результат в верхнем блоке")
    metadata = [n.attrs.get("content", "") for n in doc.elements if n.tag == "meta"
                and (n.attrs.get("name") == "description" or n.attrs.get("property") == "og:description")]
    graph = [entity for n in doc.elements if n.tag == "script" and n.attrs.get("type") == "application/ld+json"
             for entity in json.loads(n.text()).get("@graph", []) if entity.get("@type") == "CreativeWork"]
    # The reader's outcome is also the snippet. Control labels and figure text belong in the body.
    repeated = [part.casefold().strip() for part in re.split(r"[.!?]+(?:\s+|$)", result) if len(part.strip()) > 16]
    polluted = ("Открыть страницу проекта" in result or "Open case study" in result or len(set(repeated)) < len(repeated))
    if polluted or metadata != [result, result] or len(graph) != 1 or graph[0].get("description") != result:
        note(f"Дефект {label}: сниппет и разметка должны содержать ровно один авторский результат")
    texts = [" ".join(n.text().casefold().split()).rstrip(".!?") for n in blocks if n.tag in ("h1", "p", "dd", "strong", "span")]
    counts = Counter(t for t in texts if t)
    if any(number > 1 for number in counts.values()):
        note(f"Дефект {label}: повтор текста в видимой статье")


def check_case_exhibits():
    # Direct comparisons use the source amounts. The EBITDA target is an index of the starting value.
    benchmarks = {"case-yandex-client-development": ((130, 115), 150), "case-b2b-saas": ((24, 120), 120),
                  "case-glonass-strategy": ((1, 3), 3), "case-yandex-client-portfolios": ((100, 105), 110)}
    price_case = "case-nationwide-price-monitoring"
    distribution_case = "case-agri-market-model"
    illustrated = set(PATHWAYS) | set(benchmarks) | {price_case, distribution_case}
    reused = {"case-glonass-office", "case-glonass-incentives", "case-developer-workforce",
              "case-it-pricing-benchmark", "case-rocket-vet-forms"}
    proof_figure = re.compile(r'<figure class="proof-visual(?: [^"]*)?">.*?</figure>', re.S)
    for prefix in ("", "en/"):
        catalogues = []
        for view in ("", "career/"):
            markup = read(prefix + view + "index.html")
            catalogues.append({re.search(r'<details\b[^>]*\bid="([^"]+)"', m[0])[1]: m[0] for m in CARDS.finditer(markup)})
        for key in CASE_IDS:
            label = prefix + case_path(key)
            standalone = read(label + "index.html")
            method = Document(standalone).classes("decision-tree")
            branches = [e for tree in method for e in tree.children if e.tag == "dl"]
            if (len(method) != 1 or standalone.count('id="test-question"') != 1 or len(branches) != 3
                    or any([n.tag for n in branch.descendants() if n.tag in ("dt", "dd")] != ["dt", "dd"] * 2 for branch in branches)):
                note(f"Дефект {label}: требуются вопрос и три ветви по две пары заголовков и пояснений")
            if standalone.count('class="study-heading"') != 1 or standalone.count('class="study-conversation"') != 1:
                note(f"Дефект {label}: требуется одна обложка и один блок контактов")
            if key == SPECIAL:
                continue
            main_card = catalogues[0][key]
            if key not in illustrated | reused:
                note(f"Дефект {label}: требуется схема проекта")
            if key in reused:
                proof = [proof_figure.findall(markup) for markup in (main_card, catalogues[1][key], standalone)]
                if len(proof[0]) != 1 or not proof[0] == proof[1] == proof[2]:
                    note(f"Дефект {label}: исходная схема должна совпадать в каталогах и на отдельной странице")
            originals = [EXHIBIT.findall(x) for x in (main_card, catalogues[1][key], standalone)]
            if originals[0] != originals[1] or originals[0] != originals[2] or len(originals[0]) != int(key in illustrated):
                note(f"Дефект {label}: иллюстрация должна совпадать в обоих каталогах и на странице кейса")
                continue
            if key not in illustrated:
                continue
            for html_card in (main_card, catalogues[1][key]):
                card_doc = Document(html_card)
                slots = card_doc.classes("fact--visual")
                exhibit = card_doc.classes("case-exhibit")
                if (len(slots) != 1 or len(exhibit) != 1 or not slots[0].has_class("case-exhibit-slot")
                        or not exhibit[0].within(slots[0])):
                    note(f"Дефект {label}: диаграмме требуется одно отдельное поле на всю ширину")
            fig = Document(originals[0][0])
            headings = [n.text() for n in fig.elements if n.tag == "figcaption"]
            raw_text = lambda value: re.sub(r"[^\w%]+", "", value.casefold())
            summary = Document(standalone).classes("case-study-summary")[0].text()
            if raw_text(fig.classes("case-exhibit")[0].text()) in raw_text(summary):
                note(f"Дефект {label}: текст диаграммы продублирован в поисковом сниппете")
            source = Document(EXHIBIT.sub("", main_card))
            result = source.classes("fact--result")[0].text()
            if len(headings) != 1 or not headings[0]:
                note(f"Дефект {label}: у иллюстрации требуется подпись")
            if key == distribution_case:
                rows = [n.text() for group in fig.classes("distribution-origins") for n in group.children if n.tag == "li"]
                outcome = [raw_text(n.text()) for n in fig.classes("distribution-outcome")]
                origin_labels = ["China", "Poland"] if prefix else ["Китай", "Польша"]
                inputs = ("China", "Poland") if prefix else ("Китая", "Польши")
                estimate = "Up to 10" if prefix else "до 10"
                forecast = "potential" if prefix else "расчётн"
                action = source.classes("fact--action")[0].text()
                market = "Russia" if prefix else "Россия"
                markets = [n.text() for n in fig.classes("distribution-market") if n.tag == "b"]
                if (rows != origin_labels or any(word not in action for word in inputs)
                        or markets != [market]
                        or raw_text(estimate) not in raw_text(result) or len(outcome) != 1
                        or raw_text(estimate) not in outcome[0] or forecast not in outcome[0]):
                    note(f"Дефект {label}: сверьте обе страны поставок и верхнюю оценку потенциала маржи")
                continue
            if key == price_case:
                squares = [n for grid in fig.classes("price-register-grid") for n in grid.children if n.tag == "path"]
                fields = [n for group in fig.classes("price-quote-fields") for n in group.children if n.tag == "li" and n.text()]
                criteria = [n for group in fig.classes("price-source-criteria") for n in group.children if n.tag == "li" and n.text()]
                record = [n.text() for count in fig.classes("price-study-count") for n in count.children if n.tag == "strong"]
                if (len(squares) != 1 or squares[0].attrs.get("d", "").count("M") != 109 or record != ["109"]
                        or "109" not in source.classes("case-context")[0].text() or len(fields) != 4 or len(criteria) != 4):
                    note(f"Дефект {label}: проверьте 109 записей исследования, четыре поля наблюдения и четыре критерия")
                continue
            if key not in benchmarks:
                if len([n for n in fig.elements if n.tag == "li"]) != 3:
                    note(f"Дефект {label}: для схемы решения требуются три шага")
                continue
            amounts, ceiling = benchmarks[key]
            rows = [n for n in fig.elements if n.tag == "li"]
            if len(rows) != len(amounts):
                note(f"Дефект {label}: сопоставьте число рядов диаграммы с исходным результатом")
                continue
            for row, amount in zip(rows, amounts):
                values = [n.text() for n in row.children if n.tag == "em"]
                widths = [re.fullmatch(r"width:([\d.]+)%", n.attrs.get("style", "")) for n in row.descendants() if n.tag == "i"]
                if key == "case-glonass-strategy":
                    expected = f"{amount}×"
                    phrase = "target to triple EBITDA" if prefix else "Цель: утроение EBITDA"
                    linked = raw_text(phrase) in raw_text(result) and row.has_class("case-target") == (amount == 3)
                elif key == "case-yandex-client-portfolios":
                    expected = str(amount)
                    linked = re.search(r"(?<!\d)5\s*%", result) and (amounts[1] - amounts[0]) == 5
                else:
                    expected = str(amount) + ("%" if key == "case-yandex-client-development" else "")
                    linked = re.search(r"(?<!\d)" + expected + r"(?!\d)", result)
                if not linked or values != [expected]:
                    note(f"Дефект {label}: подпись диаграммы должна совпадать с исходным результатом")
                if len(widths) != 1 or not widths[0] or abs(float(widths[0][1]) - amount / ceiling * 100) > .011:
                    note(f"Дефект {label}: столбец должен начинаться с нуля и отражать значение на общей шкале")


def check_portfolio_metric(lang, source, doc):
    figure = doc.classes("service-evidence")
    values = [(n.tag, n.text()) for f in figure for n in f.descendants() if n.tag in ("strong", "figcaption")]
    if values != [("strong", source["metric"]), ("figcaption", source["caption"])]:
        note(f"Дефект transformation/{lang}: цифра и подпись должны совпадать с источником")
    # Only the portfolio-value metric is relevant here. Other proof metrics have their own scope.
    if re.search(r"\$\s*1(?:[,.]0)?\s*(?:m|млн)\b", source["metric"], re.I):
        caption = source["caption"].casefold()
        if not ("практик" in caption or "practice" in caption) or re.search(r"одн\w* клиент|одн\w* заказчик|(?:one|single) (?:client|customer)", caption):
            note(f"Дефект transformation/{lang}: стоимость портфеля относится ко всей независимой практике")


def check_blog_contact(doc, page):
    placement = "blog-index" if page == "blog/index.html" else "blog-article"
    links = [n.attrs for n in doc.elements if n.tag == "a" and n.attrs.get("data-placement") == placement]
    expected = {"data-event": "cta_click", "data-channel": "telegram", "data-placement": placement}
    if len(links) != 1 or not expected.items() <= links[0].items():
        note(f"Дефект {page}: кнопка блога требует одного события Telegram с меткой {placement}")
        return
    address = next(n.attrs["href"] for n in doc.elements if n.attrs.get("rel") == "canonical")
    topic = {"blog/index.html": "блога", "blog/hr-analytics/index.html": "HR-аналитику",
             "en/blog/hr-analytics/index.html": "HR reporting"}.get(page, "прогноза продавца")
    prefix = "https://t.me/kostya_younker?text="
    href = links[0].get("href", "")
    draft = unquote(href.removeprefix(prefix))
    if (not href.startswith(prefix) or "&" in href or "#" in href or topic not in draft
            or not draft.endswith("\n" + address) or draft.count("https://") != 1):
        note(f"Дефект {page}: черновик блога требует темы и канонического адреса")


def check_enquiry_links(doc, url, *, coaching=False):
    """Keep the direct client enquiry distinct from the coaching overview."""
    names = [e.text() for e in doc.elements if e.tag == "h1"]
    links = [e.attrs for e in doc.elements if e.tag == "a"]
    messages = [a for a in links if a.get("href", "").startswith("https://t.me/")]
    mail = [a for a in links if a.get("href", "").startswith("mailto:")]
    expected = {"service-mentoring"} if coaching else {"case"}
    prefix = "https://t.me/kostya_younker?text="
    if (len(messages) != len(expected) or {a.get("data-placement") for a in messages} != expected
            or len({a["href"] for a in messages}) != len(expected)
            or any(not a["href"].startswith(prefix) or a.get("data-channel") != "telegram"
                   or any(ch in a["href"] for ch in "&#") for a in messages)):
        note(f"Дефект {url}: требуется уникальное действие Telegram для каждой задачи")
    for a in messages:
        draft = unquote(a["href"].removeprefix(prefix))
        if coaching and ("\n\n" not in draft or "https://" in draft):
            note(f"Дефект {url}: требуется личный вопрос о занятии")
        if not coaching and (draft.count("https://") != 1 or not draft.endswith("\n" + url)):
            note(f"Дефект {url}: требуется адрес текущего кейса")
    if (len(mail) != 1 or len(names) != 1 or mail[0].get("data-channel") != "email"
            or mail[0].get("data-event") != "contact_click"
            or unquote(mail[0]["href"].split("&body=", 1)[0]).replace("\u00a0", " ") != "mailto:babadzhanyan.k.s@gmail.com?subject=" + names[0]):
        note(f"Дефект {url}: требуется одно письмо с темой страницы")
    if not coaching and mail and not unquote(mail[0]["href"].split("&body=", 1)[-1]).endswith("\n" + url):
        note(f"Дефект {url}: у письма требуется адрес проекта")
    if coaching:
        panel = doc.ids.get("training")
        if not panel or panel.tag != "dialog" or any(
                panel.text().count(name) != 1 or doc.root.text().count(name) != 1
                for name in ("School of Finance", "School of Consulting")):
            note(f"Дефект {url}: разместите направления в окне программ")
        material = doc.classes("mentor-practice") + ([panel] if panel else [])
        for region in material:
            details = [region.text(), *(v for n in region.descendants() for v in n.attrs.values() if v)]
            if (re.search(r"\b(?:19|20)\d{2}\b|сертификат|certificat|(?:за)?очн(?:о|ая|ый)\b|in.person|part.time|\.pdf\b",
                          " ".join(details), re.I) or any(
                    n.tag == "img" and n.attrs.get("src", "").split("/")[-1] not in
                    {"yakov.svg", "mts.svg", "experts.svg", "crafting-cases.png"} for n in region.descendants())):
                note(f"Дефект {url}: уберите данные о датах, формате и документах об обучении")
        sheets = [n.attrs["data-page"] for n in doc.elements if "data-page" in n.attrs]
        english = any(n.tag == "html" and n.attrs.get("lang") == "en" for n in doc.elements)
        prefix = "../../../img/en/" if english else "../../img/"
        directory = ROOT / ("img/en" if english else "img")
        if sheets != [f"{prefix}atlas-{k}.png" for k in ("brief", "structure", "margin", "decision")] or any(
                not (directory / Path(p).name).is_file() for p in sheets):
            note(f"Дефект {url}: для атласа нужны четыре учебных листа")
        body = parse_qs(urlsplit(mail[0]["href"]).query).get("body", []) if mail else []
        if len(body) != 1 or "\n\n" not in body[0].replace("\r\n", "\n") or "?" not in body[0]:
            note(f"Дефект {url}: требуется черновик письма о занятии")
        topics = doc.ids.get("coaching-topics")
        entries = json.loads(topics.text()) if topics else {}
        if set(entries) != {case_path(k).split("/")[1] for k in CASE_IDS} or not all(entries.values()):
            note(f"Дефект {url}: проверьте темы занятий по каждому примеру")
        if len(doc.classes("payback-row")) != 2 or not {"example", "contact"}.issubset(doc.ids):
            note(f"Дефект {url}: пример требует сравнения двух сценариев и контакта")
        if not {"#example", "#contact"}.issubset({a.get("href") for a in links}):
            note(f"Дефект {url}: нужны переходы к примеру и контакту")
    else:
        detail = [a for a in links if a.get("data-placement") == "case-mentoring"]
        slug = urlsplit(url).path.rstrip("/").split("/")[-1]
        if (len(detail) != 1 or detail[0].get("href") != "../../services/mentoring/?case=" + slug
                or detail[0].get("data-event") != "service_open" or "data-channel" in detail[0]):
            note(f"Дефект {url}: проверьте переход от кейса к занятию")
        parents = [a.attrs.get("href") for a in doc.classes("service-parent")]
        if len(parents) != 1 or parents[0] not in {f"../../services/{s}/" for s in STREAMS} or (
                url.endswith(case_path(SPECIAL)) and parents[0] != "../../services/efficiency/"):
            note(f"Дефект {url}: проверьте переход к услуге кейса")


def check_case_metadata(doc, url, work_id):
    check_enquiry_links(doc, url)
    graph = [item for n in doc.elements if n.tag == "script" and n.attrs.get("type") == "application/ld+json"
             for item in json.loads(n.text()).get("@graph", [])]
    pages = [item for item in graph if item.get("@type") == "WebPage"]
    works = [item for item in graph if item.get("@type") in ("Article", "CreativeWork")]
    if (not work_id or len(pages) != 1 or len(works) != 1 or works[0].get("@id") != work_id
            or works[0].get("url") != url or pages[0].get("mainEntity") != {"@id": work_id}
            or works[0].get("mainEntityOfPage") != {"@id": pages[0].get("@id")}):
        note(f"Дефект {url}: идентификатор кейса должен совпадать с каталогом")
    title = next(n.text() for n in doc.elements if n.tag == "h1")
    links = [n.attrs["href"] for n in doc.classes("case-contact")
             if n.attrs.get("data-placement") == "case" and n.attrs.get("data-channel") == "telegram"]
    if len(links) != 1 or not unquote(links[0]).endswith(f"\n\n{title}\n{url}"):
        note(f"Дефект {url}: консультация требует названия и адреса кейса")
    resources = [n.attrs.get("href", "") for n in doc.elements if n.tag == "link"
                 and n.attrs.get("rel") in ("stylesheet", "icon", "apple-touch-icon")]
    resources += [n.attrs["src"] for n in doc.elements if n.tag == "script" and "src" in n.attrs]
    total = 10 if url.endswith(case_path(SPECIAL)) else 9
    if (len(resources) != total or len(set(resources)) != total
            or any(urlsplit(item).query != "v=" + declared_version for item in resources)):
        note(f"Дефект {url}: ресурсы кейса требуют единой версии {declared_version}")


def check_search_pages():
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    root_page = Document(ru)
    work_ids = {item["url"]: item["@id"] for doc in (root_page, Document(en))
                for item in json.loads(doc.ids["profile-schema"].text())["@graph"] if item.get("@type") == "CreativeWork"}
    base = next(n.attrs["href"] for n in root_page.elements if n.attrs.get("rel") == "canonical")
    brand_id = base + "#practice-brand"
    brand_names = {lang: " ".join(n.text() for n in document.classes("footer-mark"))
                   for lang, document in (("ru", root_page), ("en", Document(en)))}
    listed = set()
    resumes = {code: base + f"files/CV_Babadzhanyan_{code.upper()}.pdf" for code in ("ru", "en")}
    for entry in sitemap.findall("sm:url", ns):
        url = entry.findtext("sm:loc", "", ns)
        if not url.startswith(base) or url in listed or urlsplit(url).query or urlsplit(url).fragment:
            note(f"Дефект sitemap.xml: проверьте канонический адрес {url}")
            continue
        listed.add(url)
        path = url[len(base):]
        if path.endswith(".pdf"):
            mapped = {n.get("hreflang"): n.get("href") for n in entry.findall("x:link", ns)}
            if url not in resumes.values() or mapped != dict(resumes, **{"x-default": resumes["ru"]}):
                note(f"Дефект sitemap.xml: проверьте языковые версии резюме {url}")
            pdf = ROOT / path
            if not pdf.is_file() or not pdf.read_bytes().startswith(b"%PDF-"):
                note(f"Дефект sitemap.xml: требуется доступное резюме в формате PDF {url}")
            continue
        page = ROOT / path / "index.html"
        if not page.is_file():
            note(f"Дефект sitemap.xml: указанная страница отсутствует {url}")
            continue
        doc = Document(page.read_text(encoding="utf-8"))
        links = [n.attrs for n in doc.elements if n.tag == "link"]
        canonicals = [a.get("href") for a in links if a.get("rel") == "canonical"]
        if canonicals != [url]:
            note(f"Дефект {page.relative_to(ROOT)}: канонический адрес расходится с картой сайта")
        robots = {rule.strip().lower() for n in doc.elements if n.attrs.get("name") == "robots"
                  for rule in n.attrs.get("content", "").split(",")}
        if robots & {"noindex", "none"}:
            note(f"Дефект {page.relative_to(ROOT)}: карта сайта содержит закрытую от поиска страницу")
        alternate = {a["hreflang"]: a.get("href") for a in links if a.get("rel") == "alternate" and "hreflang" in a}
        mapped = {n.get("hreflang"): n.get("href") for n in entry.findall("x:link", ns)}
        section = path.removeprefix("en/")
        if section.startswith("cases/"):
            check_case_metadata(doc, url, work_ids.get(url))
            if section != case_path(SPECIAL):
                check_case_summary(doc, page.relative_to(ROOT))
        if section.startswith("blog/"):
            check_blog_contact(doc, page.relative_to(ROOT).as_posix())
        if section == "services/mentoring/":
            check_enquiry_links(doc, url, coaching=True)
        if section == "services/transformation/":
            lang = "en" if path.startswith("en/") else "ru"
            source = json.loads(read("services/content.json"))["transformation"][lang]
            check_portfolio_metric(lang, source, doc)
            proof = next((entry[2] for entry in source["proof"] if entry[0] == "case-rocket-it-strategy"), "")
            leadership = r"руковожу командой примерно из 20 специалистов" if lang == "ru" else r"I lead a team of about 20 specialists"
            if not re.search(leadership, proof, re.I) or not any(re.search(leadership, n.text(), re.I) for n in doc.elements if n.tag == "p"):
                note(f"Дефект {url}: требуется личная роль руководителя команды и приблизительная численность")
        if section == "" or section.startswith("services/"):
            graphs = [json.loads(n.text()) for n in doc.elements
                      if n.tag == "script" and n.attrs.get("type") == "application/ld+json"]
            entities = [entity for graph in graphs for entity in graph.get("@graph", [graph])]
            brands = [n for n in entities if n.get("@type") == "Brand"]
            expected_name = brand_names["en" if path.startswith("en/") else "ru"]
            if (not expected_name or len(brands) != 1 or brands[0].get("@id") != brand_id
                    or brands[0].get("name") != expected_name):
                note(f"Дефект {url}: название бренда должно совпадать с названием практики на главной")
            services_on_page = [n for n in entities if n.get("@type") == "Service"]
            if any(n.get("brand", {}).get("@id") != brand_id for n in services_on_page):
                note(f"Дефект {url}: требуется ссылка каждой услуги на единый бренд практики")
            if section and not any(n.get("@id") == url + "#service" and
                                   n.get("provider", {}).get("@id") == base + "#person" for n in services_on_page):
                note(f"Дефект {url}: требуется услуга с каноническим идентификатором и исполнителем")
        if not section.startswith("blog/") or section == "blog/hr-analytics/":
            pair = {"ru": base + section, "en": base + "en/" + section, "x-default": base + section}
            if alternate != pair or mapped != pair:
                note(f"Дефект {page.relative_to(ROOT)}: проверьте языковую пару страницы и карты сайта")
    expected_files = {ROOT / prefix / case_path(key) / "index.html"
                      for key in CASE_IDS for prefix in ("", "en/")}
    actual_files = {page for prefix in ("", "en/") for page in (ROOT / prefix / "cases").rglob("index.html")}
    if actual_files != expected_files:
        differing = sorted(str(page.relative_to(ROOT)) for page in actual_files ^ expected_files)
        note(f"Дефект каталога: состав страниц кейсов расходится с реестром {differing}")
    required = {base + lang + case_path(key) for key in CASE_IDS for lang in ("", "en/")} | set(resumes.values())
    required.update(base + prefix + "blog/hr-analytics/" for prefix in ("", "en/"))
    if missing := sorted(required - listed):
        note(f"Дефект sitemap.xml: отсутствуют открытые кейсы или резюме {missing}")
    for prefix in ("", "en/"):
        home = base + prefix
        career = home + "career/"
        offers = {home + "services/" + slug + "/" for slug in STREAMS}
        if not ({home, career, home + "services/mentoring/"} | offers).issubset(listed):
            note(f"Дефект sitemap.xml: требуется полный список услуг и профиля {home}")
        for section, address in (("", home), ("career/", career)):
            doc = Document(read(prefix + section + "index.html"))
            entry = ("../" if section else "") + "services/mentoring/"
            if [n.attrs.get("href") for n in doc.classes("mentoring-preview")] != [entry]:
                note(f"Дефект {address}: требуется ссылка на страницу разбора кейсов")
            graph = json.loads(doc.ids["profile-schema"].text())["@graph"]
            profiles = [n.get("url") for n in graph if n.get("@id") == base + "#person"]
            if profiles != [career]:
                note(f"Дефект {address}: профиль консультанта требует адреса на языке страницы")
            if section:
                files = [n["url"] for n in graph if n["@type"] == "DigitalDocument"]
                if len(files) != 1 or not (ROOT / files[0].removeprefix(base)).is_file():
                    note(f"Дефект {address}: требуется действующий PDF в разметке резюме")
            else:
                services = {n["url"] for n in graph if n["@type"] == "Service"
                            and n.get("provider") == {"@id": base + "#person"}}
                if services != offers:
                    note(f"Дефект {address}: услуги должны вести на четыре страницы практики")



def check_partner_note(rel, html):
    notes = {"career/index.html": "RocketTech – один из партнёров моей независимой практики",
             "en/career/index.html": "RocketTech is one of my independent consulting partners"}
    # Keep the legacy external links into the home and career anchors working.
    public_copy = re.sub(r' id="(?:case-rockettech-portfolio|experience-rockettech)"', "", html).replace("\u00a0", " ")
    if rel in notes:
        notice = '<p class="career-partner-delivery">' + notes[rel] + '</p>'
        if public_copy.count(notice) != 1:
            note(f"Дефект {rel}: требуется одна справка о партнёре практики")
        public_copy = public_copy.replace(notice, "")
    if re.search(r"rocket[\s-]*tech|rocktech\.me", public_copy, re.I):
        note(f"Дефект {rel}: бренд партнёра вне справки о независимой практике")


def check_public_boundaries(rel, markup):
    doc = Document(markup)
    robots = {v.strip().lower() for n in doc.elements if n.attrs.get("name") == "robots"
              for v in n.attrs.get("content", "").split(",")}
    if not ({"noindex", "none"} & robots):
        note(f"Дефект {rel}: требуется noindex на служебной странице")
    if rel == "oferta.html":
        # Plain HTML text may place whitespace or markup between the label and its value.
        body = re.sub(r"<[^>]+>", " ", markup).replace("&nbsp;", " ")
        if re.search(r"(?<!\d)\d(?:[\s-]*\d){19}(?!\d)|\bБИК\s*[:№]?\s*\d[\d\s-]{7,}\d", body, re.I):
            note("Дефект оферты: платёжные реквизиты в публичном тексте")


for rel in ("oferta.html", "privacy.html", "og-card.html", "og-card-en.html"):
    check_public_boundaries(rel, read(rel))
if (ROOT / "files/CV_Babadzhanyan_RU_2026-10.pdf").read_bytes() != (ROOT / "files/CV_Babadzhanyan_RU.pdf").read_bytes():
    note("Дефект исторического адреса резюме: требуется текущая русская версия PDF")

check_search_pages()
def check_samples():
    paths = ROOT / "files/examples"
    if len(SHEETS) != 8:
        note("Требуется восемь учебных примеров")
    for lang in ("ru", "en"):
        prefix = "" if lang == "ru" else "en/"
        index = read(prefix + "index.html")
        if index.count('data-placement="home-book"') != 1 or f'files/examples/examples-{lang}.pdf' not in index:
            note(f"Дефект {lang}: проверьте сборник примеров")
        if index.count('class="example-row"') != len(SHEETS) or 'href="#how"' not in index:
            note(f"Дефект {lang}: проверьте вход в примеры и число задач")
        home_actions = {a.attrs.get("data-placement"): a.attrs for a in Document(index).elements if a.tag == "a"}
        for key, panel in (("shifts", "shifts"), ("coverage", "overview"), ("decision", "overtime")):
            target = f"blog/hr-analytics/index.html?dashboard={panel}&amp;from=home-{key}"
            button = home_actions.get(f"home-hr-{key}", {})
            url = target.replace("&amp;", "&") + ("&team=0" if key == "coverage" else "")
            if (button.get("href") != url or button.get("data-event") != "sample_open"
                    or f'assets/hr-case/{key}-{lang}.png' not in index or f'id="scene-{key}"' not in index):
                note(f"Дефект {lang}: проверьте экран дашборда {key}")
        for key, draft in SHEETS.items():
            if index.count(f'id="example-{key}"') != 1:
                note(f"Дефект {lang}: требуется одна точка возврата к примеру {key}")
            dest = draft[lang]["url"].split("/portfolio/")[-1]
            page = read(dest + "index.html")
            if not dest.startswith(prefix+"cases/") or page.count('class="work-sample"') != 1:
                note(f"Дефект {dest}: проверьте адрес и пример проекта")
            slug = dest.rstrip("/").split("/")[-1]
            for intent, href in (("project", f"cases/{slug}/#project"), ("lesson", f"services/mentoring/?case={slug}&sheet=1#contact")):
                link = home_actions.get(f"gallery-{key}-{intent}", {})
                if link.get("href") != href or link.get("data-event") != "service_open":
                    note(f"Дефект {lang}: проверьте тему перехода {key} {intent} на главной")
            links = Document(page)
            panel = links.ids.get("project")
            actions = [e.attrs["href"] for group in links.classes("sample-links") for e in group.descendants() if e.tag == "a"]
            if not panel or actions != [f"../../cases/{slug}/#project", f"../../services/mentoring/?case={slug}&sheet=1#contact"]:
                note(f"Дефект {dest}: проверьте тему проекта и занятия в примере")
            for ext in ("pdf","png"):
                name = f"{key}-{lang}.{ext}"
                if not (paths / name).is_file() or f"files/examples/{name}" not in page:
                    note(f"Дефект {dest}: проверьте файл {name}")


check_samples()
check_case_exhibits()
for page in [p for p in ROOT.rglob("*.html") if ".git" not in p.parts]:
    html = page.read_text(encoding="utf-8")
    check_links(ROOT, page, html)
    check_partner_note(page.relative_to(ROOT).as_posix(), html)

if "--self-check" in sys.argv:
    check_typography()
    start = len(defects)
    checked = []

    def detects(label, checker, source, original, replacement, message):
        if original not in source:
            raise AssertionError(f"Самопроверка требует исходный фрагмент: {label}")
        try:
            checker(source.replace(original, replacement, 1))
            if not any(message in msg for msg in defects[start:]):
                raise AssertionError(f"Самопроверка требует обнаружения: {label}")
            checked.append(label)
        finally:
            del defects[start:]

    try:
        special = read("cases/product-mix-margin/index.html")
        special_url = "https://babadzhanyan.github.io/portfolio/cases/product-mix-margin/"
        margin_check = lambda markup: check_enquiry_links(Document(markup), special_url)
        detects("потеря темы письма", margin_check, special, "?subject=", "?topic=", "одно письмо с темой")
        detects("дубль Telegram", margin_check, special, "mailto:", "https://t.me/", "уникальное действие Telegram")
        detects("подмена услуги", margin_check, special, "../../services/efficiency/", "../../services/deals/", "переход к услуге кейса")
        coach = read("en/services/mentoring/index.html")
        coach_check = lambda markup: check_enquiry_links(Document(markup), "services/mentoring/", coaching=True)
        detects("дата курса", coach_check, coach, "School of Finance", "School of Finance 2000", "документах об обучении")
        detects("документ на месте знака школы", coach_check, coach, "logos/experts.svg", "sample.jpg", "документах об обучении")
        detects("публичная запись о направлении", coach_check, coach, 'id="training"', 'id="other"', "направления в окне")
        detects("потеря листа атласа", coach_check, coach, 'data-page="', 'data-missing="', "четыре учебных листа")
        detects("русский лист в английском атласе", coach_check, coach, 'data-page="../../../img/en/atlas-brief.png"',
                'data-page="../../../img/atlas-brief.png"', "четыре учебных листа")
        detects("потеря темы занятия", margin_check, special, 'data-placement="case-mentoring" href="../../services/mentoring/?case=', 'data-placement="case-mentoring" href="../../services/mentoring/?other=', "к занятию")
        detects("пустое письмо", coach_check, coach, "&amp;body=", "&amp;other=", "черновик письма")
        detects("потеря списка тем", coach_check, coach, 'id="coaching-topics"', 'id="other"', "темы занятий")
        detects("потеря сценария", coach_check, coach, 'class="payback-row"', 'class="row"', "сравнения двух сценариев")
        detects("потеря примера", coach_check, coach, 'href="#example"', 'href="#other"', "переходы к примеру")
        alternate = '<meta property="og:locale:alternate" content="ru_RU"/>'
        detects("дубль языка Open Graph", lambda markup: check_locales("en/index.html", Document(markup)),
                en, alternate, alternate + '<meta content="ru_RU" property="og:locale:alternate"/>', "один og:locale:alternate")
        for blog in (p for p in PAGES if p.removeprefix("en/").startswith("blog/")):
            detects("событие блога", lambda markup: check_blog_contact(Document(markup), blog),
                    read(blog), 'data-event="cta_click"', '', "кнопка блога")
            detects("пустой диалог", lambda markup: check_blog_contact(Document(markup), blog),
                    read(blog), "kostya_younker?text=", "kostya_younker?", "черновик блога")
        for prefix in ("", "en/"):
            margin = read(prefix + case_path(SPECIAL) + "index.html")
            url = next(n.attrs["href"] for n in Document(margin).elements if n.attrs.get("rel") == "canonical")
            work_id = url.removesuffix(case_path(SPECIAL)) + "#" + SPECIAL
            inspect_margin = lambda markup: check_case_metadata(Document(markup), url, work_id)
            detects("идентификатор кейса", inspect_margin, margin, work_id, url + "#article", "идентификатор кейса")
            title = next(n.text() for n in Document(margin).elements if n.tag == "h1")
            detects("название проекта в черновике", inspect_margin, margin,
                    quote(title, safe=""), "", "консультация требует названия")
            for resource in ("favicon.ico", "pnl-case.css"):
                detects("устаревшая версия ресурса", inspect_margin, margin,
                        resource + "?v=" + declared_version, resource + "?v=0", "ресурсы кейса")
        editorial = '<article class="case-study"><h1>Project</h1><p class="case-study-summary">Outcome</p><section><p>Action</p></section></article>'
        case_html = read("cases/nationwide-price-monitoring/index.html")
        case_check = lambda markup: check_case_summary(Document(markup), "cases/nationwide-price-monitoring/index.html")
        detects("пропуск задачи STAR", case_check, case_html, "<dt>Задача</dt>", "<span>Задача</span>", "три смысловые пары")
        detects("повтор заголовка в сниппете", case_check, case_html, '<meta name="description" content="',
                '<meta name="description" content="Повтор заголовка. ', "один авторский результат")
        detects("бренд партнёра в метаданных", lambda markup: check_partner_note("index.html", markup),
                '<meta name="description" content="Practice">', "Practice", "With RocketTech", "бренд партнёра вне справки")
        detects("дубль вывода", lambda markup: check_case_summary(Document(markup), "case"), editorial,
                ">Action<", ">Outcome<", "повтор текста")
        metric = "≈ $1m"
        caption = "combined project portfolio value across the practice"
        def proof(value):
            fig = Document(f'<figure class="service-evidence"><strong>{metric}</strong><figcaption>{value}</figcaption></figure>')
            check_portfolio_metric("en", {"metric": metric, "caption": value}, fig)
        detects("отнесение портфеля к одному клиенту", proof, caption, caption, "value for one client", "ко всей независимой практике")
        home = lambda source: check_home("index.html", source)
        detects("каналы проекта", home, ru, 'data-draft="consultation" data-channel="email"', 'data-draft="other"', "два канала")
        detects("черновик контакта", home, ru, 'data-placement="final" href="https://t.me/kostya_younker?text=', 'data-placement="final" href="https://t.me/kostya_younker?other=', "черновик обращения")
        detects("переход к занятию", home, ru, 'id="mentoring"', 'id="other"', "кнопка менторства")
        career = lambda source: check_career("career/index.html", source)
        career_html = read("career/index.html")
        restriction = lambda markup: check_public_boundaries("oferta.html", markup)
        sample = '<meta name="robots" content="noindex"><p>Документ</p>'
        detects("индексация служебного документа", restriction, sample, "noindex", "index", "требуется noindex")
        detects("публичный банковский счёт", restriction, sample, "Документ", "0" * 20, "платёжные реквизиты")
        detects("публичный БИК", restriction, sample, "Документ", "БИК: " + "0" * 9, "платёжные реквизиты")
        title_span = '<span class="section-title-text">'
        for label, checker, source in (("главная", home, ru), ("резюме", career, career_html)):
            detects(f"номер раздела ({label})", checker, source, title_span,
                    '<span aria-hidden="true" class="section-number">3</span>' + title_span,
                    "декоративный номер раздела")
        detects("дублирование части проекта", home, ru, 'data-parent-case="case-rocket-it-strategy"', '', "связи с основным проектом")
        detects("глагол в заголовке", home, ru, 'class="case-title">', 'class="case-title">Руковожу ', "именные названия")
        detects("потеря кейса", home, ru, 'class="case-card', 'class="removed-card', f"получено {len(CASE_IDS) - 1}")
        detects("потеря адреса кейса", home, ru, 'id="case-fmcg-buy-side"', 'id="removed-case"', "case-fmcg-buy-side")
        detects("потеря направления", home, ru, 'data-stream="strategy"', 'data-removed="strategy"', "четыре направления")
        detects("исключительный выбор направления", home, ru, 'aria-pressed="false"', 'aria-selected="false"', "кнопку множественного выбора")
        detects("исключительный выбор отрасли", home, ru, 'type="checkbox"', 'type="radio"', "именованный флажок")
        strategy_count = re.search(r'data-stream="strategy"[^>]*>.*?(class="stream-tab-count">\d+)', ru, re.S)
        if not strategy_count:
            raise AssertionError("Самопроверка требует счётчик направления strategy")
        detects("расхождение счётчика", home, ru, strategy_count.group(1), 'class="stream-tab-count">999', "счётчик направления strategy")
        detects("потеря исторического адреса", home, ru, 'data-case-target="case-rocket-data"', 'data-case-target="missing"', f"{len(ALIASES)} согласованных переходов")
        detects("потеря отрасли кейса", home, ru, 'data-industries="manufacturing"', 'data-industries="missing"', "требует отрасли из каталога")
        detects("потеря поля ситуации", home, ru, 'class="fact fact--situation"', 'class="fact fact--removed"', "единственное поле fact--situation")
        detects("потеря материалов заказчика", home, ru, 'class="fact fact--artifacts"', 'class="fact fact--removed"', "единственное поле fact--artifacts")
        detects("потеря команды проекта", home, ru, 'class="fact fact--team"', 'class="fact fact--removed"', "единственное поле fact--team")
        detects("потеря собственной роли", home, ru, 'class="case-team-own"', 'class="removed-role"', "собственную ответственность автора")
        detects("потеря подробных материалов", home, ru, 'case-artifact-list case-artifact-list--detailed', 'case-artifact-list', "подробный состав материалов")
        material_description = re.search(r'<p class="artifact-purpose">.*?</p>', ru, re.S)
        if not material_description:
            raise AssertionError("Самопроверка требует описание материала")
        detects("пустое описание материала", home, ru, material_description.group(0), '<p class="artifact-purpose"></p>', "требует описание")
        detects("потеря состава материала", home, ru, 'class="artifact-components"', 'class="removed-components"', "требует состав")
        detects("потеря применения материала", home, ru, 'class="artifact-purpose"', 'class="removed-purpose"', "требует описание применения")
        detects("потеря блока структуры кейса", home, ru, 'project-facts project-facts--star', 'project-facts', "единый блок project-facts--star")
        situation_title = re.search(r'<div class="fact fact--situation">(<dt>.*?</dt>)', ru, re.S)
        if not situation_title:
            raise AssertionError("Самопроверка требует заголовок ситуации")
        detects("пустой заголовок поля", home, ru, situation_title.group(1), '<dt></dt>', "требует заполненный dt")
        situation = re.search(r'(<div class="fact fact--situation"><dt>.*?</dt><dd>).*?(</dd>)', ru, re.S)
        if not situation:
            raise AssertionError("Самопроверка требует исходное поле ситуации")
        detects("пустое содержание поля", home, ru, situation.group(0),
                situation.group(1) + situation.group(2), "требует заполненный dd")
        first_fields = re.search(r'(<div class="fact fact--situation">.*?</div>)(<div class="fact fact--task">.*?</div>)', ru, re.S)
        if not first_fields:
            raise AssertionError("Самопроверка требует исходный порядок полей")
        detects("нарушение порядка полей", home, ru, first_fields.group(0),
                first_fields.group(2) + first_fields.group(1), "требует порядок ситуация, задача, действия, результат")
        detects("потеря этапа карьеры", career, career_html, 'class="path-item ', 'class="removed-item ', "шесть этапов")
        detects("потеря мандата", career, career_html, 'class="path-mandate"', 'class="removed-mandate"', "описание мандата")
        detects("потеря результата", career, career_html, 'class="career-result-copy"', 'class="removed-result"', "действие и результат")
        detects("потеря выбранной ссылки этапа", career, career_html, 'class="career-result-row"', 'class="removed-row"', "выбранные примеры")
        detects("потеря выбранного проекта", career, career_html, 'class="career-project-card"', 'class="removed-card"', "четыре выбранных проекта")
        detects("потеря перехода в полный каталог", career, career_html, '../index.html#services', '../index.html#contact', "полный каталог")
        detects("потеря карточки навыков", career, career_html, 'class="skill-card', 'class="removed-skill', "три карточки навыков")
        detects("видимая библиотека", career, career_html, 'class="case-library" hidden="True"', 'class="case-library"', "скрытую библиотеку")
        detects("переход с карьеры на другую страницу", career, career_html, 'href="#case-glonass-office"', 'href="../#case-glonass-office"', "на текущей странице")
        detects("потеря заголовка окна", career, career_html, '<dialog aria-labelledby="caseModalTitle"', '<dialog aria-labelledby="missingTitle"', "с собственным заголовком")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            page = root / "index.html"
            page.write_text('<a href="missing.html">Переход</a>', encoding="utf-8")
            check_links(root, page, page.read_text(encoding="utf-8"))
            if not any("missing.html" in msg for msg in defects[start:]):
                raise AssertionError("Самопроверка требует обнаружения битой ссылки")
            checked.append("битая ссылка")
            del defects[start:]
            page.write_text('<a href="#missing">Переход</a>', encoding="utf-8")
            check_links(root, page, page.read_text(encoding="utf-8"))
            if not any("якорь #missing" in msg for msg in defects[start:]):
                raise AssertionError("Самопроверка требует обнаружения потерянного якоря")
            checked.append("потеря якоря")
    finally:
        del defects[start:]
    print(f"Самопроверка подтвердила обнаружение видов дефектов: {len(checked)}")


rendered_services = subprocess.run([sys.executable, str(ROOT / "build_services.py"), "--check"],
                                   capture_output=True, text=True)
if rendered_services.returncode:
    note(rendered_services.stderr.strip() or "Требуется пересборка страниц услуг")

if defects:
    print("\n".join(defects))
    print(f"\nПроверка выявила дефекты: {len(defects)}")
    sys.exit(1)

print(f"Проверка подтвердила структуру четырёх страниц: по {len(CASE_IDS) - len(PARENT)} проектов, {len(CASE_IDS)} страниц примеров и {len(ALIASES)} исторических адресов, "
      f"каждый кейс содержит ситуацию, задачу, действия, результат и материалы заказчика, "
      f"главные страницы содержат 4 направления и 10 отраслей, карьера содержит 6 этапов и 3 карточки навыков, "
      f"версия ассетов {declared_version}")
