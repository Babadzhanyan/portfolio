"""Project visuals and examples of how to test the decisions in each case."""
from html import escape

from price_monitor_exhibit import price_monitor_exhibit

# Equivalent labels for the catalogue and article. In formulae the operator is read aloud.
PATHWAYS = {
    "case-rocket-data": (
        ("Какая сумма попадает в отчёт", "Первичный документ", "Сумма закупки в 1С", "Набор данных", "Строки документа после загрузки", "Контроль", "Сумма и число документов за период"),
        ("Tracing a purchase to the report", "Source record", "Purchase amount in 1C", "Dataset", "Imported line items", "Reconciliation", "Period totals and document counts")),
    "case-defi-fundraising": (
        ("Как выбрать инвесторов для переговоров", "Портфель фонда", "Опыт в отрасли и стране", "Первая инвестиция", "Стадия проекта на дату входа", "Контакт", "Фонды с похожими сделками"),
        ("Finding relevant investors", "Fund portfolio", "Sector and country experience", "First investment", "Company stage at entry", "Outreach", "Funds with comparable deals")),
    "case-development-financial-model": (
        ("Потребность в деньгах по месяцам", "Выплаты", "С начала проекта", "Минус | Поступления", "На ту же дату", "Равно | Дефицит средств", "Пик задаёт объём финансирования"),
        ("Monthly funding requirement", "Payments", "Cumulative project outflows", "Minus | Receipts", "Cumulative inflows to the same date", "Equals | Cash gap", "The peak determines funding needs")),
    "case-hotel-valuation": (
        ("Из чего складывается бюджет строительства", "Объём работ", "По каждой позиции сметы", "Умножить на | Расценка", "За одну и ту же единицу", "Равно | Стоимость работ", "Сумма позиций даёт бюджет"),
        ("How to build a construction budget", "Quantity", "Measured for each item", "Times | Unit rate", "Price per matching unit", "Equals | Item cost", "The sum of items gives the budget")),
    "case-warehouse-sublease-model": (
        ("Порог окупаемости субаренды", "Постоянные расходы", "За один месяц", "Разделить на | Маржа с 1 м²", "Ставка за вычетом переменных затрат", "Равно | Площадь для покрытия затрат", "Сравнить с доступной площадью"),
        ("Subletting break-even point", "Fixed costs", "Total per month", "Divided by | Contribution per m²", "Rent less variable costs per month", "Equals | Break-even area", "Compare with available space")),
    "case-glonass-international": (
        ("Что меняется при выходе на другой рынок", "Условия страны", "Как устроена закупка", "Покупатель", "Какая задача требует решения", "Предложение", "Состав услуги и условия поставки"),
        ("Adapting an offer to a new market", "Local market", "How procurement works", "Buyer", "Problem the customer wants solved", "Proposal", "Service scope and terms of supply")),
    "case-glonass-logistics": (
        ("Один рейс в цифровом сервисе", "Подбор перевозчика", "Заявка на перевозку", "В пути", "Местоположение и статус груза", "Обмен документами", "Данные согласованной перевозки"),
        ("One shipment in the proposed service", "Carrier selection", "Shipment request", "In transit", "Location and shipment status", "Documentation", "Details from the confirmed booking")),
    "case-glonass-satellite": (
        ("Как проверить цель по выручке от спутниковой связи", "Платный объём", "По одному сегменту лесной отрасли", "Умножить на | Тариф", "За ту же единицу услуги", "Равно | Выручка сегмента", "Сумма по сегментам для сравнения с целью"),
        ("Testing the satellite revenue target", "Paid usage", "For one forestry segment", "Times | Rate", "Per unit of service", "Equals | Segment revenue", "Add segments to compare with the target")),
    "case-glonass-uav": (
        ("Как оценить рынок мониторинга полётов", "Сценарии полётов", "Кто и где запускает беспилотники", "Доступный рынок", "Рейсы с учётом ограничений", "Платный спрос", "Кто оплатит мониторинг и на каких условиях"),
        ("Sizing the flight monitoring market", "Flight patterns", "Who operates drones and where", "Addressable market", "Flights allowed under applicable rules", "Paying customers", "Who would pay for monitoring and on what terms")),
    "case-mos-product-funnel": (
        ("Что показывает воронка сервиса", "Источник", "Откуда пришёл пользователь", "Шаг", "Сколько человек начали действие", "Переход", "Какая доля дошла до следующего этапа"),
        ("Reading a service funnel", "Source", "Where visitors came from", "Step", "How many users started an action", "Progression", "Share who reached the next step")),
    "case-video-streaming-product-strategy": (
        ("Как сопоставить опыт зрителей", "Задача", "Посмотреть выбранный фильм", "Поиск", "Действия до начала просмотра", "Результат теста", "Доля зрителей, успевших запустить фильм"),
        ("Comparing the viewing experience", "Goal", "Watch a chosen film", "Search", "Actions before playback", "Test metric", "Share of viewers who start the film in time")),
    "case-yandex-sales": (
        ("Как выбирать клиентов для разбора продаж", "План", "Цель по рекламодателю", "Факт", "Вклад клиента в отклонение", "Разбор с руководителем", "Предложение и ответственный менеджер"),
        ("Choosing accounts for a sales review", "Plan", "Advertiser sales target", "Actual sales", "Account contribution to the gap", "Review with the sales lead", "Offer and responsible account manager")),
    "case-rocket-online": (
        ("Как сбой в магазине попадает в план работ", "Заказ", "На каком шаге остановилась покупка", "Причина", "Сайт, внутренняя система или процесс", "Приоритет", "Заказы под риском и связи между задачами"),
        ("From a failed order to the delivery plan", "Order", "Where the purchase stopped", "Cause", "Website, internal system or process", "Priority", "Orders at risk and dependencies between fixes")),
    "case-bakery-distributor-bi": (
        ("Два фактора объёма продаж за период", "Активные точки", "Сделали хотя бы одну покупку", "Умножить на | Объём на точку", "Среднее по активным точкам", "Равно | Объём продаж", "Итог по сети дистрибуции"),
        ("Two drivers of volume for a given period", "Active outlets", "At least one purchase", "Times | Volume per outlet", "Average across active outlets", "Equals | Total volume", "Across the distribution network")),
    "case-boutique-competitive-research": (
        ("Как сравнить предложения консультантов", "Запрос клиента", "Одно решение для сравнения", "Результат работы", "Какие материалы получает заказчик", "Ценность отличия", "За что клиент готов доплатить"),
        ("Comparing consulting proposals", "Client brief", "One decision shared by all proposals", "Deliverables", "What the client receives", "Value of the difference", "What the client would pay extra for")),
    "case-kazakhstan-media-bi": (
        ("Вклад сегмента в изменение продаж", "Продажи сегмента", "Текущий период", "Минус | База сравнения", "Продажи за сопоставимый период", "Равно | Изменение", "Сумма по сегментам даёт итог холдинга"),
        ("How a segment contributes to sales growth", "Segment sales", "Current period", "Minus | Baseline", "Sales in a comparable period", "Equals | Change", "Sum across segments for the group total")),
    "case-middle-east-sustainability": (
        ("Логика выбора инвестиционных приоритетов", "Цель эмирата", "Какое изменение важно получить", "Сценарии", "Динамика показателя с проектом и по базовому прогнозу", "Сравнение", "Эффект на единицу вложений по одной цели"),
        ("Setting investment priorities", "Emirate objective", "Which outcome matters", "Scenarios", "Forecast with the project and under the baseline", "Comparison", "Impact per unit invested against the same goal")),
    "case-bank-lean-construction": (
        ("Экономика перехода на бережливое строительство", "Выгода банка", "Снижение затрат по условиям договора", "Минус | Расходы на переход", "Обучение и изменение процессов", "Равно | Чистый эффект", "За один и тот же срок"),
        ("The economics of lean construction", "Bank savings", "Cost reductions retained under the contract", "Minus | Transition costs", "Training and process changes", "Equals | Net benefit", "Measured over the same period")),
    "case-coal-fleet-efficiency": (
        ("Использование технически готовых машин", "Часы работы", "Время выполнения заданий", "Разделить на | Доступные часы", "Время в исправном состоянии", "Равно | Коэффициент использования", "Сравнить машины одного класса"),
        ("Fleet utilisation while available", "Operating hours", "Time spent on assigned work", "Divided by | Available hours", "Time in working order", "Equals | Utilisation rate", "Compare vehicles of the same class")),
    "case-pulp-hse-workforce": (
        ("Расчёт штата после цифровизации", "Оставшаяся работа", "Часы за год с учётом экономии", "Разделить на | Расчётный фонд", "Рабочие часы одного специалиста за год", "Равно | Потребность в ставках", "Дополнительно проверить покрытие смен"),
        ("Staffing after digitisation", "Remaining work", "Annual hours after time savings", "Divided by | Capacity per employee", "Productive hours per year", "Equals | Full-time equivalents", "Also check minimum shift coverage")),
    "case-qsr-customer-experience": (
        ("Что видит гость от заказа до выдачи", "Заказ", "Как выбрать и подтвердить покупку", "Ожидание", "Где узнать о готовности", "Выдача", "Как найти свой заказ"),
        ("From order to collection", "Ordering", "How guests choose and confirm a meal", "Waiting", "How they learn the order is ready", "Collection", "How they identify their order")),
    "case-regional-transport-strategy": (
        ("Сравнение поездок между одними остановками", "Ожидание", "От готовности выехать до посадки", "Плюс | Поездка", "Включая заезды по пути", "Равно | Общее время", "Сравнить обычный и гибкий маршруты"),
        ("Comparing trips between the same stops", "Wait", "From being ready to boarding", "Plus | Ride", "Including extra stops", "Equals | Total time", "Compare fixed and on-demand routes")),
    "case-telecom-analyst-training": (
        ("Пример проверки задания в Power BI", "Данные", "Единый набор для всех участников", "Отчёт", "Общий итог и разбивка по регионам", "Проверка", "Как меняется сумма при выборе региона"),
        ("A sample Power BI assessment", "Data", "The same dataset for every learner", "Report", "Total and regional breakdown", "Validation", "How the value changes when a region is selected")),
    "case-uzbek-bank-kpi": (
        ("Как банк отслеживает отклонения", "Цель банка", "Какие показатели определяют результат", "22 направления", "Какой вклад даёт каждое подразделение", "Единый отчёт", "Где факт расходится с планом"),
        ("How the bank tracks performance", "Bank goals", "Which measures drive results", "22 business lines", "How each unit contributes", "One report", "Where performance differs from plan")),
    "case-taxi-launch-model": (
        ("Как условия для водителя влияют на парк", "Условия работы", "Варианты вознаграждения водителя", "Одна поездка", "Выручка и затраты на поездку", "Весь парк", "Объём поездок и расходы парка"),
        ("How driver pay affects fleet economics", "Driver incentives", "Alternative pay structures", "One trip", "Revenue and cost per trip", "Fleet", "Trip volume and operating costs")),
    "case-yandex-sales-efficiency": (
        ("Расчётный сценарий роста продаж", "Охват программы", "Более 70 сотрудников", "Время вне продаж", "Снижение доли на 10 процентных пунктов", "Потенциал выручки", "Рост на 2,5%, или $30 млн в год"),
        ("Modelled sales growth scenario", "Programme scope", "70+ employees", "Time outside sales", "Share falls by 10 percentage points", "Revenue potential", "2.5% growth, or $30m a year")),
    "case-ai-recruitment": (
        ("Воронка отбора, разработанная за неделю", "Поиск", "30 профильных кандидатов", "Практическая работа", "Единое задание по кадровой аналитике", "Интервью", "Отбор работ по 36 критериям"),
        ("An assessment process built in one week", "Sourcing", "30 specialist candidates", "Work sample", "One workforce analytics assignment", "Interviews", "Work assessed against 36 criteria to shortlist candidates")),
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
    "case-rocket-data": (
        "M3 6c0-5 18-5 18 0v12c0 5-18 5-18 0ZM3 6c0 5 18 5 18 0M3 12c0 5 18 5 18 0",
        "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2ZM4 8h16M8 17v-3m4 3v-6m4 6v-4",
        "M7 5H5q-1 0-1 1v14q0 2 2 2h12q2 0 2-2V6q0-1-1-1h-2M8 2h8v5H8Zm0 12 3 3 5-6"),
    "case-defi-fundraising": (
        "M2 9l10-6 10 6H2Zm2 11h16M6 12v5m6-5v5m6-5v5",
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5",
        "M4 3h10q2 0 2 2v5q0 2-2 2H9l-4 3v-3H4q-2 0-2-2V5q0-2 2-2ZM19 8h1q2 0 2 2v6q0 2-2 2h-1v3l-4-3h-4q-2 0-2-2v-1"),
    "case-development-financial-model": (
        "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM8 2v5m8-5v5M3 10h18M6 17l4-3 3 2 5-3",
        "M5 12h14",
        "M4 9h16M4 15h16"),
    "case-hotel-valuation": (
        "M9 3h10q2 0 2 2v10M5 6h10q2 0 2 2v11q0 2-2 2H5q-2 0-2-2V8q0-2 2-2ZM7 11h6m-6 5h4",
        "M6 6l12 12M6 18 18 6",
        "M4 9h16M4 15h16"),
    "case-warehouse-sublease-model": (
        "M2 9l10-6 10 6H2Zm2 11h16M6 12v5m6-5v5m6-5v5",
        "M4 12h16M12 5h.02M12 19h.02",
        "M4 9h16M4 15h16"),
    "case-glonass-international": (
        "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM3 12h18M12 3q8 9 0 18-8-9 0-18Z",
        "M16.5 16.5 22 22M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM12 8a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM6 14q4-5 8 0",
        "M9 3h10q2 0 2 2v10M5 6h10q2 0 2 2v11q0 2-2 2H5q-2 0-2-2V8q0-2 2-2ZM7 11h6m-6 5h4"),
    "case-glonass-logistics": (
        "M2 5h12v12H9m-4 0H2ZM14 9h4l4 5v3h-2m-4 0h-2M9 17a2 2 0 1 0-4 0 2 2 0 0 0 4 0Zm11 0a2 2 0 1 0-4 0 2 2 0 0 0 4 0Z",
        "M19 10q0 4-7 12-7-8-7-12a7 7 0 1 1 14 0Zm-4 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z",
        "M9 3h10q2 0 2 2v10M5 6h10q2 0 2 2v11q0 2-2 2H5q-2 0-2-2V8q0-2 2-2ZM7 11h6m-6 5h4"),
    "case-glonass-satellite": (
        "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM3 12h18M12 3q8 9 0 18-8-9 0-18Z",
        "M6 6l12 12M6 18 18 6",
        "M4 9h16M4 15h16"),
    "case-glonass-uav": (
        "M10 10 5 5m9 5 5-5m-9 9-5 5m9-5 5 5M9 9h6v6H9ZM2 5a3 3 0 1 1 3 3m11-3a3 3 0 1 1 3 3M5 16a3 3 0 1 0 3 3m11-3a3 3 0 1 1-3 3",
        "M7 5H5q-1 0-1 1v14q0 2 2 2h12q2 0 2-2V6q0-1-1-1h-2M8 2h8v5H8Zm0 12 3 3 5-6",
        "M3 8h17q2 0 2 2v9q0 2-2 2H5q-2 0-2-2V7q0-2 2-2l12-3v6m5 5h-6q-2 2 0 4h6"),
    "case-mos-product-funnel": (
        "M3 4h18l-7 9v5l-4 3v-8ZM7 9h10",
        "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2ZM4 8h16M8 17v-3m4 3v-6m4 6v-4",
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5"),
    "case-video-streaming-product-strategy": (
        "M4 4h16q2 0 2 2v10H2V6q0-2 2-2ZM12 16v4m-5 0h10",
        "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M6 11l3-3 2 3 3-2",
        "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM10 8v8l6-4Z"),
    "case-yandex-sales": (
        "M21 12a9 9 0 1 1-9-9m5 9a5 5 0 1 1-5-5m0 5 9-9m-4 0v4h4",
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5",
        "M4 3h10q2 0 2 2v5q0 2-2 2H9l-4 3v-3H4q-2 0-2-2V5q0-2 2-2ZM19 8h1q2 0 2 2v6q0 2-2 2h-1v3l-4-3h-4q-2 0-2-2v-1"),
    "case-rocket-online": (
        "M2 3h3l3 13h11l3-10H6M10 20a1 1 0 1 1-2 0 1 1 0 0 1 2 0Zm10 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z",
        "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM15 15l6 6M6 11l3-3 2 3 3-2",
        "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM8 2v5m8-5v5M3 10h18M6 17l4-3 3 2 5-3"),
    "case-bakery-distributor-bi": (
        "M2 3h3l3 13h11l3-10H6M10 20a1 1 0 1 1-2 0 1 1 0 0 1 2 0Zm10 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z",
        "M6 6l12 12M6 18 18 6",
        "M4 9h16M4 15h16"),
    "case-boutique-competitive-research": (
        "M16.5 16.5 22 22M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM12 8a2 2 0 1 1-4 0 2 2 0 0 1 4 0ZM6 14q4-5 8 0",
        "M9 3h10q2 0 2 2v10M5 6h10q2 0 2 2v11q0 2-2 2H5q-2 0-2-2V8q0-2 2-2ZM7 11h6m-6 5h4",
        "M12 2v19M5 6h14M5 6 2 14q3 4 6 0ZM19 6l-3 8q3 4 6 0ZM2 14h6m8 0h6M7 21h10"),
    "case-kazakhstan-media-bi": (
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5",
        "M5 12h14",
        "M4 9h16M4 15h16"),
    "case-middle-east-sustainability": (
        "M21 12a9 9 0 1 1-9-9m5 9a5 5 0 1 1-5-5m0 5 9-9m-4 0v4h4",
        "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2ZM4 8h16M8 17v-3m4 3v-6m4 6v-4",
        "M12 2v19M5 6h14M5 6 2 14q3 4 6 0ZM19 6l-3 8q3 4 6 0ZM2 14h6m8 0h6M7 21h10"),
    "case-bank-lean-construction": (
        "M3 8h17q2 0 2 2v9q0 2-2 2H5q-2 0-2-2V7q0-2 2-2l12-3v6m5 5h-6q-2 2 0 4h6",
        "M5 12h14",
        "M4 9h16M4 15h16"),
    "case-coal-fleet-efficiency": (
        "M2 5h12v12H9m-4 0H2ZM14 9h4l4 5v3h-2m-4 0h-2M9 17a2 2 0 1 0-4 0 2 2 0 0 0 4 0Zm11 0a2 2 0 1 0-4 0 2 2 0 0 0 4 0Z",
        "M4 12h16M12 5h.02M12 19h.02",
        "M4 9h16M4 15h16"),
    "case-pulp-hse-workforce": (
        "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM8 2v5m8-5v5M3 10h18M6 17l4-3 3 2 5-3",
        "M4 12h16M12 5h.02M12 19h.02",
        "M4 9h16M4 15h16"),
    "case-qsr-customer-experience": (
        "M2 3h3l3 13h11l3-10H6M10 20a1 1 0 1 1-2 0 1 1 0 0 1 2 0Zm10 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z",
        "M4 4h16q2 0 2 2v10H2V6q0-2 2-2ZM12 16v4m-5 0h10",
        "M4 7h16l1 14H3ZM8 10V6a4 4 0 1 1 8 0v4"),
    "case-regional-transport-strategy": (
        "M19 10q0 4-7 12-7-8-7-12a7 7 0 1 1 14 0Zm-4 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z",
        "M4 12h16m-8-8v16",
        "M4 9h16M4 15h16"),
    "case-telecom-analyst-training": (
        "M6 3h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2V5q0-2 2-2ZM4 8h16M8 17v-3m4 3v-6m4 6v-4",
        "M4 3v17h17M8 16v-3m5 3V9m5 7V5",
        "M7 5H5q-1 0-1 1v14q0 2 2 2h12q2 0 2-2V6q0-1-1-1h-2M8 2h8v5H8Zm0 12 3 3 5-6"),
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
        operation, _, name = name.rpartition(' | ')
        description = f'role="img" aria-label="{escape(operation)}" class="formula-sign"' if operation else 'aria-hidden="true"'
        icon = f'<svg viewBox="0 0 24 24" width="26" height="26" {description} focusable="false"><path d="{path}" fill="none"/></svg>'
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
    elif key == "case-yandex-client-portfolios":
        heading = "Segment revenue index" if en else "Индекс выручки сегмента"
        labels = ("Baseline", "After the change") if en else ("База сравнения", "После изменений")
        values, ceiling, unit = (100, 105), 110, ""
        axis = "Baseline = 100. Segment revenue rose by 5%" if en else "За 100 принята исходная выручка. Рост сегмента составил 5%"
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


# Illustrative decision tests, listed in Russian and English.
DECISIONS = {
    "agri-market-model": (
    [
        "Какой маршрут поставок даст дистрибьютору большую маржу при ожидаемом спросе в России?",
        "Связать выручку с объёмом продаж и учесть затраты на закупку и доставку всей партии",
        "Оценить спрос в первую очередь, ведь выручку приносит только проданная часть партии",
        "Сравнить поставки одного товара из Китая и Польши при равном размере партии и одинаковой цене продажи",
        "Учесть выручку от распродажи остатков и расходы на списания. Разделить итоговую прибыль партии на всю её выручку",
        "Выгоду от более низкой закупочной цены могут поглотить расходы на доставку и потери при распродаже остатков",
        "Выбрать маршрут с большей маржой и повторить расчёт при изменении спроса или стоимости доставки"
    ],
    [
        "Which supply route offers the higher distribution margin at expected levels of demand in Russia?",
        "Base revenue on the quantity sold and include the cost of buying and shipping the entire batch",
        "Estimate demand first because only the units sold generate revenue",
        "Compare equal shipments of the same product from China and Poland at the same selling price",
        "Include clearance revenue and write-off costs when closing the batch. Divide batch profit by total batch revenue",
        "Freight costs and clearance discounts can absorb a saving on the purchase price",
        "Choose the route with the higher margin and recalculate if demand or shipping costs change"
    ]),
    "agribusiness-digital-portfolio": (
    [
        "Как распределить время команды между новыми запросами подразделений и приёмкой начатых разработок?",
        "Сгруппировать проекты по стадиям и для каждого указать ожидаемый эффект, оставшиеся затраты и состав команды",
        "Начать с проектов перед приёмкой, чтобы выяснить, сколько работы осталось до запуска",
        "Сверить с руководителем подразделения исходный показатель, цель и условия приёмки каждой разработки",
        "Сравнить эффект за одинаковый срок с затратами до запуска и выявить проекты, которым нужны одни и те же специалисты",
        "При равном эффекте приоритет получает проект, который раньше высвободит нужных другим командам специалистов",
        "Согласовать с ИТ-директором порядок работ и пересмотреть его при изменении сроков приёмки"
    ],
    [
        "How should the team split its time between new requests and signing off work already under way?",
        "Group projects by stage and list the expected benefit, remaining cost and skills each one needs",
        "Start with projects close to sign-off to find out how much work remains before launch",
        "Agree on a baseline, a target and acceptance criteria for each project with the relevant department head",
        "Compare benefits over the same period against remaining costs and check for competing demands on specialists",
        "For comparable returns, favour the project that frees up scarce staff sooner",
        "Agree on the sequence with the IT director and revisit it if sign-off dates change"
    ]),
    "ai-recruitment": (
    [
        "Кого из кандидатов на роль кадрового аналитика пригласить на интервью в первую очередь?",
        "Разобрать, что кандидат указал в резюме, что показал в работе и что стоит уточнить на встрече",
        "Начать с практической работы, чтобы сравнить подходы к одной задаче кадровой службы",
        "Дать кандидатам одинаковые исходные данные и заранее описать требования к расчётам и формату работы",
        "Оценить работы по 36 критериям с учётом их веса и сверить выводы ИИ-агентов с материалами кандидатов",
        "Сверить спорные оценки и первыми пригласить кандидатов с наивысшим взвешенным баллом",
        "Попросить кандидата разобрать один расчёт по шагам и объяснить, как он проверил результат"
    ],
    [
        "Which candidates for the HR analyst role should the team interview first?",
        "Distinguish experience listed on the CV from skills shown in the work sample and note what to ask in person",
        "Start with a common assignment to see how each candidate tackles the same HR problem",
        "Give everyone the same data and specify which calculations to submit and how to present them",
        "Apply 36 weighted criteria and check the AI agents’ findings against each candidate’s own materials",
        "Review disputed scores, then invite the candidates with the highest weighted scores first",
        "Ask the candidate to walk through one calculation and explain how they checked the result"
    ]),
    "apparel-sell-side": (
    [
        "На каких условиях собственнику продать бренд одежды стратегическому инвестору?",
        "Разделить оценку бизнеса, цену продажи и права сторон после сделки",
        "Уточнить в первую очередь состав сделки, чтобы сопоставить предложение инвестора с оценкой бизнеса",
        "Свести в одну таблицу условия собственника, предложение инвестора и формулировки из проектов договоров",
        "Сверить цену в договоре купли-продажи и права сторон в корпоративном договоре с итогами переговоров",
        "Цену можно оценивать вместе с тем, когда собственник получит деньги и какие права сохранит",
        "Обсудить с покупателем каждое расхождение и внести согласованные правки до подписания"
    ],
    [
        "On what terms should the owner sell the apparel brand to a strategic buyer?",
        "Distinguish the business valuation, the sale price and each party’s rights after the sale",
        "Confirm the scope of the sale first so the offer and the valuation cover the same business",
        "List the owner’s terms, the buyer’s offer and the draft contract clauses side by side",
        "Check the sale price and shareholder rights in the two agreements against the negotiated terms",
        "A seller can compare offers on the value and timing of payments and the rights retained after the sale",
        "Resolve each discrepancy with the buyer and update the agreements before signing"
    ]),
    "b2b-saas": (
    [
        "Какие продукты и группы клиентов помогут разработчику облачных сервисов выйти на целевые $120 млн выручки к 2030 году?",
        "Оценить число платящих клиентов и среднюю выручку на клиента по каждому продукту и сегменту",
        "Начать с причин отказа, чтобы понять, что мешает привлечь новых клиентов в каждом сегменте",
        "Сравнить по расшифровкам звонков частоту семи причин отказа от одного продукта в разных сегментах",
        "Умножить ожидаемое число клиентов на выручку с клиента в каждой группе и сравнить общую сумму с целью",
        "Разрыв до цели показывает, сколько дополнительной выручки нужно получить за счёт новых клиентов или расширения продаж действующим",
        "Проверить новый ответ на частое возражение и сравнить долю покупателей в тестовой и контрольной группах"
    ],
    [
        "Which products and customer segments can help the cloud provider reach its $120m revenue target by 2030?",
        "Estimate the number of paying customers and average revenue per customer for each product and segment",
        "Start with lost sales to understand what keeps prospects in each segment from buying",
        "Compare how often the seven reasons for declining the same product appear in call transcripts across segments",
        "Multiply projected customer count by revenue per customer for each group and compare the total with the target",
        "The shortfall shows how much revenue must come from winning new clients or expanding existing accounts",
        "Test a new response to a common objection and compare purchase rates in the test and control groups"
    ]),
    "bakery-distributor-bi": (
    [
        "Как дистрибьютору понять, за счёт чего меняются продажи хлебобулочной продукции?",
        "Разложить объём продаж на число активных торговых точек и средний объём продаж на точку",
        "Начать с числа активных точек, чтобы отделить изменение охвата от изменения продаж на точку",
        "Выбрать периоды равной длины и в каждом считать активными точки хотя бы с одной покупкой",
        "Разделить объём продаж на число активных точек и сравнить динамику среднего объёма и охвата",
        "Рост продаж на одну точку может скрыть сокращение числа точек, которые заказывают продукцию",
        "Проверить, какие точки перестали покупать продукцию, если продажи снизились вместе с охватом"
    ],
    [
        "How can a bakery distributor tell what is driving changes in sales volume?",
        "Break sales volume down into the number of active outlets and average volume per outlet",
        "Check outlet count first to distinguish a change in coverage from a change in sales per outlet",
        "Compare periods of equal length and count an outlet as active in a period if it bought at least once",
        "Divide sales volume by the number of active outlets and compare changes in that average with changes in outlet count",
        "Rising sales per outlet can mask a fall in the number of outlets placing orders",
        "Identify which outlets stopped buying if both sales volume and the number of active outlets fell"
    ]),
    "bank-lean-construction": (
    [
        "При каких условиях бережливые методы окупятся на стройках банка?",
        "Отделить стоимость самих работ от затрат на простои, переделки и переход на новый порядок",
        "Уточнить, какие простои оплачивает банк, чтобы учесть только его расходы",
        "Сверить сметы, акты и условия оплаты по объектам с одинаковым объёмом работ",
        "Вычесть стоимость внедрения из ожидаемой экономии банка на простоях и переделках",
        "В расчёт окупаемости входит та доля экономии, которая по условиям договора останется банку",
        "Выбрать объект для проверки и сопоставить фактические расходы с расчётом перед расширением проекта"
    ],
    [
        "When would lean construction methods pay off for the bank?",
        "Separate the cost of construction work, crew downtime, rework and adopting the new methods",
        "Check which delays the bank pays for so the estimate reflects its share of the costs",
        "Compare estimates, completion records and payment terms for projects with the same scope",
        "Subtract adoption costs from the bank’s expected savings on downtime and rework",
        "Only the share of savings the bank retains under the contract contributes to its return",
        "Test the methods on one project and compare actual costs with the estimate before expanding"
    ]),
    "boutique-competitive-research": (
    [
        "Чем консалтинговый бутик может отличиться среди фирм, которые решают ту же задачу клиента?",
        "Разобрать предложения по типу заказчика, его задаче, составу работ и результату проекта",
        "Начать с фирм, работающих с похожими запросами, чтобы сравнить реальные варианты выбора клиента",
        "Взять один запрос и отметить, какие материалы каждая фирма обещает передать клиенту по итогам проекта",
        "Сопоставить перечни и подсчитать, сколько конкурентов предлагают каждый вид материалов",
        "Редкий формат работы даёт преимущество, если клиент связывает его с важным для себя решением",
        "Спросить заказчиков, готовы ли они доплачивать за материал, который предлагают лишь некоторые фирмы"
    ],
    [
        "How can a consulting boutique stand out among firms that solve the same client problem?",
        "Identify the target client, the problem, the scope of work and the promised outcome in each offer",
        "Start with firms that handle similar requests so the comparison reflects the client's actual options",
        "Use a single client brief and list the deliverables each firm promises at the end of the project",
        "Compare the lists and count how many competing firms offer each deliverable",
        "A distinctive deliverable creates an advantage when clients can use it to make a decision that matters to them",
        "Ask clients whether they would pay extra for a deliverable that only a few firms offer"
    ]),
    "coal-fleet-efficiency": (
    [
        "Где угольные предприятия могут полнее использовать имеющиеся машины?",
        "Разделить время смены на работу машины, ожидание задания и технические простои",
        "Проверить, сколько часов машины были исправны, чтобы отделить ремонт от ожидания задания",
        "Собрать сменные журналы по машинам одного класса на сопоставимых маршрутах",
        "Разделить часы работы на часы технической готовности и сравнить доли по сменам",
        "Если исправные машины часто простаивают, стоит проверить, как диспетчеры распределяют задания",
        "Обсудить на стратегической сессии, где стоит изменить распределение машин между сменами"
    ],
    [
        "Where could the coal operations make better use of their existing vehicles?",
        "Split each shift into time spent working, waiting for assignments and undergoing maintenance",
        "Check vehicle availability first to distinguish time in the workshop from time waiting for a job",
        "Collect shift logs for vehicles of the same class on comparable routes",
        "Divide working hours by hours available for service and compare utilisation across shifts",
        "If available vehicles often sit idle, the team can check how dispatchers assign work",
        "Use the strategy workshop to decide where to reassign vehicles across shifts"
    ]),
    "consumer-buy-side": (
    [
        "Какую цену за 50% плюс одну акцию косметического бренда оправдывает прогноз продавца?",
        "Отделить разовые статьи от регулярной прибыли и определить, какая часть цены зависит от будущего роста",
        "Начать с проверки прибыли за прошлый период, поскольку от неё продавец отсчитывает рост",
        "Сверить разовые доходы и расходы с расшифровками отчётности и задать общую базу для сценариев",
        "Сверить оценки бизнеса по денежным потокам и мультипликаторам, вычесть чистый долг и учесть размер пакета и права контроля",
        "Текущая прибыль обосновывает базовую цену. Ценность будущего роста зависит от выполнения прогноза",
        "Предложить доплату за будущие результаты и согласовать показатель, срок проверки и формулу выплаты"
    ],
    [
        "How much does the seller’s forecast justify paying for 50% plus one share in the cosmetics brand?",
        "Separate one-off items from recurring earnings and identify how much of the price depends on growth",
        "Check historical earnings first because they form the starting point for the seller’s growth forecast",
        "Check one-off income and expenses against the accounts and use a common earnings base for each scenario",
        "Reconcile enterprise values from cash flows and multiples, deduct net debt and value the stake based on its size and control rights",
        "Current earnings support the base price. The premium for growth depends on the seller meeting the forecast",
        "Propose an earn-out and agree on the performance metric, measurement period and payment formula"
    ]),
    "defi-fundraising": (
    [
        "С каких фондов американскому проекту в сфере децентрализованных финансов начать поиск инвестиций?",
        "Сгруппировать прежние вложения каждого фонда по странам, отраслям и стадиям развития компаний",
        "Начать со стадии первого вложения, чтобы найти фонды, готовые рассматривать проекты на этом этапе",
        "Найти дату первого вложения фонда в каждую компанию и установить, на какой стадии она тогда была",
        "Сравнить фонды по числу похожих проектов в США, которые они впервые поддержали на нужной стадии",
        "Опыт первых вложений на нужной стадии точнее показывает интерес фонда, чем общий размер его портфеля",
        "Начать переговоры с фондами, у которых есть опыт похожих сделок, и обновлять список по их ответам"
    ],
    [
        "Which funds should a US decentralised finance project approach first for growth capital?",
        "Group each fund’s past investments by country, sector and stage of company development",
        "Check each fund’s usual entry stage first to find investors suited to the project’s current needs",
        "Record when each fund first backed a company and the stage that company had reached by then",
        "Compare funds by the number of similar US projects they first backed at that stage",
        "First investments at the relevant stage indicate fit more directly than total portfolio size",
        "Approach funds with a record of similar deals first and revise the shortlist as they respond"
    ]),
    "developer-workforce": (
    [
        "Сколько сотрудников нужно девелоперу в каждой из семи функций при текущей нагрузке?",
        "Разбить работу каждой функции на операции и определить, сколько раз их выполняют и сколько времени они занимают",
        "Начать с частых операций, где даже малая погрешность в оценке времени многократно повторяется",
        "Сверить замеры времени с фактическим объёмом работы на сотрудника за один и тот же период",
        "Умножить число операций на время каждой, сложить часы по видам работ и разделить на доступные часы сотрудника",
        "Разрыв между расчётной и фактической численностью показывает, где стоит проверить загрузку и сезонные пики",
        "Проверить расчёт на пике нагрузки и обновить план штата при изменении объёма работ"
    ],
    [
        "How many people does the developer need in each of its seven functions at current workloads?",
        "Break each function down into tasks and estimate the volume and time per task",
        "Start with frequent tasks because even a small timing error adds up across many repetitions",
        "Check time studies against actual output per employee over the same period",
        "Multiply each task count by the time per task, add up the hours and divide by available hours per employee",
        "A gap between required and actual headcount indicates where to examine utilisation and seasonal peaks",
        "Test the estimate against peak demand and update staffing plans when workloads change"
    ]),
    "development-financial-model": (
    [
        "Какой график платежей снизит пиковую потребность в финансировании проекта с бюджетом около $10 млн?",
        "Отделить общую сумму вложений от графика платежей и ожидаемых поступлений",
        "Проверить сроки платежей в первую очередь, поскольку расходы могут опередить поступления",
        "Составить помесячный график расходов и поступлений для каждого варианта за один и тот же срок",
        "Вычесть из накопленных расходов накопленные поступления и сравнить максимумы по вариантам",
        "При равном бюджете сроки платежей могут менять пиковую потребность в финансировании",
        "Сопоставить пик потребности с доступными средствами и при дефиците пересмотреть график вложений"
    ],
    [
        "Which payment schedule minimises peak funding needs for a project budgeted at about $10m?",
        "Separate the total investment from the timing of payments and expected cash receipts",
        "Check payment dates first because the developer may need to spend cash before receipts come in",
        "Map cash inflows and outflows by month over the same period for every option",
        "Subtract cumulative receipts from cumulative spending each month and compare the peak gaps across options",
        "The same project budget can lead to different peak funding needs depending on when payments fall due",
        "Compare peak funding needs with available funds and reschedule spending if a shortfall emerges"
    ]),
    "fmcg-buy-side": (
    [
        "Какую цену за молочный завод и какую сумму кредита может обосновать покупатель?",
        "Оценить отдельно денежный поток завода и выгоды от объединения, затем учесть график платежей по кредиту",
        "Проверить в первую очередь, сможет ли завод платить по кредиту до того, как объединение даст эффект",
        "Сопоставить цену бизнеса с приведённой стоимостью потоков завода и чистого эффекта объединения на одной основе",
        "Для каждого графика найти наибольший кредит, при котором денежный поток покрывает платежи с запасом, требуемым банком",
        "Предельная цена зависит от будущих потоков бизнеса. Доступную сумму кредита ограничивает период с самым низким покрытием платежей",
        "Обсудить с банком меньшую сумму кредита или другой график платежей, если покрытие ниже требуемого"
    ],
    [
        "What purchase price and loan amount can the buyer justify for the dairy plant?",
        "Separate the plant’s cash flow, expected gains from combining operations and scheduled debt payments",
        "Check whether the plant can cover payments on its own before any gains from the acquisition materialise",
        "Compare the proposed enterprise value with the present value of the plant’s standalone cash flows and net synergies",
        "For each repayment schedule, find the largest loan that meets the bank’s minimum debt service coverage in every period",
        "Future cash flows set the price ceiling. The period with the tightest debt coverage limits how much the buyer can borrow",
        "Revisit the loan size or repayment schedule if coverage falls below the lender’s minimum"
    ]),
    "glonass-incentives": (
    [
        "Как учесть в квартальной премии и цели компании, и личный вклад сотрудника?",
        "Связать цель компании с показателем работы сотрудника и определить, как его значение влияет на премию",
        "Начать с показателей, на которые сотрудник может влиять, чтобы оценка отражала его вклад",
        "За каждый из четырёх кварталов пересчитать премии одним и тем же сотрудникам по обеим схемам",
        "Вычесть сумму премий за четыре квартала по новым правилам из суммы по прежним правилам",
        "Сравнение на одних результатах показывает, как сами правила влияют на расходы компании и распределение выплат",
        "Сверять выплаты с расчётом каждый квартал и разбирать расхождения с директором по персоналу"
    ],
    [
        "How should quarterly bonuses reflect both company goals and individual performance?",
        "Link a company goal to an individual performance measure and specify how the score affects the bonus",
        "Start with measures employees can influence so that the review captures their contribution",
        "For each of four quarters, apply both bonus plans to the same employees’ performance",
        "Subtract total bonuses under the new rules from those under the old rules over the same four quarters",
        "Holding performance constant isolates how the rules affect total cost and the distribution of bonuses",
        "Compare actual payouts with estimates each quarter and review discrepancies with the HR director"
    ]),
    "glonass-international": (
    [
        "Что предложить потенциальным клиентам в Индии и в каждой из рассматриваемых стран Африки?",
        "Уточнить в каждой стране, что нужно покупателю, как он решает задачу сейчас и как выбирает поставщика",
        "Начать с задачи, за решение которой покупатель готов платить, чтобы понять, что включить в предложение",
        "Выбрать в каждой стране покупателей со сходными задачами и собрать их требования к услуге",
        "Сопоставить требования покупателей и выделить условия, которые нужно менять от страны к стране",
        "Сохранить общую услугу для нескольких стран. Для каждого рынка согласовать цену и условия поставки",
        "Обсудить предложение с покупателем и уточнить условия, от которых зависит его решение о закупке"
    ],
    [
        "What should the company offer prospective customers in India and each African market under review?",
        "Identify what buyers need in each country, how they meet that need today and how they select suppliers",
        "Focus first on what buyers will pay for, since that determines what to include in the offer",
        "Select buyers with similar needs in each country and gather their service requirements",
        "Compare requirements across countries to identify which terms need to vary by market",
        "Similar needs can support a common service, with pricing and delivery terms tailored to each market",
        "Discuss the offer with a buyer and refine the terms that will determine the purchase decision"
    ]),
    "glonass-logistics": (
    [
        "Какие задачи грузовладельца и перевозчика стоит объединить в одном сервисе?",
        "Описать действия обеих сторон при подборе перевозчика, отслеживании груза и обмене документами",
        "Начать с согласования рейса, поскольку обеим сторонам нужны одни и те же данные о грузе",
        "Взять один типовой рейс и отметить, кто передаёт сведения о грузе, кому и на каком этапе",
        "Сравнить частоту повторного ввода данных за один рейс при текущем порядке работы и по схеме нового сервиса",
        "Данные о грузе из подтверждённой заявки можно использовать повторно при подготовке документов",
        "Выбрать для первой версии функции, которые сокращают повторный ввод данных для обеих сторон"
    ],
    [
        "Which tasks should a single freight service handle for shippers and carriers?",
        "Map each party’s role in carrier selection, shipment tracking and document exchange",
        "Start with booking a shipment because both parties need the same cargo details at that point",
        "Trace one typical shipment and record who shares cargo details with whom at each stage",
        "Compare how often users re-enter the same details per shipment under the current and proposed processes",
        "Once both parties confirm a booking, its shipment details can populate the transport documents",
        "Prioritise features that cut duplicate data entry for both shippers and carriers in the first release"
    ]),
    "glonass-office": (
    [
        "Как организовать работу команды, которая готовит стратегию и отбирает проекты для инвесткомитета?",
        "Разделить работу офиса на выбор направлений роста, оценку проектов и подготовку предложений",
        "Согласовать с генеральным директором критерии отбора, чтобы команда знала, какие идеи развивать",
        "Собрать по каждому проекту прогноз спроса, сумму вложений и ожидаемую прибыль за один и тот же период",
        "Сравнить ожидаемую прибыль на рубль вложений и проверить, чем подтверждён прогноз спроса по каждому проекту",
        "Комитету стоит отдельно показать проекты с подтверждённым спросом и идеи, где сначала нужна проверка рынка",
        "Назначить ответственного за каждое предложение и запросить у комитета решение о следующем этапе работы"
    ],
    [
        "How should the CEO organise a team to develop strategy and select projects for investment review?",
        "Divide the work into choosing growth areas, assessing projects and preparing investment proposals",
        "Agree on selection criteria with the CEO so the team knows which ideas to pursue",
        "Gather demand forecasts, investment needs and expected profit for each project over the same period",
        "Compare expected profit per rouble invested and check the evidence behind each demand forecast",
        "The committee can distinguish proposals backed by demand from those that require a market test first",
        "Assign a lead to each proposal and ask the committee to decide whether it should move to the next stage"
    ]),
    "glonass-satellite": (
    [
        "Какой спрос со стороны лесной отрасли нужен для выручки свыше $80 млн от спутниковой связи?",
        "Разделить объекты по потребностям в связи и для каждого сегмента определить объём услуг и единицу тарификации",
        "Проверить готовность предприятий платить за связь на удалённых объектах, чтобы оценить спрос",
        "Для каждого сегмента уточнить объём платных услуг и приемлемый тариф за одну и ту же единицу",
        "Умножить платный объём услуг на тариф в каждом сегменте. Сложить выручку за один период и сравнить с целью свыше $80 млн",
        "Разрыв между целью и прогнозом показывает, какой дополнительный объём услуг нужно продать при выбранном тарифе",
        "Сверить тариф и объёмы с предприятиями, затем пересчитать прогноз при более низком спросе"
    ],
    [
        "How much demand from forestry companies would support satellite service revenue above $80m?",
        "Group sites by connectivity needs and define the expected volume and billing unit for each segment",
        "Check what forestry companies would pay for service at remote sites to gauge commercial demand",
        "For each segment, establish likely paid usage and the price buyers would accept per unit",
        "Multiply expected paid units by the relevant rate in each segment. Sum revenue over a common period and test whether it exceeds $80m",
        "The gap between forecast and target indicates the extra volume needed at the proposed rate",
        "Validate rates and volumes with forestry companies and rerun the model for lower demand"
    ]),
    "glonass-strategy": (
    [
        "Какой вклад новых направлений заложить в стратегию с целью утроить EBITDA за пять лет?",
        "Разделить прогноз EBITDA на вклад действующего бизнеса и прирост от новых направлений",
        "Начать с прогноза действующего бизнеса, чтобы определить, сколько должны принести новые проекты",
        "Свести планы подразделений в модель на пять лет и проверить, что каждый проект учтён один раз",
        "Утроить исходную EBITDA и вычесть из этой суммы прогноз EBITDA действующего бизнеса на пятый год",
        "При снижении прогноза основного бизнеса для утроения EBITDA за пять лет потребуется больший вклад новых проектов",
        "Пересмотреть состав новых проектов, если их суммарный вклад окажется ниже требуемого"
    ],
    [
        "How much must new ventures contribute to meet the goal of tripling EBITDA in five years?",
        "Calculate EBITDA separately for existing operations and new ventures",
        "Forecast existing operations first to establish how much EBITDA new ventures must generate",
        "Combine divisional plans in a five-year model and check that each project appears only once",
        "Triple baseline EBITDA, then subtract the year-five EBITDA forecast for existing operations",
        "If the forecast for existing operations falls, new ventures must contribute more to meet the five-year EBITDA target",
        "Reconsider the mix of new ventures if their combined contribution falls short of the target"
    ]),
    "glonass-uav": (
    [
        "У каких заказчиков стоит в первую очередь проверить спрос на мониторинг полётов беспилотников?",
        "Разделить рынок по задачам заказчиков, условиям полётов и способам оплаты мониторинга",
        "Начать с ограничений на полёты, поскольку они определяют, какую часть спроса можно обслужить",
        "Оценить по сегментам число разрешённых полётов за один период и долю полётов, за мониторинг которых готовы платить",
        "Умножить число разрешённых полётов на эту долю и сравнить объём платного мониторинга по сегментам",
        "Для первой проверки особенно ценен сегмент с регулярными рейсами и понятным плательщиком за мониторинг",
        "Предложить комитету первый сегмент для проверки спроса и согласовать условия перехода к следующему этапу"
    ],
    [
        "Which customer groups should the company approach first to test demand for drone flight monitoring?",
        "Group buyers by what they need to monitor, the conditions for flying and how they would pay",
        "Check flight restrictions first because they determine how much of the market the service can reach",
        "Estimate permitted flights for each segment over the same period and the share that customers would pay to monitor",
        "Multiply permitted flights by that share and compare the potential volume of paid monitoring across segments",
        "A segment with recurring flights and an identifiable buyer offers a practical first test of paid monitoring",
        "Propose a customer segment for testing demand and ask the committee to set criteria for the next stage"
    ]),
    "hotel-valuation": (
    [
        "Какой бюджет строительства гостиницы в Сочи инвесторы могут обосновать перед партнёрами?",
        "Разбить строительство на виды работ и для каждого указать объём и расценку за единицу",
        "Начать с проверки состава работ, чтобы сопоставить стоимость квадратного метра по одинаковым статьям",
        "Сравнить расценки на одни и те же работы в одинаковых единицах измерения на одну дату",
        "Умножить объём каждого вида работ на расценку и сложить затраты по всем статьям",
        "Разницу между сметами можно объяснить тремя факторами. Это состав работ, их объём и расценки",
        "Обсудить с партнёрами крупнейшие статьи бюджета и обновить их при изменении проекта"
    ],
    [
        "What budget can investors justify to their partners for building a hotel in Sochi?",
        "Break construction down by type of work and list the quantity and unit rate for each item",
        "Check the scope first so that costs per square metre cover the same items",
        "Compare rates for equivalent work using the same pricing date and units of measurement",
        "Multiply each quantity by its unit rate and add up the costs across all items",
        "Differences between estimates come down to the scope of work, quantities and unit rates",
        "Review the largest cost items with partners and update them if the design changes"
    ]),
    "it-pricing-benchmark": (
    [
        "Какие бухгалтерские услуги включить в базовый тариф и за что брать отдельную плату?",
        "Разобрать тариф на базовую плату, включённый объём работ и стоимость превышения каждого лимита",
        "Определить профиль клиента, ведь число операций и размер штата влияют на итоговую цену одного и того же пакета",
        "Запросить у региональных и федеральных поставщиков расчёт для одной компании на один и тот же месяц",
        "Прибавить к базовой цене плату за превышение лимитов и стоимость нужных клиенту дополнительных услуг",
        "При росте объёма операций доплаты могут сделать тариф с низкой базовой ценой самым дорогим",
        "Проверить, при каком объёме работ следующий пакет становится выгоднее для клиента, и уточнить лимиты"
    ],
    [
        "Which accounting services should the base fee cover and which should cost extra?",
        "Identify the base fee, the work it covers and the charge for exceeding each limit",
        "Define the client profile first because transaction volume and headcount affect the bill for the same package",
        "Ask regional and national providers to quote for the same company and the same month",
        "Start with the base fee and add charges for exceeding limits and any extra services the client needs",
        "As transaction volume grows, additional fees can turn the lowest base price into the highest total cost",
        "Find the volume at which the next tier becomes cheaper for the client and adjust the package limits"
    ]),
    "kazakhstan-media-bi": (
    [
        "Какие клиентские сегменты объясняют изменение продаж медиахолдинга в Казахстане?",
        "Связать каждую продажу с клиентом, его сегментом и отчётным периодом в общей модели данных",
        "Сверить в первую очередь коды клиентов в разных источниках, чтобы связать все покупки одного заказчика",
        "Проверить, что каждая сделка учтена один раз и сумма продаж по сегментам совпадает с итогом за период",
        "Рассчитать изменение продаж за период по каждому сегменту и сверить сумму изменений с итогом по холдингу",
        "Рост продаж в одном сегменте может скрыть потерю крупного клиента в другом",
        "Выбрать сегмент с наибольшим вкладом в изменение продаж и разобрать сделки, которые дали эту разницу"
    ],
    [
        "Which customer segments account for the change in sales at a media group in Kazakhstan?",
        "Link each sale to a customer, a segment and a reporting period in a single data model",
        "Match customer IDs across sources first so all purchases by the same customer are linked",
        "Check that each deal appears once and that segment sales add up to the total for the period",
        "Calculate sales changes by segment and check that they add up to the change in group sales",
        "Growth in one segment can mask the loss of a large account in another",
        "Review the deals in the segment that contributed the most to the change in group sales"
    ]),
    "manufacturing-management-reporting": (
    [
        "Как убедиться, что сумма закупок в отчёте совпадает с итогом по первичным документам в 1С?",
        "Проследить путь суммы от документа в 1С через загрузку данных до расчёта показателя в отчёте",
        "Выбрать с закупщиками контрольный документ, чтобы найти первый этап, на котором меняется сумма",
        "Задать в 1С и отчёте один период и одинаковые условия отбора документов",
        "Сверить количество и сумму документов за период, затем разобрать пропуски, дубли и расхождения по строкам",
        "Место первого расхождения подсказывает, что проверить в загрузке или в формуле показателя",
        "Повторить сверку после исправления и передать закупщикам проверенный набор данных на приёмку"
    ],
    [
        "How can buyers check that the report total matches the sum of purchases recorded in 1C?",
        "Trace the amount from the source document in 1C through the data import to the report calculation",
        "Pick a sample document with the buyers to locate the first stage where the amount changes",
        "Use the same reporting period and document filters in 1C and in the report",
        "Reconcile document counts and totals for the period, then investigate missing records, duplicates and differences by line item",
        "The first discrepancy points to the import step or reporting formula that needs review",
        "Repeat the check after the fix and send the verified dataset to procurement for sign-off"
    ]),
    "middle-east-sustainability": (
    [
        "Как эмирату ОАЭ выбрать направления инвестиций с учётом целей устойчивого развития?",
        "Связать каждое направление вложений с ожидаемым изменением и показателем, который его отражает",
        "Начать с цели, общей для нескольких направлений, чтобы сравнить их вклад в один и тот же результат",
        "Задать единый срок оценки и описать, как изменится показатель при сохранении текущих условий",
        "Сравнить прогноз по каждому варианту с базовым сценарием и рассчитать эффект на единицу вложений",
        "Проекты с общей целью можно сравнить по эффекту на единицу вложений. Для разных целей нужны согласованные приоритеты",
        "Отобрать направления для детальной оценки и проверить, как изменятся приоритеты при других допущениях"
    ],
    [
        "How should a UAE emirate use its sustainability goals to guide investment priorities?",
        "Link each investment option to an expected change and choose a measure that captures it",
        "Start with a goal shared by several options so their contributions can be compared on the same basis",
        "Set a common time frame and estimate how the measure would change under current conditions",
        "Compare each forecast with the baseline and calculate the additional impact per unit of investment",
        "Projects with a common goal can be compared on impact per unit invested. Comparing different goals requires agreement on priorities",
        "Shortlist options for closer review and check whether changing the assumptions alters their ranking"
    ]),
    "mos-product-funnel": (
    [
        "На каком шаге больше всего пользователей покидают сервис mos.ru?",
        "Сгруппировать пользователей по источнику визита и определить, какое действие завершает каждый шаг",
        "Проверить учёт повторных визитов, чтобы один человек попадал в расчёт каждого этапа один раз",
        "Взять пользователей двух сопоставимых недель и дать каждому одинаковый срок на завершение",
        "Для каждого шага и источника посчитать, сколько пользователей выбыло и какую долю они составляют от начавших шаг",
        "Если при том же числе визитов растёт доля уходов с одного шага, стоит проверить именно его",
        "Разобрать шаг, на котором ушло больше всего пользователей, и сравнить долю завершивших путь до и после правки"
    ],
    [
        "At which step do the most users drop out of the service on mos.ru?",
        "Map the journey by traffic source and define the action that marks completion of each step",
        "Check how the service records repeat visits so each person counts once per step",
        "Compare users from two comparable weeks and give each person the same amount of time to finish",
        "For each step and traffic source, divide the number of users who dropped out by the number who started that step",
        "If visits hold steady and the drop-off rate rises at one step, that step warrants investigation",
        "Examine the step where most users left and compare completion rates before and after the change"
    ]),
    "nationwide-price-monitoring": (
    [
        "Какие источники стоит подключить, чтобы сравнивать цены производителей, розницы и торговых площадок по России?",
        "Разделить данные по товару, региону, дате, каналу продаж и типу цены",
        "Проверить сначала права на данные и частоту обновлений, чтобы оценить пригодность источника для регулярных сравнений",
        "Запросить у поставщиков цены одних и тех же товаров в выбранных регионах на одинаковые даты",
        "Разделить цену упаковки на массу нетто в килограммах и сравнить охват и стоимость источников",
        "Карта покрытия показывает, какие регионы и каналы можно сопоставить по образцам данных",
        "Проверить на прототипе, какие пробелы закроет каждый новый источник и сколько это будет стоить"
    ],
    [
        "Which data sources should the sales team use to compare producer, retail and marketplace prices across Russia?",
        "Group prices by product, region, observation date, sales channel and price type",
        "Check usage rights and update frequency first to establish whether regular monitoring is feasible",
        "Request samples for the same products, regions and dates from each provider",
        "Divide each pack price by its net weight in kilograms, then compare coverage and access costs across providers",
        "The coverage map shows where the samples support comparisons across regions and sales channels",
        "Use the prototype to test which gaps each additional source would fill and at what cost"
    ]),
    "online-sales-strategy": (
    [
        "Какие изменения в интернет-магазине поставить первыми в план, если заказ проходит через несколько отделов?",
        "Проследить путь заказа и найти причину каждого сбоя в работе сайта, внутренних систем или подразделений",
        "Начать со сбоев, которые мешают завершить заказ, чтобы оценить риск потери продаж",
        "Сопоставить обращения покупателей с записями системы по номеру заказа и выделить случаи с общей причиной",
        "Подсчитать, сколько разных заказов затронула каждая причина, и определить, какие исправления зависят друг от друга",
        "Высокий приоритет получает исправление, которое поможет завершить больше заказов и откроет путь к другим изменениям",
        "Согласовать первый этап, назначить ответственного и проверить долю завершённых заказов после исправления"
    ],
    [
        "Which changes should store management prioritise when several teams handle each online order?",
        "Trace the order and find the cause of each failure in the website, internal systems or team processes",
        "Start with failures that prevent order completion to assess how much business is at risk",
        "Match customer reports to system logs by order number and group incidents with a common cause",
        "Count distinct orders affected by each cause and identify which fixes depend on others",
        "Prioritise fixes that let more customers complete their orders and clear the way for further improvements",
        "Agree on the first phase, name an owner and check the order completion rate after the fix"
    ]),
    "procurement-ai": (
    [
        "Как понять, стало ли у закупщиков меньше ручных правок в черновиках карточек товаров для 1С?",
        "Сопоставить по полям исходное описание товара, черновик языковой модели и правки закупщика",
        "Начать с полей, где ошибка может привести к выбору другого товара при закупке",
        "Взять примеры из работы закупщиков и согласовать верное значение каждого проверяемого поля",
        "Сравнить две версии генератора на одних и тех же примерах по числу полей, которые закупщик исправил вручную",
        "Сравнить долю исправлений и отдельно выделить ошибки, которые меняют выбор товара",
        "Передать разработчикам исходный пример и ожидаемый ответ, затем повторить проверку с закупщиком"
    ],
    [
        "Does the updated AI tool leave buyers with fewer corrections to make in draft 1C product records?",
        "Compare the original description, the model’s draft and the buyer’s corrections field by field",
        "Start with fields where an error could lead a buyer to order the wrong product",
        "Use real examples from buyers and agree on the correct value for each field under review",
        "Run two versions of the tool on the same examples and count the fields buyers have to correct by hand",
        "Assess the correction rate and flag errors that would change the product ordered",
        "Give developers the original input and expected output, then run the test again with a buyer"
    ]),
    "product-mix-margin": (
    [
        "В каких условиях продажа птицы по частям выгоднее продажи той же партии тушками?",
        "Сравнить выручку от тушек и от всех частей партии с учётом выхода продукции, потерь и спроса",
        "Проверить, хватит ли свободных часов упаковочной линии на дополнительную работу",
        "Взять цены и затраты закрытого месяца и рассчитать оба варианта для одной партии сырья",
        "Из прироста выручки вычесть дополнительные переменные затраты на разделку, упаковку и сбыт",
        "На свободной линии важен прирост контрибуции партии. При полной загрузке он должен превысить потерю контрибуции вытесненных заказов",
        "Испытать новую упаковку и сверить фактическую маржу партии с расчётом при сопоставимой загрузке линии"
    ],
    [
        "When is it more profitable to sell a batch of birds as cuts than to sell them whole?",
        "Compare revenue from whole birds with sales of all cuts, allowing for yields, losses and demand",
        "Check whether the packing line has enough spare hours for the extra work",
        "Use prices and costs from the same month-end accounts to model both options for one batch",
        "Deduct extra variable costs for cutting, packing and selling from the increase in revenue",
        "With spare capacity, cuts must generate more contribution than whole birds. At full capacity, the gain must also exceed the contribution lost on displaced orders",
        "Test the new packaging and compare actual and projected batch contribution at similar levels of line utilisation"
    ]),
    "pulp-hse-workforce": (
    [
        "Какой штат нужен службе охраны труда и промышленной безопасности по мере цифровизации?",
        "Выделить в нагрузке службы выезды на проверки и время на оформление их результатов",
        "Уточнить обязательный объём проверок на местах, чтобы сохранить нужное присутствие специалистов",
        "Замерить время на оформление одинаковых проверок на бумаге и в цифровом виде",
        "Из годовой нагрузки службы вычесть сэкономленные часы, разделить остаток на доступные часы специалиста и проверить минимум по сменам",
        "Даже при сокращении бумажной работы штат должен обеспечивать присутствие специалистов на каждой смене",
        "Выбрать для цифровизации операцию с наибольшей экономией времени и проверить расчёт на практике"
    ],
    [
        "How will digitisation affect staffing needs across occupational health and industrial safety?",
        "Identify how much staff time goes into site inspections and how much goes into documenting them",
        "Establish the required inspection schedule first to preserve on-site coverage",
        "Time how long it takes to document comparable inspections on paper and digitally",
        "Subtract hours saved from annual workload, divide by productive hours per employee and check minimum cover by shift",
        "Even as paperwork falls, staffing must cover each shift’s safety requirements",
        "Digitise the task with the largest projected time saving first, then check actual hours against the estimate"
    ]),
    "qsr-customer-experience": (
    [
        "Какие способы приёма и выдачи заказов из других стран стоит испытать в ресторанах быстрого питания?",
        "Проследить, как гость выбирает блюда, оформляет заказ, узнаёт о готовности и получает еду",
        "Начать с выдачи, где гостю нужно понять, когда и куда подойти за заказом",
        "Взять для сравнения по странам один сценарий, например заказ еды навынос у стойки",
        "Рассчитать для каждого способа оповещения долю гостей, которые спрашивают о готовности заказа",
        "При одинаковой длине очереди реже спрашивают о готовности там, где гостям проще понять статус заказа",
        "Испытать новый способ оповещения и проверить, снизилась ли доля таких обращений"
    ],
    [
        "Which ordering and collection practices from other countries should quick-service restaurants test?",
        "Trace how guests choose their food, place an order, learn it is ready and collect it",
        "Start at collection, where guests need to know when and where to pick up their food",
        "Compare the same scenario across countries, such as a takeaway order placed at the counter",
        "Calculate, for each notification method, the share of guests who ask if their food is ready",
        "For similar queue lengths, fewer status enquiries may indicate that guests can follow their orders more easily",
        "Trial a new notification method and check whether that share falls"
    ]),
    "regional-transport-strategy": (
    [
        "Где в Подмосковье стоит испытать маршрутку, которая меняет путь по заявкам пассажиров?",
        "Разделить время в пути на ожидание первого рейса, поездку в салоне и пересадки",
        "Найти поездки с долгими пересадками, где прямой рейс по запросу может сэкономить время",
        "Выбрать те же остановки и момент, когда пассажир готов отправиться, для обоих вариантов",
        "Сложить ожидание и поездку для каждого варианта, включая заезды за другими пассажирами",
        "Гибкий маршрут выгоден по времени, когда экономия на ожидании больше потерь из-за заездов",
        "Выбрать зону пилота и сузить её, если заезды за другими пассажирами сводят выигрыш во времени к нулю"
    ],
    [
        "Where in the Moscow Region should the transport team test an on-demand minibus?",
        "Break travel time into the initial wait, time on board and transfers",
        "Look for trips with long transfers where a direct on-demand service could save time",
        "Use the same stops and the same time at which the passenger is ready to travel for both options",
        "Add waiting and travel time for each option, including detours to pick up other passengers",
        "The flexible service saves time when shorter waits outweigh the extra time spent on detours",
        "Select a trial area and narrow it if detours cancel out the time savings"
    ]),
    "steel-transformation": (
    [
        "Какие изменения позволят заводу увеличить выпуск стали в пределах действующего бюджета?",
        "Разложить суточный выпуск на число плавок и среднюю массу стали за плавку",
        "Найти, где завод теряет больше всего тонн за смену, чтобы выбрать меры в пределах бюджета",
        "Сверить выпуск с планом по сменам с одинаковой маркой стали и сопоставимым временем работы",
        "Сравнить среднесуточный выпуск до и после изменений и пересчитать разницу на год",
        "Устойчивость прироста видна по повторным сменам. Годовой темп показывает масштаб при сохранении этих условий",
        "Разбирать отклонения с руководителями цехов каждый день и менять приоритеты, если меняется причина потерь"
    ],
    [
        "Which changes would let the plant produce more steel within its existing budget?",
        "Break daily output down into the number of heats and the average tonnes of steel per heat",
        "Find where the plant loses the most tonnes per shift to prioritise measures that fit the budget",
        "Check actual output against the plan for shifts with similar operating hours and the same steel grades",
        "Compare average daily output before and after the changes and annualise the difference",
        "Repeated shifts show whether the gain holds. The annualised rate indicates the scale if those conditions continue",
        "Review daily variances with plant managers and reprioritise actions when the main source of lost output changes"
    ]),
    "taxi-launch-model": (
    [
        "Какие условия оплаты водителей позволят таксопарку покрывать расходы при ожидаемом числе поездок?",
        "Разделить расходы на выплаты водителю, прочие затраты на поездку и постоянные расходы парка",
        "Проверить, какая часть тарифа после выплат водителю и прочих затрат остаётся на покрытие постоянных расходов",
        "Задать одинаковые тарифы и число поездок для всех схем оплаты водителей",
        "Умножить остаток с одной поездки на число поездок за месяц и вычесть постоянные расходы за тот же период",
        "Чем выше гарантированная часть оплаты, тем больше поездок потребуется для покрытия расходов при прочих равных",
        "Выбрать схему оплаты, включить правила выплат в требования к приложению и проверить сценарий низкого спроса"
    ],
    [
        "Which driver pay plan would let the fleet cover its costs at the expected trip volume?",
        "Separate driver pay, other costs per trip and the fleet’s fixed expenses",
        "Check how much of each fare remains to cover fixed costs after paying all trip expenses",
        "Use the same fares and trip volume to compare driver pay options",
        "Multiply the contribution per trip by monthly trips and subtract the fleet’s fixed costs for that month",
        "All else equal, a higher guaranteed payment raises the number of trips needed to break even",
        "Select a pay plan to test, specify how the app should calculate pay and rerun the model for lower demand"
    ]),
    "telecom-analyst-training": (
    [
        "Как команде курса проверить, умеют ли аналитики оператора строить отчёты в Power BI?",
        "Разобрать на примере отчёта, как аналитик считает общий итог и как получает данные по регионам",
        "Начать с общего итога, чтобы отделить ошибку исходного расчёта от ошибки при выборе региона",
        "Дать аналитикам один набор данных и заранее рассчитать контрольные значения по регионам",
        "Сопоставить сумму по всем регионам с итогом отчёта и сверить значения при смене фильтра",
        "Совпадение общего итога может скрыть ошибку в распределении продаж по регионам",
        "Разобрать с группой частую ошибку и повторить проверку на другом наборе данных"
    ],
    [
        "How can the course team assess whether telecom analysts can build accurate Power BI reports?",
        "Examine how each analyst calculates the overall total and breaks it down by region",
        "Start with the overall total to distinguish calculation errors from filtering errors",
        "Give every analyst the same dataset and calculate reference totals by region in advance",
        "Compare the sum across regions with the report total, then check the figure for each filter selection",
        "A correct total can mask errors in the way sales are allocated to regions",
        "Review a common error with the group and repeat the exercise on a different dataset"
    ]),
    "uzbek-bank-kpi": (
    [
        "Какие отклонения от плана банку стоит обсудить в первую очередь с руководителями 22 направлений?",
        "Связать каждую цель банка с показателями подразделений и назначить ответственных за их расчёт",
        "Проверить, когда рост означает улучшение, поскольку доходы и расходы по-разному влияют на результат банка",
        "Сопоставить план и факт за один период в одинаковых единицах и задать допустимое отклонение для каждого показателя",
        "Вычесть план из факта для показателей, которые нужно увеличить, и факт из плана для тех, которые нужно снизить",
        "Отрицательное значение означает отставание. Для сравнения разных показателей важны масштаб выхода за допуск и влияние на результат банка",
        "Разобрать с руководителем направления отставание за пределами допуска и согласовать срок повторной проверки"
    ],
    [
        "Which gaps against plan should the bank discuss first with the heads of its 22 business lines?",
        "Link each bank objective to business unit measures and assign responsibility for calculating them",
        "Check first whether a rise signals improvement, since income and costs affect the bank's results differently",
        "Use the same period and units for targets and actuals, then set a tolerance for each measure",
        "Subtract target from actual where higher is better and actual from target where lower is better",
        "A negative value indicates a shortfall. Rank issues by the size of the breach relative to tolerance and its business impact",
        "Discuss any shortfall beyond tolerance with the business head and agree when to review progress"
    ]),
    "veterinary-records": (
    [
        "Как проверить, что сотрудники на всех площадках заполняют ветеринарные формы достаточно полно для анализа?",
        "Разделить записи по площадкам и видам работы, выделив осмотры, вскрытия и приёмку птичников",
        "Начать с обязательных полей, от которых зависит сопоставимость записей разных площадок",
        "Согласовать с ветслужбой образец полной записи для каждой формы и взять данные первых пяти дней",
        "Рассчитать по каждой форме и площадке долю записей, где сотрудники заполнили все обязательные поля",
        "По 169 записям можно оценить качество заполнения форм. Для оценки охвата нужны ещё и данные о числе проведённых работ",
        "Разобрать с сотрудниками частые пропуски, уточнить инструкции и повторно проверить заполнение"
    ],
    [
        "How can the veterinary team tell whether records from each site are complete enough for analysis?",
        "Group records by site and activity, covering inspections, post-mortems and poultry house acceptance",
        "Start with the mandatory fields that make records comparable across sites",
        "Agree on a complete example for each form with veterinary staff and collect the first five days of entries",
        "Calculate the share of records with every required field completed for each form at each site",
        "The 169 records show how thoroughly staff completed the forms. Coverage also depends on how many activities took place",
        "Review common omissions with staff, revise the instructions and check the next set of entries"
    ]),
    "video-streaming-product-strategy": (
    [
        "Какие идеи зарубежных видеосервисов стоит проверить на своей аудитории?",
        "Описать задачу зрителя, функцию, которая помогает её решить, и условия работы этой функции",
        "Начать с выбора фильма, ведь лишние шаги могут помешать зрителю перейти к просмотру",
        "Предложить зрителям найти один и тот же фильм в разных сервисах на устройствах одного типа",
        "Сравнить долю зрителей, запустивших фильм за отведённое время, и число действий до запуска",
        "Меньше действий полезно зрителю, когда больше людей успевают начать просмотр",
        "Продолжить разработку, если на прототипе доля зрителей, успевших запустить фильм, выше, чем в текущей версии"
    ],
    [
        "Which ideas from streaming services abroad are worth testing with local viewers?",
        "Identify what viewers want to do, which feature helps them and what it needs to work",
        "Start with film selection, as extra steps can put viewers off before they press play",
        "Ask viewers to find the same film on different services using the same type of device",
        "Compare the share who start the film within the time limit and the number of steps it takes",
        "Fewer steps matter when more viewers manage to start the film in time",
        "Proceed if a higher share of viewers start the film in time on the prototype than on the current service"
    ]),
    "warehouse-sublease-model": (
    [
        "Какую площадь склада нужно сдать в субаренду, чтобы покрыть ежемесячные расходы?",
        "Отделить постоянную плату за склад от расходов, которые меняются вместе с занятой площадью",
        "Проверить сначала, сколько с каждого сданного метра остаётся на аренду после переменных затрат",
        "Пересчитать ставку субаренды и переменные расходы на квадратный метр за месяц",
        "Разделить все постоянные расходы за месяц на положительную маржу с квадратного метра",
        "Если расчётная площадь больше доступной, дохода даже при полной загрузке хватит лишь на часть затрат",
        "Сравнить порог с площадью в заявках на субаренду и обсудить снижение арендной платы, если спрос ниже"
    ],
    [
        "How much warehouse space must the team sublet to cover monthly costs?",
        "Separate the fixed rent for the warehouse from costs that vary with occupied space",
        "Check first how much of the sublease rate remains to cover rent after variable costs",
        "Express the sublease rate and variable costs per square metre per month",
        "Divide total monthly fixed costs by the positive monthly contribution per square metre",
        "If the space required exceeds the area available, costs exceed revenue even at full occupancy",
        "Compare the threshold with the space prospective tenants want and negotiate a lower rent if demand falls short"
    ]),
    "yandex-client-development": (
    [
        "Стоит ли команде Яндекс Рекламы расширять программу разборов для действующих клиентов?",
        "Связать задачу рекламодателя с предложением менеджера и сопоставить продажи по клиенту с планом",
        "Уточнить правила отбора клиентов, ведь исходный темп роста мог различаться",
        "Подобрать для сравнения рекламодателей той же отрасли с близкими бюджетами и динамикой продаж до программы",
        "Сравнить выполнение плана за один период в обеих группах и выразить разницу в процентных пунктах",
        "Разрыв в 15 процентных пунктов даёт повод проверить, сохраняется ли преимущество при одинаковых стартовых условиях",
        "Расширить программу, если преимущество сохранится у сопоставимых клиентов при одинаковых правилах планирования"
    ],
    [
        "Should Yandex Advertising extend its account review programme to more existing clients?",
        "Match the proposal to the advertiser’s goal and compare sales to that account with its target",
        "Check the selection rules first, as accounts may have been growing at different rates",
        "Match advertisers by industry, budget and sales trends before the programme",
        "Compare sales as a percentage of target for both groups over the same period and calculate the gap in percentage points",
        "The 15 percentage point gap warrants testing whether the advantage holds for clients with similar starting conditions",
        "Expand if the gap holds for comparable accounts whose targets were set using the same rules"
    ]),
    "yandex-client-portfolios": (
    [
        "Как распределить рекламодателей по отраслям и учесть клиентов, которые торгуют онлайн?",
        "Указать для каждой компании основную отрасль и отдельно отметить продажи через интернет",
        "Начать с клиентов на пересечении категорий, чтобы за каждого рекламодателя отвечал один менеджер",
        "Сравнить на одной базе распределение по отраслям и вариант с отдельной группой для интернет-магазинов",
        "Посчитать, сколько клиентов сменят менеджера, и сравнить нагрузку продавцов по числу клиентов и объёму продаж",
        "Выбор способа группировки зависит от того, как изменятся нагрузка менеджеров и число передач клиентов",
        "Согласовать с руководителями правила передачи клиентов, обучить продавцов и проверить нагрузку после перехода"
    ],
    [
        "How should the sales team assign accounts by industry when advertisers also sell online?",
        "Record each company’s main industry and flag online sales separately",
        "Resolve overlaps first so each advertiser has one account manager",
        "Use the same accounts to compare industry portfolios with a structure that gives online retailers a dedicated team",
        "Count accounts changing hands and compare workloads by number of clients and sales volume per manager",
        "A useful allocation balances workloads while limiting how many clients have to change account managers",
        "Agree handover rules with team leads, train salespeople and check workloads after the switch"
    ]),
    "yandex-sales": (
    [
        "Каким клиентам в первую очередь предложить медийную рекламу, чтобы увеличить продажи Яндекса?",
        "Оценить, как на продажи влияют число активных рекламодателей и средний бюджет одного клиента",
        "Определить крупнейшие отклонения от плана в деньгах, чтобы увидеть вклад клиентов в общий результат",
        "Сравнить одинаковые месяцы двух лет, отдельно учесть новых и ушедших рекламодателей",
        "Пересчитать продажи постоянным клиентам по каждому формату в ценах прошлого года и сравнить периоды",
        "Рост объёма размещений по прежним ценам показывает вклад спроса действующих клиентов в динамику продаж",
        "Выбрать с руководителями предложения для приоритетных клиентов и на следующем разборе проверить объём размещений"
    ],
    [
        "Which advertisers should the team approach first to grow Yandex’s display ad sales?",
        "Assess how the number of active advertisers and their average spend affect sales",
        "Rank gaps against target by value to identify the accounts that matter most to the overall result",
        "Compare the same months in both years and account separately for new and lost advertisers",
        "Compare sales for the same accounts and ad formats in both periods using last year’s prices",
        "Comparing ad volumes at last year’s prices isolates the contribution of demand from existing clients",
        "Agree offers for priority accounts with sales leaders and check booking volumes at the next review"
    ]),
    "yandex-sales-efficiency": (
    [
        "Какую дополнительную выручку может получить Яндекс, если продавцы будут уделять больше времени клиентам?",
        "Оценить, сколько часов можно освободить, какую их долю займут продажи и сколько принесёт дополнительный час",
        "Выделить задачи, которые можно сократить, ведь часть работы вне продаж нужна для обслуживания клиентов",
        "Проверить по данным всероссийского аудита, можно ли снизить долю времени вне продаж на 10 процентных пунктов",
        "Умножить дополнительные часы работы с клиентами за год на ожидаемую выручку за каждый такой час",
        "Прогноз зависит от двух условий. Освободившееся время уходит на продажи, и дополнительные часы приносят ожидаемую выручку",
        "Сравнить, как изменились время на продажи и выручка у участников пилотного проекта и у похожей группы"
    ],
    [
        "How much extra revenue could Yandex earn if salespeople spent more time with clients?",
        "Estimate hours saved, the share spent with clients and the revenue from each extra client hour",
        "Identify which tasks to shorten first, since some work outside sales is essential to client service",
        "Use the nationwide time study to test whether the share of time spent outside sales can fall by 10 percentage points",
        "Multiply extra client hours per year by the expected revenue per additional hour",
        "The forecast depends on how much time shifts to selling and how much revenue those extra hours generate",
        "Run a pilot and compare changes in selling time and revenue with those of a similar team"
    ]),
}


# Three specific decision branches, shared by the Russian and English case layouts.
BRANCHES = {
    "agri-market-model": (
        ("Экономика поставки", "Сравнение маршрутов", "Выбор поставщика"),
        ("Cost to serve", "Route comparison", "Supplier choice")),
    "agribusiness-digital-portfolio": (
        ("Загрузка команды", "Готовность к приёмке", "Приоритет проекта"),
        ("Team capacity", "Readiness for acceptance", "Project priority")),
    "ai-recruitment": (
        ("Требования к аналитику", "Проверка по одной задаче", "Приглашение на интервью"),
        ("Skills required", "A common work sample", "Interview shortlist")),
    "apparel-sell-side": (
        ("Условия продажи", "Сравнение предложений", "Риски для собственника"),
        ("Terms of sale", "Comparing offers", "Seller exposure")),
    "b2b-saas": (
        ("Источники роста", "Причины отказов", "Вклад в целевую выручку"),
        ("Sources of growth", "Why prospects decline", "Revenue gap")),
    "bakery-distributor-bi": (
        ("Объём продаж", "Сопоставимые периоды", "Вклад торговых точек"),
        ("Sales volume", "Comparable periods", "Outlet performance")),
    "bank-lean-construction": (
        ("Структура затрат", "Проверка смет", "Окупаемость внедрения"),
        ("Cost structure", "Checking estimates", "Payback")),
    "boutique-competitive-research": (
        ("Запрос клиента", "Сравнение предложений", "Позиционирование"),
        ("Client need", "Competing offers", "Market position")),
    "coal-fleet-efficiency": (
        ("Время работы машин", "Причины простоев", "Резерв мощности"),
        ("Machine hours", "Causes of downtime", "Available capacity")),
    "consumer-buy-side": (
        ("Устойчивая прибыль", "Проверка прогноза", "Условия покупки"),
        ("Recurring earnings", "Testing the forecast", "Purchase terms")),
    "defi-fundraising": (
        ("Профиль фонда", "История инвестиций", "Приоритет переговоров"),
        ("Fund profile", "Investment track record", "Outreach priorities")),
    "developer-workforce": (
        ("Нагрузка по функциям", "Нормы времени", "План численности"),
        ("Workload by function", "Time per task", "Staffing plan")),
    "development-financial-model": (
        ("График вложений", "Денежный поток", "Пик финансирования"),
        ("Investment timing", "Cash flow", "Peak funding need")),
    "fmcg-buy-side": (
        ("Денежный поток завода", "Цена и сумма кредита", "Запас по платежам"),
        ("Plant cash flow", "Price and debt capacity", "Debt service headroom")),
    "glonass-incentives": (
        ("Связь целей и премий", "Пересчёт по кварталам", "Выбор формулы"),
        ("Incentive drivers", "Quarterly comparison", "Bonus formula")),
    "glonass-international": (
        ("Спрос по странам", "Проверка у покупателей", "Состав предложения"),
        ("Local demand", "Buyer validation", "Offer design")),
    "glonass-logistics": (
        ("Задачи участников рейса", "Повторный ввод данных", "Состав сервиса"),
        ("Shipper and carrier needs", "Duplicate data entry", "Service scope")),
    "glonass-office": (
        ("Задачи проектного офиса", "Инвестиционная заявка", "Решение комитета"),
        ("Office mandate", "Investment proposal", "Committee decision")),
    "glonass-satellite": (
        ("Потребность в связи", "Тарифы и объём услуг", "Разрыв до цели"),
        ("Connectivity needs", "Pricing and volume", "Revenue gap")),
    "glonass-strategy": (
        ("Источники EBITDA", "Вклад за пять лет", "Состав портфеля"),
        ("EBITDA drivers", "Five-year contribution", "Portfolio mix")),
    "glonass-uav": (
        ("Сегменты рынка", "Частота полётов", "Выбор пилотного клиента"),
        ("Market segments", "Flight frequency", "Pilot customer")),
    "hotel-valuation": (
        ("Объём строительства", "Обоснование сметы", "Бюджет для переговоров"),
        ("Construction scope", "Estimate validation", "Budget for negotiations")),
    "it-pricing-benchmark": (
        ("Состав тарифов", "Цена сопоставимых услуг", "Границы пакета"),
        ("Services included", "Like-for-like prices", "Plan limits")),
    "kazakhstan-media-bi": (
        ("Источники выручки", "Вклад сегментов", "Фокус продаж"),
        ("Revenue drivers", "Segment contribution", "Sales priorities")),
    "manufacturing-management-reporting": (
        ("Путь данных из 1С", "Сверка с документами", "Приёмка отчёта"),
        ("Data flow from 1C", "Source reconciliation", "Report acceptance")),
    "middle-east-sustainability": (
        ("Цели инвестиций", "Сопоставимый эффект", "Отбор инициатив"),
        ("Investment goals", "Comparing impact", "Project selection")),
    "mos-product-funnel": (
        ("Путь пользователя", "Сравнение переходов", "Точка потери заявок"),
        ("User journey", "Step conversion", "Where users drop off")),
    "nationwide-price-monitoring": (
        ("Охват рынка", "Сопоставимость цен", "Выбор источников"),
        ("Market coverage", "Price comparability", "Source selection")),
    "online-sales-strategy": (
        ("Путь заказа", "Причины задержек", "Приоритет изменений"),
        ("Order journey", "Sources of delay", "Improvement priorities")),
    "procurement-ai": (
        ("Качество карточек", "Сравнение правок", "Условия приёмки"),
        ("Record quality", "Editing effort", "Acceptance criteria")),
    "product-mix-margin": (
        ("Вклад партии", "Маржа за час упаковки", "Выбор заказа"),
        ("Contribution per batch", "Margin per packing hour", "Order selection")),
    "pulp-hse-workforce": (
        ("Нагрузка службы", "Время на документы", "Численность команды"),
        ("Safety team workload", "Time spent on paperwork", "Staffing needs")),
    "qsr-customer-experience": (
        ("Путь гостя", "Сравнение очередей", "Выбор пилота"),
        ("Guest journey", "Queue comparison", "Pilot selection")),
    "regional-transport-strategy": (
        ("Время в пути", "Сравнение маршрутов", "Условия запуска"),
        ("Journey time", "Route comparison", "Launch criteria")),
    "steel-transformation": (
        ("Потери выпуска", "Сопоставимые смены", "Пересмотр плана"),
        ("Lost output", "Comparable shifts", "Revising the target")),
    "taxi-launch-model": (
        ("Экономика поездки", "Условия оплаты", "Порог окупаемости"),
        ("Trip economics", "Driver compensation", "Break-even point")),
    "telecom-analyst-training": (
        ("Навыки аналитика", "Проверка отчёта", "Обратная связь"),
        ("Analyst skills", "Report validation", "Feedback")),
    "uzbek-bank-kpi": (
        ("Цели банка", "Отклонения от плана", "Приоритет разбора"),
        ("Bank targets", "Variance to plan", "Review priorities")),
    "veterinary-records": (
        ("Полнота записей", "Контрольная выборка", "Готовность к анализу"),
        ("Record completeness", "Sample audit", "Readiness for analysis")),
    "video-streaming-product-strategy": (
        ("Задача зрителя", "Тест сценария", "Выбор функции"),
        ("Viewer needs", "Usability test", "Feature selection")),
    "warehouse-sublease-model": (
        ("Экономика склада", "Доход с метра", "Порог загрузки"),
        ("Warehouse costs", "Income per square metre", "Break-even occupancy")),
    "yandex-client-development": (
        ("Цели рекламодателя", "Группа сравнения", "Расширение программы"),
        ("Advertiser goals", "Comparison group", "Programme expansion")),
    "yandex-client-portfolios": (
        ("Профиль рекламодателя", "Сравнение портфелей", "Принцип распределения"),
        ("Advertiser profile", "Portfolio comparison", "Assignment rule")),
    "yandex-sales": (
        ("Источники роста", "Динамика размещений", "Приоритет клиентов"),
        ("Sales drivers", "Ad placement trends", "Account priorities")),
    "yandex-sales-efficiency": (
        ("Время на продажи", "Потенциал выручки", "Проверка прогноза"),
        ("Time spent selling", "Revenue potential", "Forecast validation")),
}
