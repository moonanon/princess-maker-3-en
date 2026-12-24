"""The title logo at the end of the opening in English: the Japanese letters go, the moon behind them comes from the frames
before the logo fades in, and the crescent and the ribbon stay the movie's own.

Everything is made from the player's movie; nothing of the picture is kept here.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = Path(__file__).resolve().parents[2] / 'src' / 'font'
TITLE, SUBTITLE = 'Princess Maker', 'FAERY TALES COME TRUE'
CLEAN, FIRST, STILL, LAST = 2407, 2408, range(2460, 2500), 2541     # frame numbers: no logo yet, fading in, at rest, black
W, H = 640, 240
KANA = (78, 70, 593, 114)           # the letters and their shadow: left, top, right, bottom
TAIL = (76, 99, 116, 113)           # where the first letter's tail lies on the crescent
RIBBON = (200, 117, 450, 127)       # the words on the ribbon
EDGE = (37, 62, 83, 110, 133, 167, 473, 520, 567, 590, 613), (90, 103, 108, 112, 115, 118, 116, 112, 107, 99, 86)
MIRROR = 11                         # the crescent's halves match when the turned picture moves this far right


def blur(a: np.ndarray, x: float, y: float) -> np.ndarray:
    """Gaussian blur of a (rows, columns, channels) picture, edges held."""
    for axis, s in ((1, x), (0, y)):
        r = int(3 * s) + 1
        k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2)
        pad = [(r, r) if n == axis else (0, 0) for n in range(a.ndim)]
        a = np.apply_along_axis(np.convolve, axis, np.pad(a, pad, 'edge'), k / k.sum(), 'valid')
    return a


def spread(m: np.ndarray, x: int, y: int) -> np.ndarray:
    """The mask, grown by x columns and y rows."""
    return np.max([np.roll(m, (j, i), (0, 1)) for i in range(-x, x + 1) for j in range(-y, y + 1)], 0)


def drift(n: int) -> tuple[float, float, float]:
    """How far the moon still has to go at frame n: (zoom, right, down). It eases out and rests at frame 2456."""
    left = max(0, 2456 - n) / 56
    return 1 + .004 * left, *(np.interp(left * 56, *DRIFT[i]) for i in (0, 1))


STEPS = (0, 8, 16, 24, 28, 32, 36, 40, 44, 48, 52, 56)
DRIFT = ((STEPS, (0, .15, .7, 1.7, 2.7, 3.7, 4.7, 5.8, 6.8, 8.0, 9.2, 10.5)),
         (STEPS, (0, -.25, -.55, -1.1, -1.5, -1.9, -2.1, -2.55, -2.95, -3.3, -3.7, -4.25)))


def moved(picture: np.ndarray, a: int, b: int) -> np.ndarray:
    """Frame a's picture where the moon is at frame b."""
    (za, xa, ya), (zb, xb, yb) = drift(a), drift(b)
    z = za / zb
    way = z, 0, xa - z * xb, 0, z, ya - z * yb
    return np.stack([np.asarray(Image.fromarray(picture[..., c].astype(np.float32)).transform(
        (W, H), Image.AFFINE, way, Image.BICUBIC)) for c in range(3)], -1).astype(float)


def behind(frame: np.ndarray, clean: np.ndarray, n: int, logo: np.ndarray) -> np.ndarray:
    """What frame n shows behind the logo: the clean moon, in the light of what can be seen round the letters."""
    moon = moved(clean, CLEAN, n)
    seen = (~logo).astype(float)[..., None]
    seen[:12] = seen[-12:] = 0
    seen[:, 622:] = 0                                   # the moon came in from further right: nothing is known there
    near = blur((frame - moon) * seen, 14, 7) / np.maximum(blur(seen, 14, 7), 1e-3)
    return moon + near


def tall(mask: Image.Image) -> np.ndarray:
    return np.asarray(mask, float).reshape(H, 2, W).mean(1)[..., None] / 255


def text(at, words: str, font, gap: float = 0, move=(0, 0), stroke=0) -> Image.Image:
    im = Image.new('L', (W * 4, H * 8))
    wide = sum(font.getlength(c) + gap for c in words) - gap
    x = at[0] * 4 - wide / 2
    for c in words:
        ImageDraw.Draw(im).text((x + move[0] * 4, (at[1] + move[1]) * 4), c, font=font, anchor='ls', fill=255, stroke_width=stroke)
        x += font.getlength(c) + gap
    return im.resize((W, 2 * H), Image.LANCZOS)


