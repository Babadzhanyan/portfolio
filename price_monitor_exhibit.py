"""Public price-monitoring diagram for the case page and catalogue dialog."""
from html import escape


def price_monitor_exhibit(lang):
    if lang == "en":
        heading = "How market prices become comparable"
        register = "research records"
        scope = "Sources, responses and samples. A source or product can appear more than once"
        observation = "One comparable observation"
        channels = "Producer, retail or marketplace"
        fields = ("Price per kg", "Price type", "Date observed", "Region")
        decision = "Choosing a source for the dashboard demo"
        criteria = ("Market coverage", "Update frequency", "Usage rights", "Access cost")
    else:
        heading = "Как сопоставить рыночные цены"
        register = "записей в исследовании"
        scope = "Источники, ответы и образцы. Один источник или товар может встречаться несколько раз"
        observation = "Одно ценовое наблюдение"
        channels = "Производитель, розница или маркетплейс"
        fields = ("Цена за кг", "Тип цены", "Дата наблюдения", "Регион")
        decision = "Как выбрать источник для демо-панели"
        criteria = ("Охват рынка", "Частота обновления", "Права на данные", "Стоимость доступа")

    # Each square represents one research record. The grid encodes no category split.
    squares = " ".join(
        f"M{(index % 16) * 8} {(index // 16) * 8}h5v5h-5z"
        for index in range(109)
    )
    grid = (f'<svg class="price-register-grid" viewBox="0 0 125 53" width="125" height="53" '
            f'focusable="false" aria-hidden="true"><path d="{squares}"/></svg>')
    field_list = "".join(f"<li>{escape(field)}</li>" for field in fields)
    source_icons = (
        '<path d="M16 9c0 4-6 9-6 9s-6-5-6-9a6 6 0 1 1 12 0z"/><circle cx="10" cy="9" r="2"/>',
        '<circle cx="10" cy="10" r="7"/><path d="M10 5v5l3 2"/>',
        '<path d="m10 2 6 2.5v5.3c0 3.1-2.2 5.7-6 7.8-3.8-2.1-6-4.7-6-7.8V4.5z"/><path d="m7.4 9.8 1.7 1.7 3.5-3.8"/>',
        '<path d="M4 3h7l6 6-7 7-6-6z"/><circle cx="7.6" cy="6.6" r=".9"/>',
    )
    criteria_list = "".join(
        f'<li><svg viewBox="0 0 20 20" width="20" height="20" focusable="false" '
        f'aria-hidden="true">{icon}</svg><span>{escape(label)}</span></li>'
        for label, icon in zip(criteria, source_icons)
    )
    return (
        '<figure class="case-exhibit price-study-figure">'
        f'<figcaption>{escape(heading)}</figcaption>'
        '<div class="price-study-layout"><div class="price-study-register">'
        f'<div class="price-study-count"><strong>109</strong>{grid}</div>'
        f'<span class="price-register-label">{escape(register)}</span>'
        f'<p class="price-study-note">{escape(scope)}</p></div>'
        '<div class="price-study-quote">'
        f'<span class="price-quote-heading">{escape(observation)}</span>'
        f'<p class="price-quote-channel">{escape(channels)}</p>'
        f'<ul class="price-quote-fields" role="list">{field_list}</ul></div></div>'
        '<div class="price-study-decision">'
        f'<span class="price-decision-heading">{escape(decision)}</span>'
        f'<ul class="price-source-criteria" role="list">{criteria_list}</ul>'
        '</div></figure>'
    )
