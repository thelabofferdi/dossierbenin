"""Firecrawl : map + crawl -> data/raw/<source>/pages.json + *.md"""
import json, os, sys, time, pathlib
import requests, yaml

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

API = os.environ.get("FIRECRAWL_API_URL", "https://api.firecrawl.dev/v2")
KEY = os.environ.get("FIRECRAWL_API_KEY", "")
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

def load_sources():
    with open(ROOT / "sources.yaml") as f:
        return yaml.safe_load(f)

def map_url(url, limit=60, search=None):
    body = {"url": url, "limit": limit}
    if search: body["search"] = search
    r = requests.post(f"{API}/map", headers=H, json=body, timeout=120)
    r.raise_for_status()
    j = r.json()
    return j.get("links") or j.get("data", {}).get("links") or []

def crawl_source(src, max_pages=20):
    body = {"url": src["url"], "limit": max_pages, "scrapeOptions": {"formats": ["markdown"]}}
    r = requests.post(f"{API}/crawl", headers=H, json=body, timeout=120)
    r.raise_for_status()
    job = r.json()
    jid = job.get("id") or job.get("jobId")
    if not jid: return []
    for _ in range(60):
        time.sleep(5)
        s = requests.get(f"{API}/crawl/{jid}", headers=H, timeout=120).json()
        if s.get("status") in ("completed", "failed"):
            return s.get("data") or []
    return []

def main():
    if not KEY:
        print("FIRECRAWL_API_KEY manquant — voir .env.example"); sys.exit(1)
    cfg = load_sources()
    out_dir = ROOT / "data" / "raw"; out_dir.mkdir(parents=True, exist_ok=True)
    for src in cfg["sources"]:
        print("== crawl", src["id"], src["url"])
        pages = crawl_source(src, int(os.environ.get("CRAWL_LIMIT", 20)))
        d = out_dir / src["id"]; d.mkdir(exist_ok=True)
        manifest = []
        for i, p in enumerate(pages):
            md = p.get("markdown") or p.get("data", {}).get("markdown") or ""
            meta = p.get("metadata") or {}
            url = meta.get("sourceURL") or meta.get("url") or p.get("url") or ""
            (d / f"{i:03d}.md").write_text(f"# {meta.get('title','')}\n\nURL: {url}\n\n{md}", encoding="utf-8")
            manifest.append({"file": f"{i:03d}.md", "url": url, "title": meta.get("title", "")})
        (d / "pages.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {len(pages)} pages -> {d.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
