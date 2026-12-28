---
name: financement
description: Calcule combien d'argent il manque à un projet SaaS de la base agent-team, coussin de sécurité compris, et comment le trouver. Cherche d'abord à réduire ou à décaler le besoin, puis compare les sources accessibles au fondateur (argent des clients, apport, aides et subventions, prêts, banque, investisseurs), avec leur coût et leurs conditions datées, et propose un plan de financement par étapes. Pour une levée de fonds, calcule la dilution. Utilise ce skill dès que l'utilisateur demande comment financer son projet, où trouver de l'argent, combien demander à une banque ou à des investisseurs, à quelles aides il a droit, s'il doit lever des fonds ou quelle part il céderait, même sans dire « financement ».
argument-hint: "[question précise, par exemple « à quelles aides j'ai droit ? » ou « et si je levais 100 000 € ? »]"
---

# Financement

Le modèle financier dit quand la trésorerie est au plus bas. Il reste à savoir combien il manque vraiment, si on peut s'en passer, et sinon où le trouver et à quel prix. Un conseiller (`business:conseiller-financement`) fait ce travail. Toi, tu prépares sa mission, tu refais ses calculs, tu consolides et tu rends compte.

Les chemins ci-dessous partent du dossier de ce skill. Donne-les en entier au conseiller, qui ne voit pas ta conversation :
- la méthode : `references/methode-financement.md` ;
- le calculateur, qui est le script d'assemblage : `../business-plan/scripts/assembler.py` ;
- le modèle financier, pour éprouver le besoin : `../modele-financier/scripts/modele_financier.py` ;
- le report des sources dans le registre : `../etude-marche/scripts/reporter_sources.py`.

## 1. Lire le projet

Lis `projet.yaml`, les fichiers de `business/`, `etudes/cadrage.md`, `etudes/finance/`, `etudes/gtm/` s'il existe, et `etudes/financement/` s'il existe.

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

**Il faut un modèle financier** (`etudes/finance/modele.yaml`). Sinon, arrête-toi, explique que le besoin se calcule à partir de lui, et propose `/business:modele-financier`. Un montant choisi au jugé serait trop bas, et le projet s'arrêterait en route, ou trop haut, et le fondateur céderait plus que nécessaire.

Dans les autres cas, continue, mais préviens :
- **sans budget de départ** (`budget_depart`), l'étude dira le besoin total, pas ce qui manque : propose `/business:demarrer` ;
- **sans le pays de résidence du fondateur**, les aides ne peuvent pas être confirmées : l'étude traitera le pays le plus probable, et le dira.

Si `etudes/financement/` existe déjà, c'est une **mise à jour**.

**Le plan de lancement a besoin de sa version prudente.** Si le modèle a un scénario `gtm` sans `gtm_bas`, ajoute `gtm_bas` et relance `modele_financier.py`, comme l'explique la partie « Les scénarios » de `../modele-financier/references/methode-modele.md`. Le besoin se mesure sur le plan que le fondateur va suivre, quand il marche moins bien que prévu. Le scénario `bas` part du central : c'est un autre plan.

## 2. Lancer le conseiller

Attribue-lui une plage d'identifiants de sources : la centaine libre qui suit le plus grand identifiant de `business/sources.md`. Un identifiant n'est jamais réutilisé.

Lance un agent `business:conseiller-financement`. Donne-lui :
- les chemins complets de la méthode, du calculateur et du modèle financier ;
- la date du jour et sa plage d'identifiants ;
- la demande du fondateur, avec ses mots ;
- le mode, création ou mise à jour.

Il écrit `etudes/financement/strategie.md` et ajoute ses hypothèses à `business/hypotheses.yaml`. Il travaille seul : ne modifie pas ces fichiers pendant ce temps. Attends qu'il ait fini, et ne donne aucun montant au fondateur avant ta relecture.

## 3. Relire

1. **Le besoin se recalcule.** Reprends chaque formule de l'étude avec le calculateur :

   ```bash
   uv run <dossier de ce skill>/../business-plan/scripts/assembler.py --calculer "<formule>"
   ```

   Compare les résultats, pour le scénario de référence et pour le scénario prudent.
2. **Les conditions ont une source.** Chaque montant, taux ou critère d'une aide ou d'un prêt cite un S-… du registre ou de la section « Sources ». Sinon, retire le détail, et garde la question.
3. **Le plan tient sans argent espéré.** Une aide non obtenue ne compte pas dans les ressources.
4. **L'ambition est respectée**, et le risque personnel est dit.
5. **Les hypothèses sont honnêtes.** Aucune valeur existante n'a changé, et le conseiller n'a pas touché au modèle financier. Dans un dépôt git, `git diff` le montre.

Corrige toi-même un écart simple. Pour un problème de fond, relance le conseiller en mode mise à jour, avec une consigne précise.

## 4. Consolider les sources

Si l'étude a une section « Sources », reporte ses lignes dans le registre :

```bash
uv run <dossier de ce skill>/../etude-marche/scripts/reporter_sources.py etudes/financement/strategie.md
```

## 5. Vérifier

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale.

## 6. Rendre compte

En quelques lignes :
- ce qui manque, et dans quel scénario, coussin compris ;
- ce qui le réduit, et de combien ;
- la source recommandée, ce qu'elle coûte et ce que le fondateur risque ;
- ce qui est écarté, en une phrase ;
- la prochaine étape, et le signal qui déclenche la suivante ;
- le bilan de la vérification ;
- les décisions qui lui reviennent.

Une fois qu'il a tranché, consigne sa décision dans `business/decisions.md`. S'il retient un prêt, une aide ou un autre apport, propose `/business:modele-financier` pour l'ajouter au modèle, puis `/business:business-plan` pour mettre les documents à jour.

Toute demande, tout dossier et toute prise de contact attendent son accord explicite.
