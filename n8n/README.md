# Rafraîchissement automatique (n8n)

Workflow **« DossierBenin — refresh hebdo »** (n8n Cloud Pro) :

1. **Schedule** — chaque lundi 06:00 (Africa/Porto-Novo)
2. **Execute Command / SSH** ou **HTTP** — lancer `python pipeline/crawl.py && python pipeline/extract.py && python pipeline/export_app.py`
3. **Compare** — diff de `data/fiches.json` avec la version précédente (nœud Code)
4. **IF** changement → nœud **HTTP** vers le webhook du dépôt (ou notification e-mail / WhatsApp) avec le résumé des fiches modifiées
5. **Journal** — écrit la date du dernier rafraîchissement dans `data/last_refresh.txt`

Tant que n8n n'est pas activé, lancer le cron équivalent à la main :
```bash
cd pipeline && python crawl.py && python extract.py && python export_app.py
```
