---
name: veille
description: Fait une passe de veille sur le marché d'un projet SaaS de la base agent-team. Revérifie sur le web les faits dont dépendent les décisions du fondateur (prix et offres des concurrents, règles, conditions des partenaires), cherche les nouveaux entrants, puis dit ce qui a changé et ce que ça touche dans le projet, hypothèses et documents compris. Utilise ce skill dès que l'utilisateur demande ce qui a bougé, les nouvelles de ses concurrents, si ses prix, ses sources ou son étude de marché sont encore à jour, s'il y a un nouveau concurrent ou une nouvelle règle, ou veut surveiller son marché, même sans dire « veille ». Pour une première étude, utilise plutôt etude-marche.
argument-hint: "[ce qu'il faut regarder, par exemple « seulement les prix », ou « planifie-la »]"
---

# Veille

Une étude de marché vieillit sans prévenir. La veille revérifie une courte liste de faits, ceux qui changeraient une décision, et relie chaque changement à ce qu'il touche dans le projet. Elle ne refait pas l'étude et n'est pas une revue de presse : une passe sans changement est un résultat normal, qui se dit en deux lignes.

Chemins, depuis le dossier de ce skill :
- le script : `scripts/suivre.py` ;
- les références : `references/format-suivi.md` et `references/methode-releve.md` ;
- le report des sources : `../etude-marche/scripts/reporter_sources.py` ;
- les calculs « et si… ? » : `../modele-financier/scripts/modele_financier.py`.

## 1. Vérifier qu'il y a de quoi comparer

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`. Sans étude dans `etudes/marche/`, il n'y a pas de point de départ : dis-le et propose `/business:etude-marche`, sans rien créer.

Si `etudes/veille/suivi.yaml` manque, crée-le d'après l'étude de marché, les hypothèses et la stratégie de lancement, selon `references/format-suivi.md`. Ça ne demande aucune recherche. S'il existe, il appartient au fondateur : complète-le s'il le demande, sans réécrire ses choix.

## 2. Choisir les points

```bash
uv run <dossier de ce skill>/scripts/suivre.py preparer
```

Le script prend les points arrivés à échéance, dix au plus, les plus importants d'abord, et crée le relevé à remplir. Selon la demande : `--points V-01,V-03` pour un sujet précis, `--tout` si le fondateur veut tout revérifier maintenant.

S'il répond qu'il n'y a rien à faire, arrête-toi là : dis quels points sont suivis, à partir de quand une passe sera utile, et qu'il peut demander une passe complète tout de suite. Relire des pages vues la semaine dernière consommerait son quota pour rien.

## 3. Lancer l'analyste

Lance **un seul** agent `business:analyste-marche`. Donne-lui :
- le chemin complet du relevé à remplir et de `references/methode-releve.md`, qui remplace le format habituel d'un volet ;
- la plage d'identifiants donnée par le script, et la date du jour ;
- le produit, le pays et ses langues, en trois lignes ;
- le chemin de `etudes/marche/b-concurrence.md`, s'il existe, pour ne pas annoncer comme nouveau un acteur déjà étudié.

Ne lui dis pas quel changement tu attends.

## 4. Contrôler et relier

```bash
uv run <dossier de ce skill>/scripts/suivre.py bilan etudes/veille/AAAA-MM-JJ-releve.md
```

Le script refuse un statut sans preuve, compare à l'état précédent et liste les hypothèses et les lignes des documents qui s'appuient sur chaque ancien fait. S'il signale un problème de forme, corrige-le à partir de ce que l'analyste a rapporté. S'il manque une preuve, le point passe à « non vérifié » : ne la reconstitue pas. Puis reporte les sources :

```bash
uv run <…>/etude-marche/scripts/reporter_sources.py etudes/veille/AAAA-MM-JJ-releve.md
```

Regarde ensuite chaque changement avec bon sens. Compare-t-on la même chose ? La preuve dit-elle vraiment ça ? Une erreur de l'étude est une correction, pas un mouvement du marché.

## 5. Mesurer l'effet

Pour chaque changement ou correction qui touche une hypothèse du modèle, calcule ce qu'il ferait, sans rien modifier :

```bash
uv run <…>/modele-financier/scripts/modele_financier.py --essai "reprend = gtm; prix_mensuel = 29"
```

Pars de `gtm` s'il existe, sinon du scénario central. Ne calcule que ce qui répond à une question réelle : un concurrent qui baisse son prix ne baisse pas le tien, mais « et si je m'alignais ? » est une vraie question.

Ne change ni les hypothèses, ni les études, ni les livrables. Le fondateur a demandé ce qui a bougé ; adapter son plan est sa décision, et une hypothèse modifiée recalcule aussitôt tous ses documents.

## 6. Écrire le rapport

Écris `etudes/veille/AAAA-MM-JJ.md` (le nom donné par le script), en 350 mots au plus :

```markdown
# Veille du AAAA-MM-JJ · <projet>

> N points vérifiés sur M · dernière passe : AAAA-MM-JJ, ou « première passe »

**En une phrase** : ce qui compte, ou « rien qui change tes décisions ».

## Ce qui a changé
Un paragraphe par fait : avant, maintenant [S-…], ce que ça touche, l'effet calculé s'il y en a un.

## Erreurs de l'étude
Ce que l'étude disait à tort, et où.

## Pas vérifié
Le point, la raison et comment le vérifier à la main.

## À décider
Une question par changement qui en mérite une, avec ta recommandation.
```

Supprime une section vide, sauf « Pas vérifié » : quand tout l'a été, écris « tout a été vérifié ». Ne pas avoir pu lire une page ne veut pas dire que rien n'a changé, et le fondateur doit faire la différence. Un point juridique, fiscal ou comptable porte la mention « À faire valider par un professionnel ».

Pour une nouveauté à suivre, ajoute un point à la fin de `suivi.yaml`, avec son constat, sa source et la date du jour.

Lance enfin `socle:verifier-projet` et corrige ce qui vient de cette passe.

## 7. Rendre compte

Commence par la phrase qui compte. Donne ensuite les changements avec leur effet, ce qui n'a pas pu être vérifié, les décisions à prendre avec ta recommandation, et le chemin du rapport. Si c'est la première passe, montre la liste des points suivis en une ligne chacun, pour qu'il en ajoute ou en retire.

Quand il accepte une modification, applique-la : hypothèse mise à jour avec l'ancienne valeur dans `source`, passages de l'étude corrigés avec une ligne « Mis à jour le … », puis recalcul (`/business:modele-financier`). Si c'est un vrai choix, il va dans `business/decisions.md`.

## Planifier

La veille se lance à la main. Ne la planifie jamais de toi-même, et ne le propose pas à chaque passe. Si le fondateur le demande, dis-lui d'abord ce que ça implique : une passe consomme son quota même quand rien n'a bougé, et un agent planifié dans le cloud travaille sur la version du projet poussée sur GitHub, qui doit donc être à jour. Conviens de la fréquence (une fois par mois suffit en général), puis, avec son accord explicite, utilise le skill `schedule`.