def make(frames: dict) -> dict:
    """The parts every frame needs: the clean moon, the logo's place, and the English layer (colour, cover)."""
    clean, still = frames[CLEAN].astype(float), np.mean([frames[n] for n in STILL], 0)
    box = np.zeros((H, W), bool)
    box[66:158, 30:626] = True
    for _ in range(2):
        moon = behind(still, clean, STILL[0], box)
        logo = spread((abs(still - moon).max(-1) > 34) & (np.add.outer(np.arange(H) > 66, np.arange(W) * 0) > 0)
                      & (np.arange(H) < 158)[:, None], 3, 2)
        box = logo
    inside = lambda b: (slice(b[1], b[3]), slice(b[0], b[2]))
    above = np.arange(H)[:, None] < np.interp(np.arange(W), *EDGE)

    # the crescent under the first letter's tail: the other half of the crescent, turned round
    tail = np.zeros((H, W), bool)
    tail[inside(TAIL)] = True
    colour = np.roll(still[:, ::-1], MIRROR, 1).astype(float)
    patch = spread(tail, 4, 0) & ~above
    cover = patch.astype(float)[..., None]

    # the ribbon without its words
    at = inside(RIBBON)
    cut = still[at]
    dull = blur(np.asarray(Image.fromarray(cut.clip(0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)), float), 3, 1.2)
    bright = spread(cut.mean(-1) > dull.mean(-1) + 14, 1, 1)
    bright[:, :10] = bright[:, -10:] = False
    soft = blur(bright.astype(float)[..., None], .8, .5)
    colour[at], cover[at] = cut * (1 - soft) + (dull * 1.2 + 4) * soft, 1

    def over(c, k):
        nonlocal colour, cover
        both = k + cover * (1 - k)
        colour = (c * k + colour * cover * (1 - k)) / np.maximum(both, 1e-6)
        cover = both

    # the title: shadow, golden grain, light from the upper left
    font = ImageFont.truetype(str(FONT / 'Nunito-Bold.ttf'), 67 * 4)
    at = 332, 205
    dark = np.array((38., 52, 62))
    under = tall(text(at, TITLE, font, 10, (4, 7)).filter(ImageFilter.GaussianBlur(.8))) * .88
    face = tall(text(at, TITLE, font, 10))
    lit, low = (tall(text(at, TITLE, font, 10, m).filter(ImageFilter.GaussianBlur(.7))) for m in ((1.6, 2), (-1.6, -2)))
    grain = blur(np.random.default_rng(3).normal(0, 1, (H, W, 1)), .8, .5) * 1.6
    middle = np.exp(-.5 * ((np.arange(W) - 330) / 120) ** 2)[None, :, None]
    metal = np.array((236., 212, 160)) + grain * (6, 9, 14)
    metal = metal + (np.array((255, 250, 238)) - metal) * (.62 * middle)
    metal = metal + (255 - metal) * (.7 * (face - lit).clip(0, 1)) - 55 * (face - low).clip(0, 1)
    under = np.maximum(np.maximum(under, face), patch[..., None] * .5)
    over(metal, face)

    # capitals six rows high, on whole rows: small letters would have four rows each
    small = ImageFont.truetype(str(FONT / 'Nunito-Bold.ttf'), 17 * 4)
    over(np.array((214., 206, 180)), tall(text((325, 248), SUBTITLE, small, 4)))

    mask = np.zeros((H, W), bool)
    mask[inside(KANA)] = (logo & above)[inside(KANA)]
    mask |= tail & above
    place = np.maximum(blur(mask.astype(float)[..., None], .6, .4) * above[..., None], np.maximum(cover, under) > .02)
    place = np.where(patch[..., None], np.maximum(blur(tail.astype(float)[..., None], 1.3, .5), face), place)
    return dict(clean=clean, still=still, moon=moon, logo=logo, dark=dark, under=under, colour=colour, cover=cover,
                place=place)


def english(frame: np.ndarray, n: int, parts: dict) -> np.ndarray | None:
    if not FIRST <= n < LAST:
        return None
    frame, still = frame.astype(float), parts['still']
    if n < STILL[0]:
        moon = behind(frame, parts['clean'], n, parts['logo'])
        a, b = (frame - moon)[118:126, 220:430], (still - parts['moon'])[118:126, 220:430]
        shown, light = float(np.clip((a * b).sum() / (b * b).sum(), 0, 1)), 1
    else:
        light = float(np.clip((frame * still).sum() / (still * still).sum(), 0, 1))
        moon, shown = parts['moon'] * light, 1
    new = moon                                          # the gold fades in over its own shadow, which fades in too
    for colour, cover in ((parts['dark'], parts['under']), (parts['colour'], parts['cover'])):
        new = new * (1 - cover * shown) + colour * light * cover * shown
    return (frame * (1 - parts['place']) + new * parts['place']).clip(0, 255)
