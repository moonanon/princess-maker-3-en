#!/usr/bin/env python3
"""Build the patched disc: build/Princess Maker - Yumemiru Yousei (English).cue + its Track 1 bin.

    /usr/bin/python3 -I tools/build.py [--accept REASON]

The gates (tools/text/checks.py) stop the build on any problem not listed in src/text/known-problems.json.

Steps: extract PM3.EXE, STFR.EXE, PM.DT0 and PM.EVX from the original Track 1 (roms/), put the English letters (src/font/en-vwf.png, the
font shared with Legend of Another World) into PM.DT0's 8x16 font, the English picture labels into its atlases
(tools/gfx/labels.py), assemble src/patches/vwf.s with clang/ld.lld
(each section is one patch site, sized by the bytes it replaces), put the English script into PM.EVX
(tools/text/insert.py; prose compressed with tools/text/dte.py's dictionary, whose decoder and table go into
PM.DT0's font), check that every string still reads back through its references (tools/text/check.py), write the files back into a copy of the bin at
their own sectors (they keep their size) with EDC/ECC recomputed. Needs Pillow, clang and ld.lld (LLVM).
"""

import os
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools' / 'disc'))
from iso import BIN, Disc  # noqa: E402
from sector import fix_mode2_form1  # noqa: E402
sys.path.insert(0, str(REPO / 'tools' / 'text'))
from insert import dictionary, encode, insert, wrap  # noqa: E402
import exe_text  # noqa: E402
from exe_text import Was  # noqa: E402
import dte  # noqa: E402
from check import check  # noqa: E402
import checks  # noqa: E402
import menus  # noqa: E402
from dump_script import dump  # noqa: E402
from insert import LAYOUT, SPACE, WRAP, width  # noqa: E402
sys.path.insert(0, str(REPO / 'tools' / 'gfx'))
import labels  # noqa: E402

BUILD = REPO / 'build'
NAME = 'Princess Maker - Yumemiru Yousei (English)'
TRACK2 = REPO / 'roms' / 'Princess Maker - Yumemiru Yousei (Japan) (Track 2).bin'
# clang, ld.lld, llvm-objcopy, llvm-readelf: from $LLVM_BIN, else wherever ld.lld is on the PATH
LLVM = Path(os.environ.get('LLVM_BIN') or Path(shutil.which('ld.lld') or 'ld.lld').parent)
EXE_BASE = 0x80040000 - 0x800
# Name-entry buttons: RAM address -> (the Japanese there, English). The English plus its NUL must fit the Japanese's 4-byte slot.
EXE_STRINGS = {
    0x800A8954: (Was(4, '6f231ef54d'), 'OK'),
    0x800A895C: (Was(6, 'c974e2d973'), 'Back'),
    0x800A8964: (Was(4, 'efe1320e8d'), 'Kana'),
    0x800A896C: (Was(2, 'a430a73b12'), 'ABC'),
    0x800A8D4C: (Was(7, 'bfbf773074'), 'Hira'),
    # money header: cash / profit / balance, one per line
    # the intro's birthday picker: the digits are drawn over the spaces, 月 and 日 are two bytes each
    0x80042A64: (Was(8, '59f0c1e6b1'), '  /     '),
    0x80042A70: (Was(8, '2221c4c4f8'), '%2d/%2d'),  # the picker's digits, printed over the line above
    # save list row: age, phase count, blood type
    0x80040350: (Was(13, 'e67daa1205'), '%2dy(%3d) %s'),
    # save screen: the free slot's menu line (slot number printed by %1d)
    0x80040384: (Was(20, 'f686d4c06b'), ' \x1b[1%1dNew save\x1b]\n'),
    # memory card title (sprintf at 80044894 into 800FFF68, copied to 8016CDCC); full-width, as the BIOS shows it
    0x800401DC: (Was(44, '4c38d52b20'), 'ＰＲＩＮＣＥＳＳ　ＭＡＫＥＲ「%s（%s）」'),
    # the kitten's name ({ESC %}neko), copied into the game's variables at a new game (800743BC)
    0x80041D74: (Was(8, 'b87d8d1d75'), 'Snowy'),
    # blood type: {ESC %}blood prints the letters (800A8024..) through this format
    0x800A83E8: (Was(4, '3619a83c26'), '%s'),
    0x800424A4: (Was(18, '05397beb4d'), 'Cash\nProfit\nBalance'),
}
# Strings that move: (region start, region end, [(pointer word, Japanese address, Japanese, English)]). The region is
# the old strings' bytes (and padding nobody points into); the English is packed into it and each pointer repointed.
# Occupations (the father's job, printed by {ESC %}mibun), pointer table 8009C110.
EXE_PACKED = [
    (0x80040715, 0x8004073C, [(0x8009C11C, 0x80040724, Was(8, '65e4a1aec7'), 'Fallen Noble'),
                              (0x8009C124, 0x800A8038, Was(6, '13d53c68c7'), 'Free Spirit'),
                              (0x8009C120, 0x80040718, Was(8, '7f8afb4b75'), 'Knight'),
                              (0x8009C118, 0x80040730, Was(8, '69aaa4e939'), 'Priest')]),
    (0x800A8038, 0x800A8050, [(0x8009C110, 0x800A8048, Was(4, 'f62bd6d8c7'), 'Merchant'),
                              (0x8009C114, 0x800A8040, Was(6, 'f7bb161670'), 'Performer')]),
    exe_text.ACTIVITIES, exe_text.ITEMS, exe_text.PLACES,
]
EXE_STRINGS.update(exe_text.REASON_FORMATS)


