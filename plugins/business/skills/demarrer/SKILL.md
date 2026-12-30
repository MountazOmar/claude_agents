---
name: demarrer
description: Cadre un projet SaaS de la base agent-team avec son fondateur. Recueille l'idée (problème, cible, solution, marché), l'ambition (autofinancement ou levée, revenu visé, échéance) et les moyens (temps, budget, compétences, réseau, pays de résidence). Remplit business/contexte.md, projet.yaml et les premières hypothèses, puis consigne les décisions. Confronte ensuite l'objectif aux moyens : clients nécessaires, budget, temps, lieu, contenu d'un premier prototype. Utilise ce skill au démarrage d'un projet, et chaque fois que l'utilisateur parle de son budget, du temps qu'il peut y consacrer, du revenu qu'il vise ou de la façon de financer son projet, même sans dire « démarrer ».
argument-hint: "[idée ou contraintes, en quelques mots]"
---

# Démarrer un projet

Tout ce que la base produit ensuite se juge à ce que le fondateur veut et peut y mettre. Une idée raisonnable pour une équipe financée peut être mauvaise pour une personne seule qui travaille le week-end. Ce skill recueille ces données une fois, dans la source de vérité du projet. Il les confronte ensuite à l'idée, avant que des semaines y passent.

## 1. Lire le projet

Lis `projet.yaml`, `business/contexte.md`, `business/hypotheses.yaml`, `business/decisions.md` et, s'ils existent, `etudes/marche/synthese.md` et `etudes/fiche-idee.md`, la fiche écrite par `/business:evaluer-idees` avant la création du projet. Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`. Si le fondateur hésite encore entre plusieurs idées, ou n'en a pas, propose `/business:evaluer-idees`.

Ne redemande pas ce qui est déjà écrit, sauf si le fondateur veut le changer.

## 2. Recueillir ce qui manque

| Thème | Ce qu'il faut savoir |
|---|---|
| Idée | Le problème : pour qui, à quelle fréquence, comment il est résolu aujourd'hui. Qui paie et qui utilise. La solution envisagée. Le marché, pays ou zone |
| Ambition | Le financement : par le fondateur, par les revenus du produit, par une levée. Le revenu visé, en montant par mois, net ou en chiffre d'affaires, et à partir de quand |
| Moyens | Les heures par semaine, et quand (soirs, week-ends). Le budget de départ et ce qu'il doit couvrir. Les compétences : technique, vente, métier. Le réseau dans la cible. Le pays de résidence et de facturation, s'il diffère du marché |
| Limites | Ce que le fondateur refuse : quitter son emploi, s'endetter, démarcher au téléphone… |

Pars de ce que la demande contient déjà.

**S'il manque l'essentiel**, c'est-à-dire l'idée, ou à la fois le temps et le budget, pose tes questions avant d'écrire. Fais-le en un seul message, avec des mots simples.

**Sinon, n'attends pas.** Écris avec ce que tu as, et garde tes questions pour le compte rendu. Une réponse vague (« assez pour un complément de revenu ») ne bloque rien :
- propose des valeurs concrètes à choisir, par exemple 500, 1 000 ou 2 000 € par mois ;
- retiens la valeur médiane ;
- marque-la « à confirmer ».

## 3. Écrire dans le projet

- **`business/contexte.md`**
  - Complète les sections sans effacer ce qui y est.
  - Pour les contraintes, reprends les mots du fondateur.
  - Ce que tu as proposé porte « à confirmer ».
  - Une donnée qui change garde une trace : « (modifié le AAAA-MM-JJ, auparavant …) ».
- **`projet.yaml`**
  - Ne touche qu'à `ambition`, `marche` et, s'il a changé, `stade`. Garde les commentaires.
  - `ambition` vaut `bootstrap` si le projet se finance par le fondateur puis par ses revenus, `levee` s'il prévoit une levée, `a-definir` sinon.
- **`business/hypotheses.yaml`** : les données du fondateur dont les calculs auront besoin, sous ces noms, pour que les autres skills les retrouvent.

  | Nom | Contenu | Unité |
  |---|---|---|
  | `budget_depart` | Ce que le fondateur peut dépenser avant que le produit rapporte | devise donnée, par exemple EUR |
  | `heures_par_semaine` | Temps consacré au projet | heures par semaine |
  | `revenu_mensuel_vise` | Ce qu'il veut en tirer | devise par mois, en précisant « net » ou « chiffre d'affaires » |
  | `delai_revenu_vise_mois` | Quand il veut l'atteindre | mois à partir d'aujourd'hui |

  - **Ce que dit le fondateur** prend le statut `décidé`, confiance `forte`, avec sa phrase en source. Par exemple : `source: "fondateur, 2026-12-14 : « 800 euros pour démarrer »"`. Seul le fondateur change ces valeurs : aucune recherche ne les remplace.
  - **Ce que tu proposes** reste `estimé`, confiance `faible`, avec « à confirmer » dans la source.
  - **Une donnée que personne n'a donnée ni proposée** n'a pas d'hypothèse.
  - **Une valeur qui change** garde l'ancienne dans sa source.
