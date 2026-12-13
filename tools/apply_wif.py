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




PAIRS2 = [
    ('На одной улице кто-то замечает блик в окне, кто-то — тень на стене. В World In Focus мы собираем фотографии разных людей, чтобы увидеть знакомые места их глазами.', 'На одной улице кто-то замечает блик в окне, кто-то — тень на стене. Я собираю свои кадры, чтобы показать знакомые места такими, какими вижу их сам.'),
    ('On the same street, one of us sees a reflection in a window, another a shadow on a wall. World In Focus brings different photographers together to see familiar places through their eyes.', 'On the same street, one person notices a reflection in a window, another a shadow on a wall. I collect my own frames to show familiar places the way I see them.'),
    ('World In Focus начался с канала в Telegram. Его создал @CorruptMemory. У дневника несколько авторов, и у каждого свой взгляд. В одной ленте встречаются и звёздное небо, и свет жёлтого фонаря у дома.', 'World In Focus начался с канала в Telegram, который я веду. Здесь только мои кадры: от звёздного неба до света фонаря у дома.'),
    ('World In Focus began as a Telegram channel created by @CorruptMemory. Several photographers share this diary, each with a different eye. A starry sky and the light of a street lamp near home sit side by side.', 'World In Focus began as a Telegram channel I run. Every photograph here is mine — from a starry sky to the light of a street lamp near home.'),
    ('Для сайта мы выбрали 51 фотографию. В архиве можно искать по темам, а в сериях смотреть кадры подряд. В серии «Свет рядом» за закатом над водой идёт жёлтый фонарь, а следом — лестница в полосах солнца.', 'Для сайта я выбрал 51 фотографию. В архиве можно искать по темам, а в сериях смотреть кадры подряд.'),
    ('There are 51 photographs on the site. Browse by subject in the archive or see them in sequence. In “Light, close by”, sunset over water gives way to a lamp and a sunlit staircase.', 'I picked 51 photographs for this site. Browse by subject in the archive or see them in sequence.'),
    ('В канале выходят работы разных фотографов. Свой кадр тоже можно предложить редакции. Пришлите его в личные сообщения канала и укажите, как подписать вашу работу.', 'В канале только мои работы. Если хотите предложить съёмку или совместный проект — напишите мне в личные сообщения канала.'),
    ('The channel features work by several photographers. You can send a photograph of your own to the editors. Tell us how you would like to be credited in the post.', 'The channel features only my work. If you would like to propose a shoot or a collaboration, message me on Telegram.'),
    ('Откройте личные сообщения канала, прикрепите свой снимок файлом и добавьте имя или ник для подписи. Если это серия, укажите порядок кадров.', 'Напишите мне в Telegram: расскажите, что хотите снять, где и когда. Я отвечу и предложу варианты по свету и месту.'),
    ('Open the channel inbox, attach your photograph as a file, and include the name or handle to credit. For a series, tell us the order of the images.', 'Message me on Telegram and tell me what you would like to shoot, where and when. I will reply with ideas for light and location.'),
    ('Загляните в подпись к публикации в Telegram. Если имени там нет, пришлите нам название фотографии с сайта или ссылку на пост. Так нам будет проще найти автора.', 'Если подписи нет, пришлите мне название кадра с сайта или ссылку на пост — так проще найти нужный файл.'),
    ('Check the Telegram caption. If there is no credit, send us the title from this site or a link to the post to help us identify the photographer.', 'If a caption is missing, send me the title from this site or a link to the post and I will find the file.'),
    ('Как связаться с командой?', 'Как со мной связаться?'),
    ('How can I reach the team?', 'How can I get in touch?'),
    ('Авторы работ', 'Мои работы'),
    ('Photographers', 'Автор'),
    ('Общий фотодневник в Telegram. Снимаем город, природу и то, что между ними.', 'Мой фотодневник в Telegram. Снимаю город, природу и то, что между ними.'),
    ('A shared photo diary on Telegram. We photograph the city, nature and the space in between.', 'My photo diary on Telegram. I photograph the city, nature and the space in between.'),
    ('Кнопки связи ведут в Telegram. Вы сами выбираете, что отправить команде. У Telegram, Instagram и TikTok свои правила обработки данных. По вопросам об опубликованных материалах напишите нам.', 'Кнопки связи ведут в Telegram. Вы сами выбираете, что мне отправить. У Telegram, Instagram и TikTok свои правила обработки данных. По вопросам об опубликованных материалах напишите мне.'),
    ('Contact links open Telegram. You choose what to send to the team. Telegram, Instagram and TikTok have their own privacy policies. Contact us about material published here.', 'Contact links open Telegram. You choose what to send me. Telegram, Instagram and TikTok have their own privacy policies. Message me about anything published here.'),
    ('Права на снимки остаются у их авторов. В канале публикуются работы нескольких человек. Если вы не нашли подпись, уточните у команды, кому принадлежит кадр.', 'Права на все снимки принадлежат мне. Если не нашли подпись, напишите мне — подскажу, что за кадр.'),
    ('Photographers retain the rights to their photographs. Several people contribute to the channel. Ask the team about any missing credits.', 'All photographs are mine and remain my property. If a caption is missing, message me and I will identify the frame.'),
    ('Написать автору', 'Написать мне'),
    ('Уточнить авторство', 'Написать мне'),
    ('Message the author', 'Message me'),
    ('Присылайте свои фотографии или работы, на публикацию которых у вас есть разрешение. Укажите автора, желаемую подпись и где можно показать снимок — в канале, на сайте или в обоих местах. Отправка не гарантирует публикацию.', 'Если хотите предложить съёмку или совместный проект, напишите мне в Telegram: идею, место и дату. Я отвечу.'),
    ('Send photographs or work you have permission to publish. Include the author, the credit you would like, and where it may appear — the channel, the site, or both. Sending a photo does not guarantee publication.', 'If you would like to propose a shoot or a collaboration, message me on Telegram with the idea, the place and the date. I will reply.'),
    ('В «Избранном» нажмите на фотографию, затем выберите «Во весь экран». В сериях и архиве достаточно одного нажатия. Листайте свайпом или стрелками клавиатуры.', 'Нажмите на фотографию — откроется окно просмотра. Кнопка «Во весь экран» развернёт кадр на весь экран. Листайте свайпом или стрелками клавиатуры.'),
    ('In Selected works, click a photograph and then Full screen. In Series and Archive, a single tap opens it. Swipe or use the arrow keys to browse.', 'Tap a photograph to open the viewer. The Full screen button expands the frame. Swipe or use the arrow keys to browse.'),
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


def _inject_fix(html: str) -> str:
    """Поведение просмотра (окно + кнопка полного экрана)."""
    import os as _os
    if not _os.path.isfile(_os.path.join(SITE, "assets", "wif-fix.js")):
        return html
    html = re.sub(r'\s*<script src="assets/wif-fix\.js"[^>]*></script>', "", html)
    return html.replace("</body>", '<script src="assets/wif-fix.js" defer></script>\n</body>', 1)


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

    for a, b in PAIRS2:
        if a in html:
            html = html.replace(a, b)

    html = re.sub(r'data-en="[^"]*Ask the team[^"]*"',
                  'data-en="All photographs are mine and remain my property. If a caption is missing, message me."',
                  html)

    html = _scrub_card(html)
    html = _strip_version(html)
    html = _inject_newyear(html)
    html = _inject_blue(html)
    html = _inject_fix(html)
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
