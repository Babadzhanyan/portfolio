"""Illustrate selected decisions using facts already present in the public project cards."""
from html import escape

from price_monitor_exhibit import price_monitor_exhibit

# Short labels keep the same decision legible in the catalogue dialog and on a case page.
PATHWAYS = {
    "case-ai-recruitment": (
        ("Воронка отбора, разработанная за неделю", "Поиск", "Около 30 профильных кандидатов", "Практическая работа", "Единое задание по кадровой аналитике", "Интервью", "Отбор работ по 36 критериям"),
        ("An assessment process built in one week", "Sourcing", "About 30 specialist candidates", "Work sample", "One workforce analytics assignment", "Interviews", "Work assessed against 36 criteria to shortlist candidates")),
    "case-apparel-sell-side": (
        ("Путь от оценки до сделки", "Подготовка", "Оценка бизнеса и материалы для покупателя", "Переговоры", "Цена и условия со стратегическим инвестором", "Закрытие", "Корпоративный договор и договор купли-продажи"),
        ("From valuation to closing", "Preparation", "Valuation and buyer materials", "Negotiation", "Price and terms with a strategic investor", "Closing", "Shareholders’ agreement and sale agreement")),
    "case-fmcg-buy-side": (
        ("Что легло в основу решения о покупке", "Коммерческая проверка", "Экономика завода и допущения покупателя", "Модель сделки", "Денежные потоки, синергии и долговая нагрузка", "Решение", "Одобрение инвестиционного и кредитного комитетов"),
        ("What informed the acquisition decision", "Commercial review", "Plant economics and the buyer’s assumptions", "Deal model", "Cash flows, synergies and debt capacity", "Decision", "Investment and credit committee approval")),
    "case-steel-transformation": (
        ("Как команда управляла выпуском", "Факторы выпуска", "Дерево производственных показателей", "Ежедневный контроль", "Производственные данные для акционеров", "Работа над отклонениями", "Проектный офис и портфель инициатив"),
        ("How the team managed output", "Output drivers", "A tree of production metrics", "Daily review", "Production reporting for shareholders", "Action on variances", "A project office and portfolio of initiatives")),
    "case-rocket-ai-1c": (
        ("Проверка карточки товара", "Черновик", "Внутренняя языковая модель готовит карточку для 1С", "Проверка", "Закупщики проверяют карточку на рабочих примерах", "Доработка", "Разработчики получают критерии повторной проверки"),
        ("How a product record is checked", "Draft", "An internal language model prepares a record for 1C", "Review", "Procurement staff check it against real examples", "Refinement", "Developers receive criteria for the next test")),
    "case-consumer-buy-side": (
        ("Как покупатель определял цену контроля", "Качество прибыли", "Корректировка разовых факторов", "Диапазон оценки", "Денежные потоки и рыночные мультипликаторы", "Условия цены", "Выплата, привязанная к результату бизнеса"),
        ("How the buyer valued control", "Quality of earnings", "Adjustments for one-off items", "Valuation range", "Cash flows and market multiples", "Price terms", "A payment linked to business performance")),
    "case-rocket-it-strategy": (
        ("Как инициатива попадает в портфель", "Запрос функции", "Цель и владелец ожидаемого эффекта", "Приоритет", "Расчёт экономики и решение о запуске", "Реализация", "Команда доводит решение до приёмки"),
        ("How an initiative enters the portfolio", "Business request", "Objective and owner of the expected benefit", "Priority", "Business case and decision to proceed", "Delivery", "The team takes the solution through acceptance"))
}

# Diagram symbols correspond to the inputs, assessment and output of each decision.
SYMBOLS = (
    '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="M8 2h11a2 2 0 0 1 2 2v11M6 10h7m-7 4h5"/>',
    '<path d="M3 6h18M3 12h18M3 18h18"/><circle cx="8" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="10" cy="18" r="2"/>',
    '<path d="M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h8m-5 7 4 4 9-11"/>'
)