- **`business/decisions.md`**
  - Ajoute une entrée pour le mode de financement, au format des conventions, la plus récente en haut.
  - Fais de même pour toute autre décision structurante prise pendant l'échange.

## 4. Confronter l'objectif aux moyens

Cette étape fait gagner le plus de temps, parce qu'elle dit tôt ce qui ne tient pas. Écris-la dans `etudes/cadrage.md`, datée, selon le format ci-dessous. Montre chaque calcul avec les noms des hypothèses qu'il utilise, pour qu'on puisse le refaire.

Ne fabrique aucun chiffre pour remplir le cadrage. Un prix, un coût ou un taux absent des hypothèses est signalé comme manquant. Tu peux aussi le donner en scénario, présenté comme tel. Ne le cherche pas sur le web : un chiffre trouvé ici échapperait au registre des sources. C'est le travail de `/business:etude-marche`, que tu proposeras pour le combler.

Présente les conflits comme des choix, avec leurs options. Le fondateur tranche.

1. **Clients nécessaires.** S'il existe un prix dans les hypothèses :
   - divise le revenu visé par le prix mensuel par client ;
   - convertis avec le taux de change des hypothèses quand les devises diffèrent ;
   - précise que c'est un plancher, avant coûts, impôts et charges ;
   - compare-le à ce que l'étude de marché juge atteignable, ou à la taille de la cible.

   Sans prix, dis qu'il reste à établir, et comment.
2. **Budget.** Range les dépenses connues en deux colonnes : dans le budget de départ, hors budget. Ce sont les coûts présents dans les hypothèses ou dans les études : intégrations, abonnements, frais d'ouverture. Relis la source de chaque coût pour savoir ce qu'il paie. Le prix d'un prestataire pour un travail que le fondateur sait faire, comme du développement ou une intégration, se compte en heures et non en euros. Seuls les frais qui restent, comme les abonnements, les commissions ou les frais d'ouverture, vont dans le budget. Le temps du fondateur n'est pas gratuit pour autant : il entre dans le calcul du temps.
3. **Temps.** Calcule les heures disponibles jusqu'à l'échéance, avec `heures_par_semaine` × semaines. Mets-les en regard de ce qui est prévu : entretiens, prototype, vente. Signale ce qui tombe hors des heures du fondateur, par exemple des clients joignables surtout en semaine pour qui ne travaille que le week-end. Si c'est une supposition, dis-le.
4. **Lieu.** Si le fondateur ne vit pas dans le pays visé, ou ne l'a pas dit, signale ce que ça change : entretiens sur place, facturation et devise, moyens de paiement locaux, statut juridique. Ajoute « À faire valider par un professionnel ».
5. **Premier prototype.** Déduis de tout cela ce qu'un premier prototype peut contenir dans ces limites, et ce qui doit attendre. Commence par ce qui teste les hypothèses les plus risquées.

```markdown
# Cadrage : objectif et moyens

> AAAA-MM-JJ · D'après `business/contexte.md` et `business/hypotheses.yaml`

## Ce que le fondateur veut et peut
| Donnée | Valeur | Hypothèse | Statut |

## Ce que l'objectif demande
## Ce que les moyens permettent
## Conflits à trancher
1. … Options : … ; ce que chacune implique.

## Premier prototype
- Dedans : …
- Plus tard : …
```

Reporte les conflits et les données à confirmer dans la section « Questions ouvertes » de `business/contexte.md`, avec un lien vers le cadrage.

## 5. Vérifier et rendre compte

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale. Puis rends compte en quelques lignes :
- ce qui est écrit, et ce qui reste « à confirmer » ;
- ce que l'objectif demande, en une phrase chiffrée, par exemple : « au moins 40 clients à 39 € par mois » ;
- les conflits à trancher, chacun avec ses options ;
- tes questions, s'il en reste ;
- la suite :
  - `/business:etude-marche` si l'étude n'existe pas ;
  - `/business:decouverte-client` pour confronter le problème et le prix à de vrais clients ;
  - `/business:modele-financier` pour chiffrer le projet mois par mois, une fois le prix et la cible connus ;
  - `/produit:premiere-version`, si la vague produit est active, pour choisir quoi construire une fois des clients entendus.
