"""Centre the choices of a menu in its window.

The Japanese pads every choice with spaces to one width and the window is that width plus a column on each side.
English letters differ in width, so centre() replaces the spaces round each choice with the ones that put its drawn
letters in the middle: full-width ones first (16 px in 2 bytes, and they must start on a whole 4 px), then 4 px ones.
The space
before each choice goes, so the highlight bar runs from margin to margin. Menus the Japanese does not pad (lists, forms, stat tables) are left alone.
"""

import re

ITEM = re.compile(r'(^|\{n\})( ?)(\{ESC \[\}\d\d)(.*?)(\{ESC \]\})')
ICON = re.compile(r'\{ESC #\}..\{ESC #\}')
HALF = re.compile(r'[\x00-\x7f｡-ﾟ]')
COLUMN = 8
WIDE = 16   # px of a full-width space
# Centred although the Japanese is not padded: Study/Work/Rest, whose Japanese labels are all one width
WINDOWS = {'023:0876': 8}


def columns(key: str, jp: str) -> int | None:
    """The columns of the window a Japanese menu line is centred in; None when it is not a centred menu."""
    if key in WINDOWS:
        return WINDOWS[key]
    items = ITEM.findall(jp)
    if not items or len(items) != jp.count('{ESC [}') or any(lead != ' ' for _, lead, *_ in items):
        return None
    sizes = {sum(1 if HALF.match(c) else 2 for c in ICON.sub('　', words)) for *_, words, _ in items}
    return sizes.pop() + 2 if len(sizes) == 1 and '{ESC %}' not in jp else None


def centre(text: str, cols: int, width) -> str:
    """text with each choice's letters in the middle of that many columns. width: a string's drawn width in pixels."""
    space = width(' ')

    def item(m: re.Match) -> str:
        words = m[4].strip(' ')
        left = (cols * COLUMN - width(words)) / 2
        wide, rest = divmod(max(0, round(left / space)) * space, WIDE)
        return m[1] + m[3] + '\u3000' * wide + ' ' * (rest // space) + words + m[5]
    return ITEM.sub(item, text)


def apply(english: dict, jp: dict, width) -> int:
    """Centre every menu of the script in place; how many lines were menus."""
    n = 0
    for key, v in jp.items():
        if english.get(key) and (cols := columns(key, v['jp'])):
            english[key] = centre(english[key], cols, width)
            n += 1
    return n
