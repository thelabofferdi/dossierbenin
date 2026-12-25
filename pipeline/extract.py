"""Nebius (OpenAI-compatible) : pages brutes -> data/fiches.json (JSON structuré, sourcé, daté)."""
import json, os, re, sys, datetime, pathlib, requests, yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load_env():
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

load_env()

KEY = os.environ.get("NEBIUS_API_KEY", "")
BASE = os.environ.get("NEBIUS_BASE_URL", "https://api.studio.nebius.ai/v1").rstrip("/")
MODEL = os.environ.get("NEBIUS_MODEL", "deepseek-ai/DeepSeek-V4-Pro-0813")
TODAY = datetime.date.today().isoformat()

SYSTEM = """Tu es un extracteur rigoureux de procédures administratives béninoises.
À partir des textes officiels fournis, produis pour CHAQUE service une fiche JSON.
N'invente JAMAIS un coût, un délai, un lieu ou une pièce : si l'information n'est pas dans le texte, mets null ou [] et confiance="a_verifier".
Recopie l'URL source exacte fournie. Réponds uniquement par un JSON valide : {"fiches":[...]}.
Champs d'une fiche : id, procedure, categorie, description, pieces (tableau de chaînes), cout {montant, devise, note}, delai {texte, jours_min, jours_max}, lieux (tableau), etapes (tableau), source {url, titre}, confiance ("verifie" si tout vient du texte officiel, sinon "a_verifier"), tags (tableau)."""

def read_pages():
    raw = ROOT / "data" / "raw" / "targeted"
    chunks = []
    for md in sorted(raw.glob("*.md")):
        txt = md.read_text(encoding="utf-8", errors="ignore")[:8000]
        m = re.search(r"services/service/(PS\d+)", txt)
        url = f"https://www.service-public.bj/public/services/service/{md.stem}"
        chunks.append(f"### PAGE {md.stem}\nURL: {url}\n{txt}")
    return "\n\n".join(chunks)[:120000]

def call_llm(pages):
    r = requests.post(f"{BASE}/chat/completions",
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
        json={"model": MODEL, "temperature": 0.1,
              "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": pages}]},
        timeout=240)
    r.raise_for_status()
    j = r.json()
    txt = j["choices"][0]["message"].get("content") or ""
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0) if m else txt)

def main():
    pages = read_pages()
    if not pages:
        print("Aucune page dans data/raw/targeted — lancer crawl.py d'abord."); sys.exit(1)
    if not KEY:
        print("NEBIUS_API_KEY manquant dans .env."); sys.exit(1)
    data = call_llm(pages)
    fiches = data.get("fiches", [])
    for f in fiches:
        f.setdefault("source", {}).setdefault("consulte_le", TODAY)
        f.setdefault("confiance", "a_verifier")
    out = ROOT / "data" / "fiches.json"
    out.write_text(json.dumps({"generated_at": TODAY, "fiches": fiches}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(fiches)} fiches -> {out.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
