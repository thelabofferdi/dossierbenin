# DossierBenin

**Répondre en 10 secondes à « quelles pièces, combien, combien de temps ? » pour les démarches administratives au Bénin.**

**Démo en ligne : https://dossierbenin.vercel.app**

Projet soumis à [Cosmo Hacks 2026](https://cosmohacks.devpost.com) — thème *Tech for Student & Community Life* — deadline **18 janvier 2027, 16:00 CST**.

## Le problème

Un étudiant qui veut un extrait de naissance, un casier judiciaire ou un certificat de résidence doit demander autour de lui, tomber sur des infos périmées, se déplacer pour découvrir qu'il manque une pièce. Personne ne centralise les **pièces exactes, le coût réel, le délai et le lieu**.

## Le produit

Un assistant en français qui répond :

> « Quelles pièces pour un extrait de naissance à Cotonou, ça coûte combien, ça prend combien de temps ? »

avec :
- la liste exacte des **pièces** à fournir
- le **coût** et le **délai** constatés
- le **lieu** et les étapes
- la **source officielle** et sa **date de dernière vérification**
- un statut clair : ✅ *vérifié* ou ⚠️ *à vérifier*

## Architecture

```
sources.yaml ──► pipeline/crawl.py ──► data/raw/*.md ──► pipeline/extract.py ──► data/fiches.json ──► docs/
                   (Firecrawl)            (pages brutes)        (Claude)          (fiches)        (UI web)
```

| Étape | Outil | Automatique ? |
|---|---|---|
| Découverte des URLs | Firecrawl `map` | ✅ |
| Collecte du contenu (rendu JS) | Firecrawl `crawl` / `scrape` | ✅ |
| Extraction en fiches structurées | Claude (sortie JSON) | ✅ |
| Rafraîchissement | n8n (cron hebdo) + diff | ✅ |
| Validation des fiches incertaines | humain (fichier `data/a_verifier`) | ❌ manuel |

## Sources officielles (v1)

- `service-public.bj` — portail des services publics (procédures, pièces, coûts)
- `gouv.bj` — portail du Gouvernement
- `anip.bj` — Agence Nationale d'Identification et de l'État Civil

## Démarrage

```bash
cd pipeline
pip install -r requirements.txt
cp ../.env.example ../.env        # renseigner FIRECRAWL_API_KEY et ANTHROPIC_API_KEY
python crawl.py                   # -> data/raw/
python extract.py                 # -> data/fiches.json
python export_app.py              # -> docs/data.js
# ouvrir docs/index.html dans un navigateur
```

## Structure

```
dossierbenin/
├── sources.yaml              sources et procédures à couvrir
├── schema/fiche.schema.json  schéma JSON d'une fiche
├── pipeline/
│   ├── crawl.py              Firecrawl : map + scrape -> data/raw
│   ├── extract.py            Claude : pages -> fiches structurées
│   └── export_app.py         fiches.json -> docs/data.js
├── data/
│   ├── fiches.json           fiches structurées (sortie)
│   └── a_verifier.md         file de validation humaine
├── docs/                      UI web statique (français, mobile-first)
└── n8n/                      workflow de rafraîchissement (cron)
```

## Licence

MIT © 2026 Kouagou Fernandez
