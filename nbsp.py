"""Keep short Russian prepositions and their complements together in rendered HTML."""
import re
from pathlib import Path

NB = "\u00a0"
SHORT = ("а и в во к ко с со у о об обо на по до за от из под над при про без для "
         "изо ото подо надо из-за из-под перед через")
UNITS = ("млн млрд тыс руб рублей лет года год году дней дня день недель недели неделю "
         "месяцев месяца месяц сотрудников сотрудника человек проектов проекта "
         "проект часов часа раз мин сек кг км м")
BREAKABLE = r"[ \t\r\n]+"
PAIRS = re.compile(
    rf"(?<![\w/-])(?:{'|'.join(SHORT.split())})\b(?P<after>{BREAKABLE})(?=[\w«„“(\d$])"
    rf"|(?<=\d)(?P<unit>{BREAKABLE})(?=(?:{'|'.join(UNITS.split())})\b|%)"
    rf"|(?P<dash> )(?=– )", re.I)
TOKEN = re.compile(r"""<!--.*?-->|<(?P<skip>script|style|svg|pre|code|textarea)\b[^>]*>.*?</(?P=skip)\s*>|</?[a-z](?:[^>"']|"[^"]*"|'[^']*')*>""", re.I | re.S)
INLINE = re.compile(r"</?(?:a|b|strong|em|i|span|small|time|sup|sub|abbr|mark)\b", re.I)


def protect_flow(parts):
    # Inline markup can split either half of a pair, including the space itself.
    visible = "".join(part for part in parts if not part.startswith("<"))
    edits = {}
    for match in PAIRS.finditer(visible):
        start, end = match.span(match.lastgroup)
        edits[start] = NB
        edits.update((i, "") for i in range(start + 1, end))
    if not edits:
        return "".join(parts)
    result, pos = [], 0
    for part in parts:
        if not part.startswith("<"):
            part_len = len(part)
            part = "".join(edits.get(i, char) for i, char in enumerate(part, pos))
            pos += part_len
        result.append(part)
    return "".join(result)


def typeset(html):
    if not re.search(r'<html\b[^>]*\blang=["\']ru["\']', html, re.I):
        return html
    head = re.search(r"<body\b[^>]*>", html, re.I)
    if not head:
        return html
    pos, flow, out = head.end(), [], [html[:head.end()]]
    for tag in TOKEN.finditer(html, pos):
        flow.append(html[pos:tag.start()])
        if INLINE.match(tag[0]):
            flow.append(tag[0])
        else:
            out.extend((protect_flow(flow), tag[0]))
            flow = []
        pos = tag.end()
    flow.append(html[pos:])
    return "".join(out) + protect_flow(flow)


def self_check():
    sample = ('<html lang="ru"><body><p>Работа с <b>данными</b> и\n  с командой</p>'
              '<p><em>До</em> <a href="/по ссылке">встречи</a>, из-за спроса</p>'
              '<p>130 % за 3 года</p><p>в</p> <p>команде</p><pre>в тексте</pre>'
              '<svg><text>по точкам</text></svg><script>var v = "из файла"</script></body></html>')
    expected = (sample.replace("с <b>", "с" + NB + "<b>").replace("и\n  с ", "и" + NB + "с" + NB)
                .replace("</em> <a", "</em>" + NB + "<a").replace("из-за ", "из-за" + NB)
                .replace("130 % за 3 года", "130" + NB + "% за" + NB + "3" + NB + "года"))
    assert typeset(sample) == typeset(expected) == expected
    english = sample.replace('lang="ru"', 'lang="en"')
    assert typeset(english) == english


if __name__ == "__main__":
    self_check()
    for page in Path(__file__).parent.rglob("*.html"):
        original = page.read_text()
        updated = typeset(original)
        if updated != original:
            page.write_text(updated)
