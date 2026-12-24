#!/usr/bin/env python3
"""The opening movie in English: subtitles for what is said, the two lines of lettering at its start, the title logo.

    python3 tools/movie/make.py                    # build/movie/PM3.sectors, which tools/build.py puts on the disc
    python3 tools/movie/make.py --preview OUT.png  # the middle of every line, at the shape of a television

Only frames with English change; each keeps its sectors, its place and the sound between them. Needs numpy and Pillow.
"""
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO / 'tools' / 'disc')]
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import captions  # noqa: E402
import logo  # noqa: E402
import mdec  # noqa: E402
import pixels  # noqa: E402
from iso import RAW, Disc, BIN  # noqa: E402
from sector import fix_mode2_form1  # noqa: E402

NAME, OUT, FPS = 'PM3.STR', REPO / 'build' / 'movie' / 'PM3.sectors', 15
W, H = 640, 480                     # drawn at a television's shape, then squeezed to the movie's 240 rows
SUB, VERSE = (str(REPO / 'src' / 'font' / f) for f in ('Nunito-Bold.ttf', 'CrimsonPro-Bold.ttf'))
SIZE, ROW, LAST, WIDTH, FADE = 27, 33, 436, 560, .15


def squeeze(picture: np.ndarray) -> np.ndarray:
    return picture.reshape(H // 2, 2, *picture.shape[1:]).mean(1)


def subtitle(text: str) -> tuple[np.ndarray, np.ndarray]:
    """(colour, cover) of a subtitle."""
    font, lines = ImageFont.truetype(SUB, SIZE), text.split('\n')
    if (wide := max(map(font.getlength, lines))) > WIDTH:
        raise SystemExit(f'{text!r} is {wide:.0f} pixels wide, a row holds {WIDTH}')
    fill, edge = Image.new('L', (W, H)), Image.new('L', (W, H))
    for n, line in enumerate(lines):
        at = W // 2, LAST - ROW * (len(lines) - 1 - n)
        ImageDraw.Draw(fill).text(at, line, font=font, anchor='mm', fill=255)
        ImageDraw.Draw(edge).text(at, line, font=font, anchor='mm', fill=255, stroke_width=3)
    fill, edge = (squeeze(np.asarray(i, float))[..., None] / 255 for i in (fill, edge))
    return 255 * fill / np.maximum(edge, 1e-6), edge


def verse(text: str) -> tuple[np.ndarray, np.ndarray]:
    """(the glowing line, its flare), as light on black: white letters, a blue-green glow, a warm one further out."""
    font = ImageFont.truetype(VERSE, 36)
    letters = Image.new('L', (W, H))
    ImageDraw.Draw(letters).text((W // 2, H // 2), text, font=font, anchor='mm', fill=255, stroke_width=0)
    near, far, flare = (np.asarray(letters.filter(ImageFilter.GaussianBlur(r)), float)[..., None] for r in (5, 13, 9))
    light = np.asarray(letters, float)[..., None] + 1.1 * near * (.45, .85, .8) + 1.5 * far * (.6, .42, .3)
    return squeeze(light.clip(0, 255)), squeeze((light + 5 * flare).clip(0, 255))


def ramp(x):
    return np.clip(x, 0, 1)


def opening(t: float, made: dict) -> np.ndarray:
    """The verse at time t: the first line fades in, a flare runs along it, the second wipes over it and fades out."""
    (one, flare), (two, _) = (made[text] for *_, text in captions.VERSE)
    x = (np.arange(W) - 100) / (W - 200)
    shine = ramp(1 - np.abs(x - (t - 2.7) / 1.1) / .22)[None, :, None] if 2.4 < t < 4.2 else 0
    first = (one + (flare - one) * shine) * ramp((t - 1.3) / 1.4)
    wiped = ramp(((t - 7.2) / .9 - x) / .12 + .5)[None, :, None]
    return first * (1 - wiped) + two * wiped * ramp((12.9 - t) / 1.1)


def draw(picture: np.ndarray, t: float) -> np.ndarray | None:
    """The frame at time t in English, None where there is none."""
    if captions.VERSE[0][0] - .5 <= t < captions.VERSE[-1][1]:
        return opening(t, {text: verse(text) for *_, text in captions.VERSE})
    for start, end, text in captions.SPOKEN:
        if start <= t < end:
            colour, cover = subtitle(text)
            cover = cover * min(1, (t - start) / FADE + .3, (end - t) / FADE + .3)
            return picture * (1 - cover) + colour * cover
    return None


def fit(quant: int, blocks: list, old: np.ndarray, new: np.ndarray, room: int, all_new: bool) -> bytes:
    """The new frame in its room. Only the changed blocks are written anew; where that is too much, or the whole picture is
    ours (its black was stored at the finest step), all of it, with the smallest step that fits."""
    if not all_new:
        try:
            return pixels.encode(quant, blocks, old, new, room)
        except ValueError:
            pass
    for step in range(max(quant + 1, 4 if all_new else 1), 64):
        try:
            return pixels.encode(step, blocks, new + 99, new, room)
        except ValueError:
            continue
    raise ValueError(f'does not fit in {room} bytes')


def english(number: int, data: bytes, room: int, w: int, h: int, parts: dict | None = None, looks: bool = False):
    """The frame's new bit stream (or what it looks like), None if it stays. Frame 1 is shown at 0 s."""
    t = (number - 1) / FPS
    if not parts and not any(a - .5 <= t < b for a, b, _ in captions.VERSE + captions.SPOKEN):
        return None
    quant, blocks = mdec.parse(data, w * h // 256 * 6)
    old = pixels.decode(quant, blocks, w, h)
    if (new := logo.english(old, number, parts) if parts else draw(old, t)) is None:
        return None
    made = fit(quant, blocks, old, new, room, t < captions.VERSE[-1][1])
    made = made[:2] + data[2:4] + made[4:]              # this movie marks most frames 0x3000, not 0x3800
    return pixels.decode(*mdec.parse(made, w * h // 256 * 6), w, h) if looks else made


def movie() -> tuple[int, mdec.Movie]:
    disc = Disc(BIN)
    lba, size = next((lba, size) for lba, size, path in disc.walk() if path == NAME)
    disc.f.seek(lba * RAW)
    return lba, mdec.Movie(disc.f.read((size + 2047) // 2048 * RAW))


def look(data: bytes, w: int, h: int) -> np.ndarray:
    return pixels.decode(*mdec.parse(data, w * h // 256 * 6), w, h)


def main() -> None:
    os.nice(10)
    lba, film = movie()
    parts = logo.make({n: look(film.data(n), *film.head(n)[1:]) for n in (logo.CLEAN, *logo.STILL)})
    given = lambda n: (n, film.data(n), film.room(n), *film.head(n)[1:], parts if logo.FIRST <= n < logo.LAST else None)
    if '--preview' in sys.argv:
        times = [2.2, 3.2, 5, 7.6, 10, 12.4] + [(a + b) / 2 for a, b, _ in captions.SPOKEN] + [161.2, 162.4, 165, 167.5]
        with ProcessPoolExecutor(6) as pool:
            shots = [f.result() for f in [pool.submit(english, *given(round(t * FPS) + 1), True) for t in times]]
        sheet = Image.new('RGB', (4 * W, -(-len(shots) // 4) * H))
        for i, s in enumerate(shots):
            sheet.paste(Image.fromarray(s.round().astype(np.uint8)).resize((W, H)), (i % 4 * W, i // 4 * H))
        sheet.save(sys.argv[sys.argv.index('--preview') + 1])
        return
    out, changed = [], 0
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
        for number, job in [(n, pool.submit(english, *given(n))) for n in sorted(film.frames)]:
            if (data := job.result()) is None:
                continue
            changed += 1
            for at in film.put(number, data):
                sector = bytearray(film.raw[at:at + RAW])
                fix_mode2_form1(sector)
                out.append(struct.pack('<I', lba + at // RAW) + sector)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    part = OUT.with_suffix('.part')
    part.write_bytes(b''.join(out))
    part.replace(OUT)
    print(f'{changed} of {len(film.frames)} frames, {len(out)} sectors -> {OUT.relative_to(REPO)}')


if __name__ == '__main__':
    main()
