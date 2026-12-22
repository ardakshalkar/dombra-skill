#!/usr/bin/env python3
"""Download recorded dombra notes from their own project, for use on this computer.

  python fetch_samples.py samples.json
  python build.py -o dombra.html --samples samples.json

The recordings are not part of this skill: their author has not stated a licence.
Do not publish samples.json or a page built with it without the author's permission.
"""
import base64, hashlib, io, json, sys, urllib.request, zipfile
from pathlib import Path

URL = "https://github.com/Azamaperdeev05/dombra-studio/releases/download/v1.0/Dombra-Notes-v1.0.zip"
SHA256 = "a4e8da849452ab6796f26057c88303e665a1f6b0ad7b83ac5a122c9008d2fa1c"
CREDIT = ('Записи звука: <a href="https://github.com/metahdev/Dombra">metahdev/Dombra</a>, обработка: '
          '<a href="https://github.com/Azamaperdeev05/dombra-studio">Dombra Studio</a>. '
          "Лицензия на записи не указана: публиковать эту страницу без разрешения автора нельзя.")
NAMES = [s + str(n) for s in "ud" for n in range(20)] + ["beat"]   # u: low string, d: high string


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    print("downloading about 4 MB from", URL)
    with urllib.request.urlopen(URL, timeout=60) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("the archive is not the one this script was written for; nothing saved")
    z = zipfile.ZipFile(io.BytesIO(data))
    notes = {n: base64.b64encode(z.read(f"Notes-D-G/{n}.mp3")).decode() for n in NAMES}
    Path(sys.argv[1]).write_text(json.dumps({"credit": CREDIT, "notes": notes}, ensure_ascii=False), encoding="utf-8")
    print(f"saved {len(notes)} notes to {sys.argv[1]}: for personal use, do not publish")


if __name__ == "__main__":
    main()
