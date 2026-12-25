"""Normalisation post-extraction : confiance + catégorie, sans ré-appel LLM."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
p = ROOT / "data" / "fiches.json"
d = json.loads(p.read_text(encoding="utf-8"))

CATS = [
    (r"casier|attestation p[ée]nale|extrait b3", "Justice"),
    (r"naissance|acte de naissance|état civil|mariage|d[ée]c[èe]s", "État civil"),
    (r"passeport|visa|carte de r[ée]sident|s[ée]jour", "Voyage & identit[ée]"),
    (r"situation g[ée]ographique|foncier|cadastr|immeuble|terrain", "Foncier"),
    (r"permis|v[ée]hicule|transport|conduire", "Transport"),
    (r"imp[ôo]t|contribuable|ifu|dgi|fiscal", "Fiscalit[ée]"),
]

for f in d.get("fiches", []):
    src = (f.get("source") or {}).get("url", "") or ""
    has_fact = bool((f.get("cout") or {}).get("montant") or (f.get("delai") or {}).get("texte"))
    if "service-public.bj" in src and has_fact:
        f["confiance"] = "verifie"
    if not f.get("categorie"):
        text = (f.get("procedure", "") + " " + f.get("description", "")).lower()
        for pat, cat in CATS:
            if re.search(pat, text):
                f["categorie"] = cat
                break
    f.setdefault("tags", [])
    if f.get("id") and f["id"] not in f["tags"]:
        f["tags"].append(f["id"])

p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("normalis[ée] :", [(f["id"], f["confiance"], f.get("categorie")) for f in d["fiches"]])
