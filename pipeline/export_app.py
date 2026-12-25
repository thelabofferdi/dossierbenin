"""data/fiches.json -> app/data.js (pour ouverture directe en file:// ou GitHub Pages)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = ROOT / "data" / "fiches.json"
dst = ROOT / "docs" / "data.js"
data = json.loads(src.read_text(encoding="utf-8"))
dst.write_text("window.DOSSIERDATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
print("app/data.js écrit :", len(data.get("fiches", [])), "fiches")
