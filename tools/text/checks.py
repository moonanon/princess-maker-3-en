#!/usr/bin/env python3
"""The build's gates. Every step reports what is wrong to one Report; tools/build.py stops at the end with the whole list.

  fail(gate, key, why)   stops the build unless src/text/known-problems.json allows it ("allowed": {"gate key": reason})
  count(what, n)         something not checked yet: stops the build only when n is above the recorded number ("counts")
  note(key, why)         worth a look, never stops: build/line-notes.txt

An allowed problem that no longer happens is reported, so the list shrinks. `build.py --accept REASON` writes the current
failures and counts into the file: for a baseline, never to get past a new fault.

Gates on the script (line): empty, source (kana or kanji in the English), glyph (a letter the font draws blank),
markers (ESC codes other than positions {ESC d} and colours {ESC #} must match the Japanese), style (house rules).
insert.py adds fit (English that stays Japanese) and wrap (a word wider than its bubble); check.py adds readback.
Ledger adds bytes: two build steps changing the same byte of a file (build/bytes-<file>.txt lists who changed what)."""
import collections
import json
import re
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
KNOWN = REPO / 'src' / 'text' / 'known-problems.json'
JP = re.compile(r'[ぁ-ゖァ-ヺ一-鿿々ｦ-ﾟ]')
TAG = re.compile(r'\{ESC %\}[a-z_0-9]*|\{[^}]*\}')
CODE = re.compile(r'\{ESC ([^d#])\}')