def exe_bytes(en: str) -> bytes:
    """A moved string as the game's bytes: a help text (a sentence) word-wrapped to the help window, at most 2 lines."""
    if ' ' in en and len(en) > 24:
        en = wrap(en, exe_text.DESC_PX)
        assert en.count('{n}') <= 1, ('more than 2 lines', en)
    return encode(en)
# single bytes: name-entry button x (8 px columns); "ABC" is wider than 英, so the button after it moves right as on
# the ABC page
EXE_BYTES = {0x800A1286: (0x0E, 0x10), 0x800A16B2: (0x0E, 0x10),
             # text loop: room kept at a line's end before a single-byte letter (32 px, for a 16 px kanji); ours are <= 8
             0x80054C64: (0x20, 0x08),
             # date strip parts (x; tpage y high byte; w), see .date in vwf.s: Yr 120, year 136, month 148, phase 168
             0x8009E0CC: (136, 120), 0x8009DFF0: (128, 136),
             0x8009E01C: (152, 148), 0x8009E029: (0, 1), 0x8009E034: (8, 16),
             0x8009E060: (8, 0), 0x8009E0B8: (16, 0),
             0x8009E074: (182, 168), 0x8009E081: (0, 1),
             # both 12 px tall, 2 px lower
             0x8009E020: (5, 7), 0x8009E038: (16, 12), 0x8009E078: (5, 7), 0x8009E090: (16, 12),
             # age line (Select on the schedule screen): "mo" sits centred in the old 24 px ヶ月 cell
             0x8009E1D4: (176, 172)}

# patch site -> bytes it may use (the code it replaces)
SITES = {'.loop': 0x80054684 - 0x80054650, '.cave': 0x80058EC8 - 0x80058C78, '.khook': 12, '.hlbar': 48, '.fx1': 12, '.fx2': 12, '.upload': 12, '.lsync': 4, '.adv': 12, '.ldsync': 56, '.line': 20, '.page': 36, '.names': 8, '.wide': 0x8C, '.plain': 72, '.nlen': 64, '.pan1': 4, '.pan2': 4, '.pan3': 4, '.pan4': 4,
         '.date': 160, '.kline': 0x8007B7B8 - 0x8007B724, '.kjump': 8, '.dtab': 64, '.dte': 384,
         '.ne1': 8, '.ne2': 8, '.ne3': 8, '.ne4': 8, '.ne5': 8, '.nx': 192, '.pad': 80, '.icon': 0x80055198 - 0x80054E40}
