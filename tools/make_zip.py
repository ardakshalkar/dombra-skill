"""Pack the plugin into docs/dombra-plugin.zip, the file people upload to ChatGPT or Claude. Run after every release."""
import json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
meta = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
portable = {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            **{k: meta[k] for k in ("name", "version", "description")}}
files = [ROOT / ".claude-plugin/plugin.json", ROOT / "README.md", ROOT / "LICENSE"]
files += sorted(p for p in (ROOT / "skills").rglob("*") if p.is_file() and "__pycache__" not in p.parts)
out = ROOT / "docs/dombra-plugin.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    def put(name, data):
        info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
    put("plugin.json", json.dumps(portable, ensure_ascii=False, indent=2) + "\n")
    for p in files:
        put(p.relative_to(ROOT).as_posix(), p.read_bytes())
print(out.name, meta["version"], out.stat().st_size // 1024, "KB", len(files) + 1, "files")
