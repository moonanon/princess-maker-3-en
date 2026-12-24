# Princess Maker: Yumemiru Yousei, English Patch

An English translation of *Princess Maker: Yumemiru Yousei* (*Faery Tales Come True*), the 1997 PlayStation
game in the Princess Maker series.

This repository holds the translation's source: the patch code, the English script, the English font and the tools that
build an English disc from **your own copy** of the game. It does not contain the game. BPS patches are available in
[releases](https://github.com/moonanon/princess-maker-3-en/releases).

The script is localized rather than translated word for word, in the same house style as my
[*Legend of Another World* patch](https://github.com/moonanon/princess-maker-another-world-en): natural dialogue, each
character's own voice, warm and full sentences rather than clipped ones, and short menu words, while keeping the
meaning, the jokes and the tone of the Japanese. The relevant parts (the Faery Queen, the endings) keep a storybook
diction; Torayan the imp speaks in a slangy drawl for his Kansai dialect; your daughter calls you Father. The text is
drawn in a new variable-width font, and the lesson and job cards, menus and other text drawn as pictures are redrawn
in English.

**The whole game is fully playable in English.** Issue reports are welcome, whether it's a bug or a line that reads
awkwardly. I tend to keep refining things, so there may be further releases, but the patch is perfectly playable as it
is.

# About the Game

*Princess Maker 3* tends to get written off as a step down after *Princess Maker 2*. It infamously drops PM2's RPG
adventure mode, and its heroine's generous forehead didn't help.

That reputation is unfair. Lisa, the daughter this time around, has more personality than the earlier girls. She can become
conceited, stingy with money, flirtatious or delinquent, and she changes as she grows up: she fishes for compliments, and
she sulks when you won't buy her a teddy bear. With no adventure mode, the whole game is about raising her, and it does
that well. She is also a faery who was only given a few years in the human world, so there's something sad about the story
from the start. More than any other Princess Maker, this one makes you feel like a father raising a daughter.

The story: a young faery, born from the morning dew, wished to become a human princess. The Faery Queen made her a human
child of ten and gave her to you, an ordinary father without much money, with a fussy little faery named Flutter to help.
For eight years, until she is eighteen, you choose her lessons, her jobs and her free time, half a month at a time. How you
raise her decides which of the game's dozens of endings she gets. She can become a princess, a knight, a painter, a demon's
bride or even a faery again.

## Screenshots

| | |
| --- | --- |
| ![Flutter asks whether to run the schedule](docs/screenshots/execute-schedule.png) | ![The class grid](docs/screenshots/classes.png) |
| ![Mrs. Rose, who hires a tutor](docs/screenshots/mrs-rose.png) | ![A visit from the imp](docs/screenshots/imp.png) |
| ![The King, in a princess ending](docs/screenshots/the-king.png) | ![The Faery Queen, in the opening dream](docs/screenshots/faery-queen.png) |

### A few lines

> **Flutter:** Nice to meet you! I'm Flutter, a faery. I've come at the Faery Queen's command.

> **Kirkland, the dojo master:** Welcome to my dojo. I am Kirkland, master of this hall.

> **Torayan, the imp:** Why would a faery go and become a human? Beats me.

> **The Rabbit Prince:** Thank you, thank you! I'll make you so hoppy!\
> **Your daughter:** You mean "happy." Maybe I'm a little worried after all...

> **Your daughter, at the farm:** Princess dream in ruins, I polish the hoe and stare at my hands...

> **Your daughter:** Father, we're an old family. Won't we have some rare paintings and sculptures?

> **The Faery Queen:** I now grant you a child. She is a girl who dreams, born of the morning dew, a maiden whose
> dreams are pure. Make this child's dreams come true with your own strength. And dream them alongside her.

### Flutter/Uzu

The faery who keeps your house (this game's Cube) is named Uzu (ウズ), from *uzu-uzu*, a Japanese mimetic word (like
*kira-kira* for sparkling) for an itchy, can't-sit-still eagerness to get going. In this patch she is **Flutter**,
as in a heart all aflutter. She refers to herself in the third person by name ("Flutter's so worried!") and calls
you Master.

## How to play (Spoilers!)

**Cross confirms and Circle cancels**, the other way round from the Japanese game.

Underneath the cute art this is a stat-raising game, and it rewards focus over doing a little of everything.

**The loop.** Each half-month you set her **Schedule**: a class (Studies, Martial Arts, Dance, Cooking, Music,
Painting, Etiquette, Church, Fasting), a job (more unlock as she grows), or rest. **Start** runs it. Classes cost
Gold and raise stats; jobs earn the Gold that pays for classes. **Shop**, **Outfit**, **Talk** and **Status** sit on
the same menu, and **Status** is also where you save.

**Watch her mood.** After every activity the game rechecks her attitude from her stats, and it changes how she talks
and works:

- **Sick** when Stress catches up with both Stamina and Willpower. Her schedule turns into a hospital stay (costs Gold)
  or rest at home until she recovers. Give her free time and vacations before it gets that far.
- **Delinquent** when Valor and Stamina far outweigh her Morality and Grace.
- **Conceited** when Grace and Pride outweigh Morality and Temperance.
- **Money-minded** when the family is broke and her Pride is low.
- **Flirtatious** when her Charm outruns her Morality and Pride.

**The ending** looks mostly at the class she took most, the jobs she did most, her stats and a few events along the
way. **[ENDINGS.md](ENDINGS.md)** lists every ending and what leads to it, read from the game's own code. Be warned:
finding out what she becomes without the rules is half the fun, so consider saving it for after your first
playthrough.

**You will get it wrong**, and that's part of it. Save often and try again.

## Applying the patch

You'll need your own dump of the game (Track 1 is 435,703,296 bytes, md5 `50a5a6ee60075e34ae02744db3de085b`) and a BPS patcher like [Flips](https://github.com/Alcaro/Flips). Grab the
`.bps` file from the [latest release](https://github.com/moonanon/princess-maker-3-en/releases/latest), open it in Flips, pick your
dump, and it'll save a patched copy. If Flips says the patch isn't intended for your file, you've got a
different version of the game or a bad dump.

The patch is for Track 1, since Track 2 is just audio and doesn't change. The easiest way is to make a copy of the disc
folder and replace Track 1 in it with the patched file, using the same file name so that the `.cue` still finds it.

**The patch doesn't include the translated opening movie.** The English version is re-encoded from the game's own video, and I'd rather not
distribute that. If you want it, you'll have to build the disc yourself by following the steps under
[Building the English disc](#building-the-english-disc), which include making the movie.

## Requirements

- Python 3.10 or later and the packages in [`requirements.txt`](requirements.txt): `pip install -r requirements.txt`

## Building the English disc

You need:

- Your dump of *Princess Maker - Yumemiru Yousei (Japan)* as bin/cue, with both tracks. Track 1 is 435,703,296 bytes,
  md5 `50a5a6ee60075e34ae02744db3de085b`.
- Python 3.10 or newer.
- LLVM: `clang`, `ld.lld`, `llvm-objcopy` and `llvm-readelf` on your PATH (or set `LLVM_BIN` to their folder).

Clone the repository, copy the disc's files into `roms/` (keep the names
`Princess Maker - Yumemiru Yousei (Japan) (Track 1).bin` and `... (Track 2).bin`), then run in the repository folder:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python tools/movie/make.py    # the opening with subtitles (optional, takes a minute or two)
    .venv/bin/python tools/build.py

On Windows use `py -m venv .venv`, `.venv\Scripts\pip` and `.venv\Scripts\python`. Windows is untested.

Open `build/Princess Maker - Yumemiru Yousei (English).cue` in your emulator. Track 2 (the audio) is unchanged and only
linked there.

## AI disclosure

AI was used to make this translation. It translated the script from the Japanese, with direction and corrections by a human
editor. It also helped with the reverse engineering: the patch code, the redrawn lettering, the build tools, and additional
tooling.

## What is where

| Path | What |
| --- | --- |
| `src/patches/` | The code patched into PM3.EXE (`vwf.s`): variable-width text, word wrap and the dictionary decoder. |
| `src/text/script-en.json` | The English script, keyed by each line's place in the game's script file. |
| `src/font/`, `src/gfx/` | The English font and the redrawn picture labels. |
| `tools/` | Disc, script, executable and graphics tools (see [`tools/README.md`](tools/README.md)). |

## Credits

*Princess Maker: Yumemiru Yousei* © 1997 Sony Computer Entertainment, Gainax, Ninelives. This is an unofficial fan
translation, not affiliated with or endorsed by the rights holders. Never distribute the disc image,
original or patched.
