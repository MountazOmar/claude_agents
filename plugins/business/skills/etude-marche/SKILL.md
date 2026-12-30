---
name: etude-marche
description: Mène l'étude de marché du projet SaaS ouvert, avec des sources datées — taille du marché et segments (TAM, SAM, SOM), concurrence, clients et environnement (usages, moyens de paiement, réglementation) — puis une synthèse avec une recommandation. Utilise ce skill dès que l'utilisateur demande une étude de marché, veut savoir si son marché est assez grand, qui sont ses concurrents, combien de clients il peut viser ou s'il doit se lancer, même sans prononcer les mots « étude de marché ».
argument-hint: "[précisions sur le périmètre]"
---

# Étude de marché

Tu orchestres. Trois analystes (`business:analyste-marche`) traitent chacun un volet en parallèle, chacun dans son propre contexte. Toi, tu cadres, tu consolides la source de vérité du projet et tu rédiges la synthèse. Cette répartition garde ton contexte libre pour le jugement d'ensemble, et deux analystes n'écrivent jamais dans le même fichier.

Les fichiers `references/…` cités ci-dessous sont dans le dossier de ce skill : donne aux analystes leur chemin complet.

## 1. Lire le projet

Lis `projet.yaml`, `business/contexte.md`, `business/hypotheses.yaml`, `business/sources.md` et, s'il existe, le dossier `etudes/marche/`. Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

Si `etudes/fiche-idee.md` existe, le projet vient de `/business:evaluer-idees`. Cette fiche n'est pas une étude : donne-la aux analystes comme point de départ, avec ce qui tuerait l'idée à vérifier en priorité. S'il y a aussi une carte dans `etudes/opportunites/`, donne sa demande au volet A et au volet C, et son offre au volet B : ces faits n'ont pas à être cherchés deux fois, seulement complétés et vérifiés.

Si une étude existe déjà, ne l'écrase pas. Si l'utilisateur demande de la compléter ou de la corriger, suis « Mettre à jour une étude existante » ; sinon, demande-lui s'il faut la mettre à jour ou la refaire.

## 2. Cadrer

Déduis du contexte, et des précisions données en argument, le produit, le pays ou la zone, les segments plausibles et les concurrents ou modèles cités par l'utilisateur. Ne pose de question que si le pays ou le produit restent inconnus : sans eux, la recherche n'a pas d'objet. Sinon, annonce ton cadrage en trois lignes et lance.

Attribue à chaque volet une plage libre d'identifiants de sources : les trois centaines qui suivent le plus grand identifiant de `business/sources.md` (S-100 à S-199, S-200 à S-299 et S-300 à S-399 si le registre est vide).

## 3. Lancer les trois analystes en parallèle

Dans un seul message, lance trois agents `business:analyste-marche` :

| Volet | Méthode | Fichier à écrire |
|---|---|---|
| A. Taille du marché et segments | `references/volet-taille.md` | `etudes/marche/a-taille-et-segments.md` |
| B. Concurrence | `references/volet-concurrence.md` | `etudes/marche/b-concurrence.md` |
| C. Clients et environnement | `references/volet-clients.md` | `etudes/marche/c-clients-et-environnement.md` |

Chaque consigne contient le volet, le chemin complet de sa méthode et de `references/format-volet.md`, le chemin complet du fichier à écrire, la plage d'identifiants, la date du jour et le contexte du projet : le contenu de `projet.yaml` et de `business/contexte.md`, plus ton cadrage. Les analystes ne voient pas ta conversation : tout ce qu'ils doivent savoir tient dans la consigne.

## 4. Consolider

Quand les trois fichiers existent, lis-les en entier : les arbitrages et la synthèse en dépendent.

1. **Sources** : reporte-les dans le registre avec le script du skill. Il ajoute les lignes nouvelles à la fin du tableau de `business/sources.md`, garde celles qui y sont déjà, et n'écrit rien s'il trouve un identifiant pris par deux sources différentes :

   ```bash
   uv run <dossier de ce skill>/scripts/reporter_sources.py etudes/marche/a-taille-et-segments.md etudes/marche/b-concurrence.md etudes/marche/c-clients-et-environnement.md
   ```

   Recopier ces lignes à la main coûterait cher et risquerait d'en altérer une. S'il signale un problème, corrige le volet en cause et relance-le.
2. **Hypothèses** : ajoute à `business/hypotheses.yaml` les hypothèses proposées par les volets. C'est un travail de jugement : deux volets peuvent proposer la même grandeur sous deux noms, ou deux valeurs pour la même grandeur. Garde une seule entrée par grandeur, la mieux sourcée, et signale l'écart dans la synthèse.
3. **Calculs** : une valeur calculée, comme le TAM, le SAM ou le SOM, doit pouvoir se recalculer quand une hypothèse change. Écris ces calculs dans `etudes/marche/calcul_taille.py` (en-tête PEP 723, lancé avec `uv run`), qui lit `business/hypotheses.yaml`, et donne la formule dans le champ `source` de chaque valeur calculée.
4. **Synthèse** : écris `etudes/marche/synthese.md` selon `references/format-synthese.md`. C'est le document que le fondateur lira : chaque chiffre y renvoie à une source (S-…) ou à une hypothèse.

## 5. Vérifier

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale, comme une source citée mais absente du registre ou une hypothèse mal formée. Puis relis la synthèse en investisseur sceptique : une affirmation sans appui disparaît ou devient une question ouverte.

## Mettre à jour une étude existante

Quand l'utilisateur veut compléter ou corriger une étude, par exemple un concurrent oublié ou un chiffre à revoir, ne relance que les volets concernés :

1. **Attribue aux nouvelles sources la centaine libre suivante** (S-400 à S-499 après une étude en S-100 à S-399). Un identifiant n'est jamais réutilisé.
2. **Lance un analyste par volet concerné.** En plus de la consigne habituelle, donne-lui :
   - le volet existant, à mettre à jour en place ;
   - ce qu'il faut vérifier ou ajouter ;
   - la consigne de garder les sources existantes avec leurs identifiants.
3. **Consolide** comme au § 4 : le script ne reporte que les nouvelles sources, et les hypothèses touchées gardent la trace de leur ancienne valeur dans `source`.
4. **Mets à jour la synthèse** : les sections touchées, plus une ligne « Mis à jour le AAAA-MM-JJ : … » sous son en-tête. Si la recommandation change, dis-le clairement.
5. **Vérifie et rends compte**, comme aux § 5 et 6.

## 6. Rendre compte

Le détail est dans la synthèse : ton compte rendu sert à décider de la suite, il reste donc court. Donne les chiffres clés avec leur niveau de confiance, la cible prioritaire recommandée, les principaux risques, la recommandation et les hypothèses à valider d'abord en entretien. Termine par le chemin de la synthèse.

Quand l'utilisateur tranche (cible, poursuite ou arrêt), consigne sa décision dans `business/decisions.md`.
