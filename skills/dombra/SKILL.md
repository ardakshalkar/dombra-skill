---
name: dombra
description: Interactive Kazakh dombra (домбыра) in one HTML page that plays kuis, plus a workflow for adding new ones. Use when the user wants to play, hear or view a dombra, add a kui or song (күй, кюй: Адай, Балбырауын, Сарыарқа and others), or turn dombra sheet music, a photo of notes or a fret tab (сандық нота) into something playable.
---

# Dombra

`scripts/build.py` turns the songs in `songs/` into one self-contained page: a clickable dombra, a song list with the fingering shown live, tempo, tuning and sound controls. It needs only Python 3.8+.

```
python scripts/build.py --check              # check every song
python scripts/build.py -o dombra.html       # build the page
```

Run it from this skill's folder and write the page into the user's project. Then open it in a browser.

## Adding a kui

1. **Get real notes.** Never write a kui from memory: a wrong melody presented as Kurmangazy's is worse than none. Use a score the user gives you, or search for one. Fret tabs (`сандық нота`) are the safest source, since they name the frets directly.
2. **Read the score enlarged.** Crop each line and scale it 2x or more before transcribing. If both a tab and a staff score exist, compare them.
3. **Write `songs/<name>.kui`** in the format below, one bar per line in the order of the score, so any bar can be checked against it.
4. **Take the tempo from a recording**, ideally by the performer named in the score. Scores usually give only words such as "жылдам", and a kui at a guessed, even tempo stops being recognisable. As a first estimate, divide the number of beats by the length of the playing, allowing for repeated sections; mark changes with `@`.
5. **Run `--check`.** It verifies the length of every bar and the fret range. It cannot notice a wrong pitch, so compare the pitches with the image once more.
6. **Tell the user** whose version it is, where the notes came from, which bars were unclear, and where the tempo comes from.

MIDI and MusicXML files need no conversion: the page opens them with "Открыть свои ноты".

## The .kui format

```
title: Адай
by: Курмангазы
version: Кали Жантлеуов
bpm: 138
source: https://...

| [4/4] 2/0 ~3 0/0 2/0 ~3 0/0 2/0 ~3 2/0 2/0 ~3 0/0
| 2/3' 2/2' 2/3 2/2 2/2 2/0 2/0 ~3 2/0 ~3 2/2
```

- `high/low`: the frets as printed in a tab, high string first. `0` is open, `-` means the string is not played. The neck has 19 frets; 20 and 21 are allowed for notes above the last one.
- Length, written after the frets: `'` sixteenth, nothing eighth, `.` dotted eighth, `_` quarter, `_.` dotted quarter, `=` half, `=.` dotted half, `t` eighth of a triplet (three to a beat). A final `!` is an accent: `0/0_!`.
- `~3`: a grace note on the high string before the next stroke. `r`: a rest, with the same length marks.
- `v` or `^` after the length: a down or an up stroke, as in `2/0v 2/0'^ 0/0_v!` (before the accent). A stroke without a mark goes opposite to the one before it, and a song starts with a down stroke. A down stroke sounds both strings, low one first; an up stroke leans on the high string. Write the marks only when the score or a video of the player shows them; never guess.
- `+9'`: a slurred note on the high string, sounded by the left hand alone: `7/0'v +9' 10/0^`. The low string rings on.
- `*` at the very end: a deep knock on the body together with the stroke, `**` a light one: `14/0'* 7/-' 10/-' 12/0'**`. Use it for a beat in modern tunes, not in traditional kuis.
- `tuning: C G` (header): the low string is C, a fifth below G. Without it the strings are D and G. Many shertpe kuis need it.
- `[4/4]`: the meter, repeated only where it changes. `#` starts a comment.
- `group:` (optional) puts the song under a heading in the list: `Кюи`, `Казахские песни`, `Новые мелодии`, `Современные`, `Мировые мелодии`. Each group has its own colours; the woven band beside a song is drawn from its notes.
- `license:` (optional) the licence of the music, for example `CC BY 4.0, https://…`. A value that starts with `CC` is shown with the author while the song plays and at the foot of the page.
- Publish only music that is free to use: folk tunes, authors dead for more than 70 years, an open licence, or a new tune. A new tune: keep the open D and G as the drone, keep both frets within six of each other, and run `--check`.
- `bpm` counts quarter notes. `@158` changes the tempo from that point on, `%120` the loudness in percent.

## Reading staff notation

Dombra music is written an octave above its sound. In the usual fourth tuning the open strings are written D4 (low) and G4 (high), so:

| Written | D4 | E4 | F4 | G4 | A4 | B4 | C5 | D5 | E5 | F5 | G5 | A5 | B5 | C6 | D6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Low string | 0 | 2 | 3 | 5 | 7 | 9 | 10 | 12 | 14 | 15 | 17 | 19 | | | |
| High string | | | | 0 | 2 | 4 | 5 | 7 | 9 | 10 | 12 | 14 | 16 | 17 | 19 |

Two noteheads side by side on G4 are a unison: `0/5`. Apply the key signature and accidentals. The lower note of a chord normally goes on the low string.

## Sound

The page embeds recorded notes from `assets/notes.json`: seven notes cut from a CC BY 3.0 video lesson, shifted to every fret and rebuilt from their own partials, so there is no noise between them. The credit in the page is a condition of that licence, so keep it. `--synth` builds a small page with a synthesised string instead. In the page the user can also load a recording of their own dombra.

A set with a separate recording for every fret exists in another project:

```
python scripts/fetch_samples.py samples.json
python scripts/build.py -o dombra.html --samples samples.json
```

Its recordings have no stated licence. Tell the user so and ask before running it (about 4 MB). The result is for their own use: do not publish or commit `samples.json` or a page built with it unless the author allows it.