# sections that go into PM.DT0's font (in RAM from 801714F4, glyph 0x20 at file offset 0x10) instead of PM3.EXE
FONT_RAM = 0x801714F4
DT0_SECTIONS = {'.dtab', '.dte', '.nx'}
# the pad read (.pad), in PM3.EXE and in the staff roll's STFR.EXE: (its address, that file's load address, PadRead)
PAD_READ = {'PM3.EXE': (0x8004D1E8, 0x80040000, 0x800847F8), 'STFR.EXE': (0x8008218C, 0x80080000, 0x8008D18C)}


def jal(to: int) -> bytes:
    return struct.pack('<I', 3 << 26 | to >> 2 & 0x3FFFFFF)


def pad_read(name: str, exe: bytearray, code: bytes) -> None:
    """Put the pad read `code` (assembled for PM3.EXE) into the program `name`, over the same function."""
    addr, base, target = PAD_READ[name]
    off = addr - base + 0x800
    assert exe[off + 0x24:off + 0x28] == jal(target) and exe[off + 76:off + 80] == bytes.fromhex('1800bd27'), name
    exe[off:off + len(code)] = code.replace(jal(PAD_READ['PM3.EXE'][2]), jal(target))


def font(dt0: bytearray) -> None:
    """English letters 0x20-0x7F into PM.DT0 (glyph 0x20 at offset 0x10, 64 bytes each, nibble per pixel, low nibble
    first, ink 0, background F); writes the width table for vwf.s."""
    meta = json.loads((REPO / 'src' / 'font' / 'en-vwf.json').read_text())
    img = Image.open(REPO / 'src' / 'font' / 'en-vwf.png').convert('L')
    cw, ch = meta['cell']
    widths = []
    for c in range(0x20, 0x80):
        i = c - meta['first']
        cx, cy = (i % 16) * cw, (i // 16) * ch
        glyph = bytearray()
        for y in range(16):
            for x in range(0, 8, 2):
                lo = 0 if img.getpixel((cx + x, cy + y)) < 128 else 15
                hi = 0 if img.getpixel((cx + x + 1, cy + y)) < 128 else 15
                glyph.append(lo | hi << 4)
        off = 0x10 + (c - 0x20) * 64
        dt0[off:off + 64] = glyph
        widths.append(meta['widths'].get(chr(c), 8))
    (BUILD / 'vwf-widths.s').write_text(''.join(f'\t.byte {w}\n' for w in widths))


def assemble() -> dict[str, tuple[int, bytes]]:
    obj, elf = BUILD / 'vwf.o', BUILD / 'vwf.elf'
    subprocess.run([LLVM / 'clang', '--target=mipsel-unknown-elf', '-march=mips1', '-mno-abicalls', '-fno-pic',
                    '-c', REPO / 'src' / 'patches' / 'vwf.s', '-I', BUILD, '-o', obj], check=True)
    subprocess.run([LLVM / 'ld.lld', '-T', REPO / 'src' / 'patches' / 'vwf.ld', obj, '-o', elf], check=True)
    out = {}
    for sect, limit in SITES.items():
        b = BUILD / f'vwf{sect}.bin'
        subprocess.run([LLVM / 'llvm-objcopy', '-O', 'binary', f'--only-section={sect}', elf, b], check=True)
        data = b.read_bytes()
        addr = int(subprocess.run([LLVM / 'llvm-readelf', '-S', '-W', elf], capture_output=True, text=True,
                                  check=True).stdout.split(f' {sect} ')[1].split()[1], 16)
        if len(data) > limit:
            raise SystemExit(f'{sect}: {len(data)} bytes, room for {limit}')
        out[sect] = (addr, data)
        print(f'{sect:8s} {addr:08X} {len(data):4d}/{limit} bytes')
    return out


def write_files(disc: Disc, bin_path: Path, files: dict[str, bytes]) -> None:
    where = {path: (lba, size) for lba, size, path in disc.walk()}
    with open(bin_path, 'r+b') as f:
        for path, data in files.items():
            lba, size = where[path]
            if len(data) != size:
                raise SystemExit(f'{path}: {len(data)} bytes, the disc has room for {size}')
            for n in range(0, size, 2048):
                f.seek((lba + n // 2048) * 2352)
                s = bytearray(f.read(2352))
                chunk = data[n:n + 2048]
                s[24:24 + len(chunk)] = chunk
                fix_mode2_form1(s)
                f.seek((lba + n // 2048) * 2352)
                f.write(s)


def movie(track: Path) -> None:
    """The opening in English, if tools/movie/make.py has made it: its changed sectors, at their own places."""
    made = BUILD / 'movie' / 'PM3.sectors'
    if not made.exists():
        print('the opening movie stays Japanese (tools/movie/make.py makes the English one)')
        return
    data = made.read_bytes()
    with open(track, 'r+b') as f:
        for at in range(0, len(data), 4 + 2352):
            lba = struct.unpack_from('<I', data, at)[0]
            f.seek(lba * 2352 + 12)
            assert f.read(3) == data[at + 4 + 12:at + 4 + 15], f'sector {lba} of the movie is not where it was'
            f.seek(lba * 2352)
            f.write(data[at + 4:at + 4 + 2352])
    print(f'the opening movie in English: {len(data) // 2356} sectors')


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    disc = Disc(BIN)
    exe = bytearray(disc.read(*next((l, s) for l, s, p in disc.walk() if p == 'PM3.EXE')))
    gates = checks.Report()
    dt0 = bytearray(disc.read(*next((l, s) for l, s, p in disc.walk() if p == 'PM.DT0')))
    stfr = bytearray(disc.read(*next((l, s) for l, s, p in disc.walk() if p == 'STFR.EXE')))
    ledgers = {'STFR.EXE': checks.Ledger('STFR.EXE', stfr), 'PM3.EXE': checks.Ledger('PM3.EXE', exe), 'PM.DT0': checks.Ledger('PM.DT0', dt0)}
    font(dt0)
    ledgers['PM.DT0'].step('font', dt0, gates)
    labels.apply(dt0)
    ledgers['PM.DT0'].step('labels', dt0, gates)
    evx = disc.read(*next((l, s) for l, s, p in disc.walk() if p == 'PM.EVX'))
    english = json.loads((REPO / 'src' / 'text' / 'script-en.json').read_text())
    original_evx = evx
    ledgers['PM.EVX'] = checks.Ledger('PM.EVX', evx)
    jp = dump(original_evx)
    print(f'menus: {menus.apply(english, jp, width)} lines centred')
    table = dictionary(english)
    (BUILD / 'dte-table.s').write_text(dte.asm(table))
    # Symbol-only lines (the ● marks) have nothing to translate; only lines with Japanese letters count as missing
    gates.count('untranslatable lines', sum(1 for k, v in jp.items() if english.get(k) is None and checks.JP.search(v['jp'])))
    for key, v in jp.items():
        en = english.get(key)
        checks.line(gates, key, v['jp'], en)
        limit = english.get('_wrap', {}).get(key, WRAP)
        if en and '{n}' not in en and '{ESC /}' not in en and not LAYOUT.search(en):
            for word in SPACE.split(en):
                if width(word) > limit:
                    gates.fail('wrap', key, f'"{word}" is {width(word)} px, the bubble has {limit}')
    evx, report = insert(evx, english, table)
    ledgers['PM.EVX'].step('script', evx, gates)
    for r in report:
        if ': kept Japanese: ' in r:
            key, why = r.split(': kept Japanese: ')
            gates.fail('fit', key, f'English with no room, stays Japanese: {why}')
        else:
            print(r)
    print(f'dictionary: {len(table)} codes, {sum(len(t) + 1 for t in table)} bytes of letters')
    problems, n_strings, n_refs = check(original_evx, evx, english, table)
    for p in problems:
        gates.fail('readback', p.split(':')[0], p)
    print(f'script check: {n_strings} strings, {n_refs} references, {len(problems)} problems')
    for sect, (addr, data) in assemble().items():
        if sect in DT0_SECTIONS:
            off = 0x10 + addr - (FONT_RAM + 0x20 * 64)
            dt0[off:off + len(data)] = data
            continue
        if sect == '.pad':
            pad_read('PM3.EXE', exe, data)
            pad_read('STFR.EXE', stfr, data)
            continue
        off = addr - EXE_BASE
        exe[off:off + len(data)] = data
    ledgers['STFR.EXE'].step('code', stfr, gates)
    ledgers['PM3.EXE'].step('code', exe, gates)
    ledgers['PM.DT0'].step('code', dt0, gates)
    for addr, (jp, en) in EXE_STRINGS.items():
        off = addr - EXE_BASE
        assert jp.at(exe, off), hex(addr)
        room = (jp.size + 4) & ~3  # the string and its NULs, to the next word
        data = en.encode('ascii' if en.isascii() else 'cp932')  # full-width English (the card title) is Shift-JIS
        assert len(data) < room, (en, room)
        exe[off:off + room] = data.ljust(room, b'\0')
    ledgers['PM3.EXE'].step('strings', exe, gates)
    for _, _, strings in EXE_PACKED:  # check every Japanese string first: regions may hold each other's old strings
        for ptr, at, jp, _ in strings:
            assert jp.at(exe, at - EXE_BASE) and exe[at - EXE_BASE + jp.size] == 0, hex(at)
            assert struct.unpack_from('<I', exe, ptr - EXE_BASE)[0] == at, hex(ptr)
    for start, end, strings in EXE_PACKED:
        blob = b''.join(exe_bytes(en) + b'\0' for *_, en in strings)
        assert len(blob) <= end - start, (hex(start), len(blob), end - start)
        exe[start - EXE_BASE:end - EXE_BASE] = blob.ljust(end - start, b'\0')
        at = start
        for ptr, old, _, en in strings:
            struct.pack_into('<I', exe, ptr - EXE_BASE, at)
            for extra, target in exe_text.EXTRA_POINTERS.items():
                if target == old:
                    struct.pack_into('<I', exe, extra - EXE_BASE, at)
            at += len(exe_bytes(en)) + 1
    ledgers['PM3.EXE'].step('packed', exe, gates)
    for addr, (jp, en) in EXE_BYTES.items():
        assert exe[addr - EXE_BASE] == jp, hex(addr)
        exe[addr - EXE_BASE] = en
    ledgers['PM3.EXE'].step('bytes', exe, gates)
    for name, ledger in ledgers.items():
        ledger.write(BUILD / f'bytes-{name}.txt')
    if '--accept' in sys.argv:
        gates.accept(sys.argv[sys.argv.index('--accept') + 1])
    if not gates.finish():
        raise SystemExit('build stopped: fix the new problems, or list them with a reason in src/text/known-problems.json')
    out = BUILD / f'{NAME} (Track 1).bin'
    new = BUILD / 'track1.new'  # swapped in whole, so an emulator holding the old disc keeps reading it
    shutil.copyfile(BIN, new)
    write_files(disc, new, {'PM3.EXE': bytes(exe), 'STFR.EXE': bytes(stfr), 'PM.DT0': bytes(dt0), 'PM.EVX': evx})
    movie(new)
    new.replace(out)
    track2 = BUILD / f'{NAME} (Track 2).bin'
    if not track2.exists():  # missing, or a link left from where the repo used to be
        track2.unlink(missing_ok=True)
        track2.symlink_to(TRACK2)
    (BUILD / f'{NAME}.cue').write_text(
        f'FILE "{out.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
        f'FILE "{track2.name}" BINARY\n  TRACK 02 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:02:00\n')
    print(f'-> build/{NAME}.cue')


if __name__ == '__main__':
    main()