def drawn() -> set[str]:
    """The letters src/font/en-vwf.png has ink for, plus the space and the slider's dot."""
    meta = json.loads((REPO / 'src' / 'font' / 'en-vwf.json').read_text())
    img = Image.open(REPO / 'src' / 'font' / 'en-vwf.png').convert('L')
    cw, ch = meta['cell']
    out = {' ', '\u30fb'}
    for c in range(0x21, 0x7F):
        i = c - meta['first']
        cx, cy = (i % 16) * cw, (i // 16) * ch
        if any(img.getpixel((cx + x, cy + y)) < 128 for x in range(8) for y in range(16)):
            out.add(chr(c))
    return out


class Report:
    def __init__(self):
        self.found, self.counts, self.notes = {}, {}, []
        self.known = json.loads(KNOWN.read_text()) if KNOWN.exists() else {'allowed': {}, 'counts': {}}
        self.letters = drawn()

    def fail(self, gate, key, why):
        self.found.setdefault(f'{gate} {key}', why)

    def count(self, what, n):
        self.counts[what] = n

    def note(self, key, why):
        self.notes.append(f'{key}\t{why}')

    def accept(self, reason):
        old = self.known['allowed']
        self.known = {'allowed': {k: old[k] if old.get(k, '').endswith(f': {why}') else f'{reason}: {why}' for k, why in sorted(self.found.items())},
                      'counts': self.counts}
        KNOWN.write_text(json.dumps(self.known, ensure_ascii=False, indent=1) + '\n')

    def finish(self) -> bool:
        """Print the result; True if the build may go on."""
        allowed, was = self.known['allowed'], self.known['counts']
        new = {k: why for k, why in self.found.items() if not allowed.get(k, '').endswith(f': {why}')}
        build = REPO / 'build'
        build.mkdir(exist_ok=True)
        (build / 'line-notes.txt').write_text('\n'.join(self.notes) + '\n')
        (build / 'problems.txt').write_text(''.join(f'{k}: {why}\n' for k, why in self.found.items()))
        per = collections.Counter(k.split()[0] for k in self.found)
        print(f'checks: {len(self.found)} problems ({", ".join(f"{g} {n}" for g, n in per.most_common()) or "none"}), '
              f'{len(self.found) - len(new)} of them listed; {len(self.notes)} notes in build/line-notes.txt')
        for what, n in self.counts.items():
            print(f'  {what}: {n}' + (f' (was {was[what]}: lower it with --accept)' if n < was.get(what, n) else ''))
        gone = [k for k in allowed if k not in self.found]
        if gone:
            print(f'  {len(gone)} listed problems are fixed, take them out of {KNOWN.name}: '
                  + ', '.join(gone[:8]) + (' ...' if len(gone) > 8 else ''))
        over = [f'{what}: {n}, was {was.get(what, 0)}' for what, n in self.counts.items() if n > was.get(what, 0)]
        if not new and not over:
            return True
        print(f'{len(new) + len(over)} NEW PROBLEMS (full list: build/problems.txt)')
        for line in over + [f'{k}: {why}' for k, why in new.items()]:
            print('  ' + line)
        return False


class Ledger:
    """Which step of the build changed which bytes of one file. Two steps changing the same byte is a failure."""

    def __init__(self, name, data):
        self.name, self.last, self.owner, self.runs = name, bytes(data), {}, []

    def step(self, step, data, report):
        now, old = bytes(data), self.last.ljust(len(data), b'\0')
        at, size = 0, 4096
        while at < len(now):
            if now[at:at + size] != old[at:at + size]:
                for i in range(at, min(at + size, len(now))):
                    if now[i] == old[i]:
                        continue
                    if i in self.owner and self.owner[i] != step:
                        report.fail('bytes', f'{self.name}:{i:#x}', f'{step} changes a byte {self.owner[i]} already changed')
                    self.owner[i] = step
                    if self.runs and self.runs[-1][0] == step and i - self.runs[-1][2] <= 8:
                        self.runs[-1][2] = i
                    else:
                        self.runs.append([step, i, i])
            at += size
        self.last = now

    def insert(self, at, n):
        """n bytes were inserted at `at`: later bytes keep their owners at their new offsets."""
        self.owner = {i + n if i >= at else i: who for i, who in self.owner.items()}
        for run in self.runs:
            run[1] += n if run[1] >= at else 0
            run[2] += n if run[2] >= at else 0
        self.last = self.last[:at] + bytes(n) + self.last[at:]

    def write(self, path):
        path.write_text(''.join(f'{a:#08x}-{b:#08x} {b - a + 1:7d} {name}\n'
                                for name, a, b in sorted(self.runs, key=lambda r: r[1])))


def style(jp: str, en: str) -> list[str]:
    """House style rules a program can judge."""
    text, bad = TAG.sub('', en), []
    silence = not text.strip('.?! ')
    if re.search(r'\.{4,}', text) and not (silence and len(text.strip('?! ')) <= 6):
        bad.append('more than three dots')
    if '...!' in text:
        bad.append('"...!"')
    if re.search(r'(^|[.!?] )\.\.\.[^.?]*!', text):
        bad.append('"..." opening a sentence that ends in "!"')
    if re.search(r'[~*]', text) and not re.search(r'[~*〜～＊※]', jp):
        bad.append('tilde or asterisk')
    return bad


def line(report: Report, key: str, jp: str, en: str | None) -> None:
    """Gates on one line of English against its Japanese (dump notation)."""
    if en is None:
        return
    if not en.strip():
        if jp.replace('\u3000', ' ').strip():
            report.fail('empty', key, 'no English')
        return
    text = TAG.sub('', en)
    if JP.search(text):
        report.fail('source', key, 'Japanese in the English')
    if odd := sorted({c for c in text if c not in report.letters and c != '\u3000' and not JP.search(c)}):
        report.fail('glyph', key, f'the font draws {" ".join(map(repr, odd))} blank')
    a, b = (collections.Counter(CODE.findall(s)) for s in (jp, en))
    va, vb = (collections.Counter(re.findall(r'\{ESC %\}[a-z_0-9]+', s)) for s in (jp, en))
    if a != b or va != vb:
        miss, extra = (a - b) + (va - vb), (b - a) + (vb - va)
        report.fail('markers', key, f'codes {dict(miss)} missing, {dict(extra)} added')
    if faults := style(jp, en):
        report.fail('style', key, '; '.join(faults))
