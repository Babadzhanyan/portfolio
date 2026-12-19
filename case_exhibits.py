"""Illustrate selected decisions using facts already present in the public project cards."""
from html import escape

from price_monitor_exhibit import price_monitor_exhibit

# Short labels keep the same decision legible in the catalogue dialog and on a case page.
PATHWAYS = {
    "case-uzbek-bank-kpi": (
        ("Как банк отслеживает отклонения", "Цель банка", "Какие показатели определяют результат", "22 направления", "Какой вклад даёт каждое подразделение", "Единый отчёт", "Где факт расходится с планом"),
        ("How the bank tracks performance", "Bank goals", "Which measures drive results", "22 business lines", "How each unit contributes", "One report", "Where performance differs from plan")),
    "case-taxi-launch-model": (
        ("Как условия для водителя влияют на парк", "Условия работы", "Варианты вознаграждения водителя", "Одна поездка", "Выручка и затраты на поездку", "Весь парк", "Объём поездок и расходы парка"),
        ("How driver pay affects fleet economics", "Driver incentives", "Alternative pay structures", "One trip", "Revenue and cost per trip", "Fleet", "Trip volume and operating costs")),
    "case-yandex-sales-efficiency": (
        ("Расчётный сценарий роста продаж", "Масштаб аудита", "Более 70 продавцов", "Время вне продаж", "Снижение доли на 10 п. п.", "Потенциал выручки", "Рост на 2,5%, или $30 млн в год"),
        ("Modelled sales growth scenario", "Time audit", "More than 70 salespeople", "Time outside sales", "Share falls by 10 percentage points", "Revenue potential", "2.5% growth, or $30m a year")),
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

# Three 24-unit line drawings per case, shared by both languages and all surfaces.
SYMBOLS = {
    "case-uzbek-bank-kpi": (
        "M2 9l10-6 10 6H2Zm2 11h16M6 12v5m6-5v5m6-5v5",
        "M9 3h6v5H9ZM12 8v5M5 16v-3h14v3M2 16h6v5H2Zm14 0h6v5h-6Z",
        "M3 4h18v16H3ZM7 15l3-4 3 2 4-5M7 8h1"),
    "case-taxi-launch-model": (
        "M3 6h18v13H3ZM8 10h8m-8 5h4m4 0h1",
        "M4 10l2-6h12l2 6m-15 8v2m14-2v2M3 10h18v8H3ZM6 14h2m8 0h2",
        "M3 7l2-4h13l2 4M2 8h19v4H2ZM5 16l2-3h11l2 3M4 16h18v5H4ZM7 19h1m10 0h1"),
    "case-yandex-sales-efficiency": (
        "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 6v6l4 2",
        "M3 5h18v5H3ZM3 14h12v5H3Z",
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5"),
    "case-ai-recruitment": (
        "M16.5 16.5 22 22M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM12 8a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM6 14q4-5 8 0",
        "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2ZM4 8h16M8 17v-3m4 3v-6m4 6v-4",
        "M19 3H5a3 3 0 0 0-3 3v8a3 3 0 0 0 3 3h2v4l5-4h7a3 3 0 0 0 3-3V6a3 3 0 0 0-3-3ZM7 8h10M7 12h6"),
    "case-apparel-sell-side": (
        "M9 3h10q2 0 2 2v10M5 6h10q2 0 2 2v11q0 2-2 2H5q-2 0-2-2V8q0-2 2-2ZM7 11h6m-6 5h4",
        "M4 3h10q2 0 2 2v5q0 2-2 2H9l-4 3v-3H4q-2 0-2-2V5q0-2 2-2ZM19 8h1q2 0 2 2v6q0 2-2 2h-1v3l-4-3h-4q-2 0-2-2v-1",
        "M18 14v6q0 1-1 1H4q-1 0-1-1V4q0-1 1-1h9M6 8h4m-4 4h2M10 16l1-4 8-8 3 3-8 8-4 1Zm7-10 3 3M6 18h6"),
    "case-fmcg-buy-side": (
        "M2 21V10l7-4v5l6-4v5h2l1-9h3l1 18ZM6 16h1m4 0h1m4 0h1",
        "M6 2h12q2 0 2 2v16q0 2-2 2H6q-2 0-2-2V4q0-2 2-2ZM8 6h8v3H8ZM8 13h.1m3.9 0h.1m3.9 0v5m-8 0h.1m3.9 0h.1",
        "M12 2q4 3 8 3v7q0 6-8 10-8-4-8-10V5q4 0 8-3Zm-4 10 3 3 5-6"),
    "case-steel-transformation": (
        "M9 2h6v5H9ZM12 7v5m-7 4v-4h14v4M2 16h6v5H2Zm14 0h6v5h-6Z",
        "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM8 2v5m8-5v5M3 10h18M6 17l4-3 3 2 5-3",
        "M4 3h16q2 0 2 2v14q0 2-2 2H4q-2 0-2-2V5q0-2 2-2ZM7 8v8m5-8v4m5-4v6"),
    "case-rocket-ai-1c": (
        "M3 3h9l10 10-9 9L3 12ZM9 8a1 1 0 1 1-2 0 1 1 0 0 1 2 0ZM11 15l4-4",
        "M7 5H5q-1 0-1 1v14q0 2 2 2h12q2 0 2-2V6q0-1-1-1h-2M8 2h8v5H8Zm0 12 3 3 5-6",
        "M3 6h4m4 0h10M3 12h10m4 0h4M3 18h6m4 0h8M11 6a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm6 6a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm-4 6a2 2 0 1 1-4 0 2 2 0 0 1 4 0Z"),
    "case-consumer-buy-side": (
        "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M6 11l3-3 2 3 3-2",
        "M12 2v19M5 6h14M5 6 2 14q3 4 6 0ZM19 6l-3 8q3 4 6 0ZM2 14h6m8 0h6M7 21h10",
        "M3 8h17q2 0 2 2v9q0 2-2 2H5q-2 0-2-2V7q0-2 2-2l12-3v6m5 5h-6q-2 2 0 4h6"),
    "case-rocket-it-strategy": (
        "M21 12a9 9 0 1 1-9-9m5 9a5 5 0 1 1-5-5m0 5 9-9m-4 0v4h4",
        "M3 20V4m0 16h18M7 15l5-6 3 3 6-8m-5 0h5v5",
        "M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h8m-5 7 4 4 9-11"),
}


def decision_figure(key, heading, pairs):
    steps = []
    for path, (name, detail) in zip(SYMBOLS[key], pairs):
        icon = f'<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" focusable="false"><path d="{path}" fill="none"/></svg>'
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
        return decision_figure(key, heading, zip(labels[::2], labels[1::2]))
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
