"""Пост-обработка страницы на основе рабочего шаблона из репозитория.

Строковые замены — без пересборки DOM, поэтому структура и скрипты
остаются ровно такими, какие нужны сайту (type="module", importmap и т.д.).

Шаблон: tools/index.base.html (исходный index.html репозитория).
Результат: index.html
"""
from __future__ import annotations

import json
import os
import re
import sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(SITE, "tools", "index.base.html")
INDEX = os.path.join(SITE, "index.html")
OVERRIDES = os.path.join(SITE, "assets", "text-overrides.json")
TUNING_CSS = "assets/tuning.css"
TUNING_JS = "assets/tuning.js"

# ---------------------------------------------------------------- замены
PAIRS = [
    ("https://t.me/QuietLightPhoto?direct", "https://t.me/dikiykadr?direct"),
    ("https://t.me/QuietLightPhoto", "https://t.me/dikiykadr"),
    ("@QuietLightPhoto", "@CorruptMemory"),
    ("QuietLightPhoto", "CorruptMemory"),
    ("https://www.instagram.com/quiet.light.photo/", "https://t.me/CorruptMemory"),
    ("@quiet.light.photo", "@CorruptMemory"),
    ("quiet.light.photo", "dikiykadr"),
    ("aessqqwx.github.io/Quiet-Light/", "worldinfocus.ru/"),
    ("@aessqqwx", "@CorruptMemory"),
    ("aessqqwx", "CorruptMemory"),

    ("<b>Quiet <em>Light</em></b>", "<b>World <em>In Focus</em></b>"),
    ("<span>Quiet <em>Light</em></span>", "<span>World <em>In Focus</em></span>"),
    ("QUIET LIGHT", "WORLD IN FOCUS"),
    ("Quiet Light", "World In Focus"),
    ("quiet light.", "world in focus."),
    ("QuietLight", "WorldInFocus"),

    ("О канале и создателях", "О фотографе"),
    ("Кто ведёт канал", "Кто снимает"),
    ("Чьи здесь фотографии", "Чьи это фотографии"),
    ("Создатель и главный модератор", "Автор"),
    ("Совладельцы и администраторы", "Съёмки"),
    ("Написать в канал", "Написать мне"),
    ("Предложить фото", "Написать мне"),
    ("Предложить фотографию", "Заказать съёмку"),
    ("Пусть света будет больше.", "Спасибо, что заглянули."),
]


def _esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _apply_text_overrides(html: str) -> tuple[str, int]:
    """Правки из редактора: по позиции среди data-ru в шаблоне."""
    if not os.path.isfile(OVERRIDES):
        return html, 0
    try:
        with open(OVERRIDES, encoding="utf-8") as fh:
            ov = json.load(fh)
    except (OSError, ValueError):
        return html, 0
    if not ov:
        return html, 0

    originals = re.findall(r'data-ru="([^"]*)"', html)
    counter = {"i": -1}

    def repl(match: re.Match) -> str:
        counter["i"] += 1
        item = ov.get(str(counter["i"]))
        if not item:
            return match.group(0)
        return 'data-ru="' + _esc(item.get("ru") or match.group(1)) + '"'

    html = re.sub(r'data-ru="([^"]*)"', repl, html)

    applied = 0
    for i, old in enumerate(originals):
        item = ov.get(str(i))
        if not item:
            continue
        new = item.get("ru") or old
        if new == old:
            continue
        needle = ">" + _esc(old) + "<"
        if needle in html:
            html = html.replace(needle, ">" + _esc(new) + "<")
            applied += 1
    return html, applied


def _drop_dialog(html: str) -> tuple[str, int]:
    """Убирает диалог доната с чужим номером карты."""
    n = 0
    for _ in range(5):
        m = re.search(r'<dialog[^>]*id="donate[^"]*"[^>]*>.*?</dialog>', html, re.S)
        if not m:
            break
        html = html[:m.start()] + html[m.end():]
        n += 1
    return html, n


def _scrub_card(html: str) -> str:
    return re.sub(r"\b\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\b", "", html)


def _strip_version(html: str) -> str:
    """Убирает ?v= у скриптов — иначе браузер держит старый кэш."""
    return re.sub(r'(src="[^"]*?)\?v=[a-z0-9]+"', r'\1"', html)