def decision_figure(heading, pairs):
    steps = []
    for symbol, (name, detail) in zip(SYMBOLS, pairs):
        icon = f'<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" focusable="false">{symbol}</svg>'
        steps.append(f'<li>{icon}<b>{escape(name)}</b><small>{escape(detail)}</small></li>')
    return f'<figure class="case-exhibit"><figcaption>{escape(heading)}</figcaption><ol role="list">{"".join(steps)}</ol></figure>'


def distribution_figure(lang):
    if lang == "en":
        heading = "What drove the choice of distribution channel?"
        supply, demand = "Supply routes", "Market demand"
        origins, domestic = ("China", "Poland"), "Russia"
        gain, interpretation = "Up to 10 pp", "Potential increase in the distribution margin under the recommended model"
    else:
        heading = "От чего зависел выбор канала дистрибуции"
        supply, demand = "Поставки", "Рынок сбыта"
        origins, domestic = ("Китай", "Польша"), "Россия"
        gain, interpretation = "До 10 п. п.", "Расчётный прирост маржи дистрибуции при выбранной модели"

    routes = ''.join(f'<li>{name}</li>' for name in origins)
    return (
        '<figure class="case-exhibit distribution-figure">'
        f'<figcaption>{heading}</figcaption><div class="distribution-layout">'
        f'<div class="distribution-routes"><small class="distribution-supply-label">{supply}</small>'
        f'<ul role="list" class="distribution-origins">{routes}</ul>'
        '<svg class="distribution-merge" viewBox="0 0 48 64" preserveAspectRatio="none" '
        'width="48" height="64" aria-hidden="true" focusable="false">'
        '<path d="M1 13C22 13 17 32 31 32H45M1 51C22 51 17 32 31 32"/>'
        '<circle cx="44" cy="32" r="2.5"/></svg>'
        f'<small class="distribution-market-label">{demand}</small><b class="distribution-market">{domestic}</b></div>'
        '<div class="distribution-outcome">'
        f'<b>{gain}</b><small>{interpretation}</small></div></div></figure>'
    )


def case_exhibit(key, lang):
    if key == "case-nationwide-price-monitoring":
        return price_monitor_exhibit(lang)
    if key == "case-agri-market-model":
        return distribution_figure(lang)
    en = lang == "en"
    if key in PATHWAYS:
        heading, *labels = PATHWAYS[key][int(en)]
        return decision_figure(heading, zip(labels[::2], labels[1::2]))
    if key == "case-yandex-client-development":
        heading = "Sales plan attainment" if en else "Выполнение плана продаж"
        labels = ("Programme clients", "Comparison group") if en else ("Клиенты программы", "Группа сравнения")
        values, ceiling, unit = (130, 115), 150, "%"
        axis = "Scale: 0 to 150%" if en else "Шкала от 0 до 150%"
    elif key == "case-b2b-saas":
        heading = "Revenue ambition approved by shareholders, USD million" if en else "Цель по выручке, утверждённая акционерами, млн долларов"
        labels = ("Baseline", "2030 target") if en else ("Стартовая выручка", "Цель на 2030 год")
        values, ceiling, unit = (24, 120), 120, ""
        axis = "Scale: 0 to 120 USD million" if en else "Шкала от 0 до 120 млн долларов"
    elif key == "case-glonass-strategy":
        heading = "EBITDA target in the diversification strategy" if en else "Цель по EBITDA в стратегии диверсификации"
        labels = ("Starting EBITDA", "Year five target") if en else ("Исходная EBITDA", "Цель через пять лет")
        values, ceiling, unit = (1, 3), 3, "×"
        axis = "Relative to starting EBITDA (1×)" if en else "За единицу принята исходная EBITDA"
    else:
        return ""
    bars = []
    for index, (label, value) in enumerate(zip(labels, values)):
        variant = ' class="case-target"' if key in ("case-b2b-saas", "case-glonass-strategy") and index == 1 else ''
        bars.append(f'<li{variant}><b>{label}</b><div class="case-scale" aria-hidden="true"><i style="width:{100 * value / ceiling:.2f}%"></i></div><em>{value}{unit}</em></li>')
    return f'<figure class="case-exhibit case-comparison"><figcaption>{heading}</figcaption><ul role="list">{"".join(bars)}</ul><small class="case-axis">{axis}</small></figure>'
