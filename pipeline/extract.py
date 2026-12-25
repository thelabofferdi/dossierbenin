"""Claude : pages brutes -> data/fiches.json (JSON structuré, sourcé, daté)."""
import json, os, re, sys, datetime, pathlib
import requests, yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.anthropic.com/v1/messages"
KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
TODAY = datetime.date.today().isoformat()

SYSTEM = """Tu es un extrracteur rigoureux de procédures administratives béninoises.
À partir des textes de pages officielles fournis, produis pour CHAQUE procédure une fiche JSON.
N'invente JAMAIS un coût, un délai, un lieu ou une pièce : si l'information n'est pas dans les textes, mets null / [] et confiance="a_verifier".
Cite exactement l'URL source. Réponds uniquement par un JSON valide : {"fiches":[...]}."""

def read_pages():
    raw = ROOT / "data" / "raw"
    chunks = []
    for d in sorted(raw.iterdir()) if raw.exists() else []:
        if not d.is_dir(): continue
        for md in sorted(d.glob("*.md")):
            txt = md.read_text(encoding="utf-8", errors="ignore")[:6000]
            chunks.append(f"### SOURCE {d.name}/{md.name}\n{txt}")
    return "\n\n".join(chunks)[:120000]

def call_claude(pages, procedures):
    user = f"DATE: {TODAY}\nPROCÉDURES À EXTRAIRE: {json.dumps(procedures, ensure_ascii=False)}\n\nPAGES:\n{pages}"
    r = requests.post(API, headers={"x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                      json={"model": MODEL, "max_tokens": 4096, "system": SYSTEM,
                            "messages": [{"role": "user", "content": user}]}, timeout=180)
    r.raise_for_status()
    text = "".join(b.get("text", "") for b in r.json().get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0) if m else text)

def main():
    cfg = yaml.safe_load(open(ROOT / "sources.yaml"))
    procs = cfg["procedures"]
    pages = read_pages()
    if not pages:
        print("Aucune page dans data/raw — lancer crawl.py d'abord."); sys.exit(1)
    if not KEY:
        print("ANTHROPIC_API_KEY manquant."); sys.exit(1)
    data = call_claude(pages, procs)
    fiches = data.get("fiches", [])
    for f in fiches:
        f.setdefault("source", {}).setdefault("consulte_le", TODAY)
        if not f.get("source", {}).get("url"):
            f["source"]["url"] = ""
        f.setdefault("confiance", "a_verifier")
    out = ROOT / "data" / "fiches.json"
    out.write_text(json.dumps({"generated_at": TODAY, "fiches": fiches}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(fiches)} fiches -> {out.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
