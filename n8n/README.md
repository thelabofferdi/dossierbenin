# Workflow n8n — DossierBenin refresh

`dossierbenin-refresh.json` : workflow importable dans n8n (Cloud Pro, instance `dossierbenin`).

## Chaîne

```
Schedule (lundi 06:00, Africa/Porto-Novo)
  → Code « Services à vérifier »        (les 4 IDs de service service-public.bj)
  → HTTP Request « Firecrawl scrape »   (POST /v2/scrape, markdown)        [env: FIRECRAWL_API_KEY]
  → Code « Texte brut »                 (filtre les pages non vides)
  → HTTP Request « Nebius extraction »  (POST /chat/completions, DeepSeek-V4-Pro-0813) [env: NEBIUS_API_KEY]
  → Code « Fiches JSON »                (parse { fiches: [...] })
```

## À compléter

1. Dans n8n Cloud : **Environment Variables** → ajouter `FIRECRAWL_API_KEY` et `NEBIUS_API_KEY` (valeurs dans `~/Labs/dossierbenin/.env`).
2. Après le dernier nœud, brancher une écriture vers `data/fiches.json` : soit GitHub Contents API (PUT `repos/thelabofferdi/dossierbenin/contents/data/fiches.json` avec un token fine-grained), soit un webhook de votre choix.
3. Importer : n8n → Workflows → *Import from File* → `n8n/dossierbenin-refresh.json`, puis **Active**.
