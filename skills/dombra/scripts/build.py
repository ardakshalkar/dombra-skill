#!/usr/bin/env python3
"""Check the songs and build the playable dombra page.

  python build.py --check               check every song in ../songs
  python build.py -o dombra.html        build the page with all songs
  python build.py -o d.html a.kui b.kui build it with these songs only
  python build.py -o d.html --samples s.json   embed other recorded notes than assets/notes.json
  python build.py -o d.html --synth            embed no recordings: synthesised sound, small file
"""
import argparse, html, json, re, sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOW, HIGH, FRETS = 50, 55, 21            # open strings: D3 (C3 with "tuning: C G"), G3; 20 and 21 are above the last fret
DUR = {"'": F(1, 4), "t": F(1, 3), "": F(1, 2), ".": F(3, 4), "_": F(1), "_.": F(3, 2), "=": F(2), "=.": F(3)}
TOKEN = re.compile(r"^(?:(\d+|-)/(\d+|-)|r|\+(\d+))(_\.|=\.|['._=t]?)([v^]?)(!?)(\*{0,2})$")


def read_kui(path):
    head, ev, errors, low = {}, [], [], LOW
    t, meter, bar, grace = F(0), None, 0, None
    clock, tempo, loud, bpm = 0.0, None, 1.0, None   # clock: beats at the base tempo
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.split("#")[0].strip()
        if not line:
            continue
        if not line.startswith("|"):
            key, sep, val = line.partition(":")
            if not sep:
                errors.append(f"line {n}: expected 'key: value' or '| bar'")
            head[key.strip()] = val.strip()
            if key.strip() == "bpm":
                bpm = tempo = float(val)
            if key.strip() == "tuning":
                if val.split() not in (["D", "G"], ["C", "G"]):
                    errors.append(f"line {n}: tuning is 'D G' or 'C G'")
                low = 48 if val.split()[:1] == ["C"] else 50
            continue
        for body in filter(str.strip, line.split("|")):
            bar += 1
            start = t
            for tok in body.split():
                if m := re.match(r"^\[(\d+)/(\d+)\]$", tok):
                    meter = F(int(m[1]) * 4, int(m[2]))
                elif re.match(r"^@\d+$", tok):
                    tempo = float(tok[1:])
                elif re.match(r"^%\d+$", tok):
                    loud = int(tok[1:]) / 100
                elif re.match(r"^~\d+$", tok):
                    grace = int(tok[1:])
                elif m := TOKEN.match(tok):
                    rate = bpm / tempo if bpm else 1
                    if m[1] is not None:
                        hi, lo = (None if x == "-" else int(x) for x in (m[1], m[2]))
                        if any(x is not None and x > FRETS for x in (hi, lo, grace)):
                            errors.append(f"bar {bar}: {tok}: no such fret")
                        if grace is not None:
                            ev.append([round(max(clock - .125 * rate, 0), 4), [HIGH + grace], 1, [None, grace], round(.42 * loud, 3)])
                        ps = ([low + lo] if lo is not None else []) + ([HIGH + hi] if hi is not None else [])
                        if not ps:
                            errors.append(f"bar {bar}: {tok}: no note")
                        accent = 1.3 if m[6] else 1.08 if t.denominator == 1 else .86
                        ev.append([round(clock, 4), sorted(ps), 0, [lo, hi], round(accent * loud, 3)])
                        if m[5]:                     # written stroke direction: 1 down, -1 up
                            ev[-1].append(1 if m[5] == "v" else -1)
                        if m[7]:                     # knock on the body with the stroke: 1 deep, 2 light
                            ev[-1] += [0] * (6 - len(ev[-1])) + [len(m[7])]
                    elif m[3]:                       # slurred: the left hand sounds it, no stroke
                        if int(m[3]) > FRETS:
                            errors.append(f"bar {bar}: {tok}: no such fret")
                        if not ev or m[5] or m[6] or m[7]:
                            errors.append(f"bar {bar}: {tok}: a slurred note follows a stroke and has no mark of its own")
                        ev.append([round(clock, 4), [HIGH + int(m[3])], 1, [None, int(m[3])], round(.6 * loud, 3)])
                    elif m[5] or m[6] or m[7]:
                        errors.append(f"bar {bar}: {tok}: a rest has no stroke, accent or knock")
                    grace = None
                    t += DUR[m[4]]
                    clock += float(DUR[m[4]]) * rate
                else:
                    errors.append(f"bar {bar}: cannot read '{tok}'")
            if meter and t - start != meter:
                errors.append(f"bar {bar}: {t - start} beats, expected {meter}")
    for key in ("title", "by", "bpm"):
        if key not in head:
            errors.append(f"no '{key}:' line")
    by = head.get("by", "") + (f", играл {head['version']}" if head.get("version") else "")
    song = dict(name=head.get("title", path.stem), by=by, bpm=float(head.get("bpm") or 120), len=round(clock, 3), src=head.get("source", ""), group=head.get("group", ""), lic=head.get("license", ""), ev=ev)
    if low != LOW:
        song["tune"] = low
    return song, bar, errors


def read_json(path):
    song = json.loads(path.read_text(encoding="utf-8"))
    errors = [f"beat {e[0]}: pitch {p} is outside the dombra" for e in song["ev"] for p in e[1] if not LOW <= p <= HIGH + FRETS]
    return song, None, errors


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--samples", type=Path, default=ROOT / "assets" / "notes.json", help="JSON with recorded notes: {credit, notes: {u0..u19, d0..d19, beat: base64 audio}}")
    ap.add_argument("--synth", action="store_true", help="embed no recordings")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not a.out and not a.check:
        ap.error("give --check or -o FILE")
    files = a.songs or sorted((ROOT / "songs").glob("*.kui")) + sorted((ROOT / "songs").glob("*.json"))
    out, bad = [], 0
    for f in files:
        song, bars, errors = (read_kui if f.suffix == ".kui" else read_json)(f)
        print(f"{'BAD' if errors else 'ok '} {song['name']}: {str(bars) + ' bars, ' if bars else ''}{len(song['ev'])} strokes, {song['len'] * 60 / song['bpm']:.0f} s")
        for e in errors:
            print("     ", e)
        bad += len(errors)
        out.append(song)
    if bad:
        sys.exit(1)
    if a.out:
        data = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        page = (ROOT / "assets" / "dombra.template.html").read_text(encoding="utf-8")
        assert page.count("/*SONGS*/[]") == 1, "template lost its /*SONGS*/[] mark"
        page = page.replace("/*SONGS*/[]", data)
        cc = [f"«{s['name']}», {s['by']}, {s['lic'].split(',')[0]}" for s in out if s.get("lic", "").startswith("CC")]
        if cc:
            page = page.replace("<!--MUSIC-->", html.escape("Музыка по открытой лицензии, переложена для домбры: " + "; ".join(cc) + "."))
        if not a.synth:
            rec = json.loads(a.samples.read_text(encoding="utf-8"))
            page = page.replace("/*NOTES*/{}", json.dumps(rec["notes"]).replace("</", "<\\/")).replace("<!--CREDIT-->", rec.get("credit", "")).replace("/*GAIN*/1", str(rec.get("gain", 1))).replace("/*CLEAN*/0", str(int(rec.get("clean", False))))
            if "eq" in rec:
                page = re.sub(r"/\*EQ\*/\[\[.*?\]\]", lambda m: json.dumps(rec["eq"]), page)
        a.out.write_text(page, encoding="utf-8")
        print("wrote", a.out)


if __name__ == "__main__":
    main()