def _inject_newyear(html: str) -> str:
    """Ёлки и гирлянда — только если включено в настройках редактора."""
    import json as _json
    import os as _os
    enabled = True
    cfg = _os.path.join(SITE, "assets", "tuning.json")
    if _os.path.isfile(cfg):
        try:
            with open(cfg, encoding="utf-8") as fh:
                enabled = bool(_json.load(fh).get("newyear", True))
        except (OSError, ValueError):
            enabled = True

    html = re.sub(r'\s*<link rel="stylesheet" href="assets/newyear\.css">', "", html)
    html = re.sub(r'\s*<script src="assets/newyear\.js"></script>', "", html)
    if not enabled:
        return html
    if not _os.path.isfile(_os.path.join(SITE, "assets", "newyear.js")):
        return html
    tags = ('\n<link rel="stylesheet" href="assets/newyear.css">'
            '\n<script src="assets/newyear.js" defer></script>')
    return html.replace("</head>", tags + "\n</head>", 1)


def _inject_blue(html: str) -> str:
    """Синий акцент — вставляем сразу после основного стиля."""
    import os as _os
    if not _os.path.isfile(_os.path.join(SITE, "assets", "blue.css")):
        return html
    html = re.sub(r'\s*<link rel="stylesheet" href="assets/blue\.css">', "", html)
    # вставляем после styles.css
    if '<link rel="stylesheet" href="./styles.css">' in html:
        return html.replace('<link rel="stylesheet" href="./styles.css">',
                            '<link rel="stylesheet" href="./styles.css">\n<link rel="stylesheet" href="assets/blue.css">', 1)
    if '<link rel="stylesheet" href="styles.css">' in html:
        return html.replace('<link rel="stylesheet" href="styles.css">',
                            '<link rel="stylesheet" href="styles.css">\n<link rel="stylesheet" href="assets/blue.css">', 1)
    return html.replace("</head>", '<link rel="stylesheet" href="assets/blue.css">\n</head>', 1)


def _inject_tuning(html: str) -> str:
    html = re.sub(r'\s*<link rel="stylesheet" href="assets/tuning\.css">', "", html)
    html = re.sub(r'\s*<script src="assets/tuning\.js"></script>', "", html)
    extra = ""
    if os.path.isfile(os.path.join(SITE, TUNING_CSS)):
        extra += '\n<link rel="stylesheet" href="assets/tuning.css">'
    if os.path.isfile(os.path.join(SITE, TUNING_JS)):
        extra += '\n<script src="assets/tuning.js"></script>'
    if extra:
        html = html.replace("</head>", extra + "\n</head>", 1)
    return html



STUB = """<div hidden aria-hidden="true" style="display:none">
<span id="card-number"></span><button type="button" id="copy-card"></button>
<button type="button" id="support"></button><dialog id="donate-dialog"></dialog>
</div>"""


def _inject_stub(html: str) -> str:
    """Скрипт сайта ждёт элементы донат-блока; донат удалён, оставляем скрытые заглушки."""
    if 'id="copy-card"' in html:
        return html
    return html.replace("</body>", STUB + "\n</body>", 1)


def main() -> int:
    if not os.path.isfile(BASE):
        print("нет шаблона tools/index.base.html")
        return 1
    with open(BASE, encoding="utf-8") as fh:
        html = fh.read()

    html, dropped = _drop_dialog(html)
    html, overrides_applied = _apply_text_overrides(html)

    replaced = 0
    for a, b in PAIRS:
        if a in html:
            replaced += html.count(a)
            html = html.replace(a, b)

    html = _scrub_card(html)
    html = _strip_version(html)
    html = _inject_newyear(html)
    html = _inject_blue(html)
    html = _inject_tuning(html)
    html = _inject_stub(html)

    with open(INDEX, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)

    left = {w: html.count(w) for w in ("Quiet", "quiet", "aessqqwx", "QuietLightPhoto")
            if html.count(w)}
    print(f"диалогов удалено: {dropped}")
    print(f"замен: {replaced}")
    print(f"правок текста применено: {overrides_applied}")
    print("остатки:", left if left else "нет")
    print("type=module:", html.count('type="module"'))
    return 0


if __name__ == "__main__":
    sys.exit(main())
