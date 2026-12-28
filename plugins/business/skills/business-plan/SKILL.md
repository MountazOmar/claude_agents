---
name: business-plan
description: Rédige le business plan et le pitch deck d'un projet SaaS de la base agent-team, à partir de ses études, de ses hypothèses et de son modèle financier, pour un lecteur précis (banque, investisseur, organisme public, futur associé, ou le fondateur lui-même). Chaque chiffre est calculé depuis le projet et suit ses hypothèses, et le document passe par une revue critique avant d'être remis. Utilise ce skill dès que l'utilisateur demande un business plan, un pitch deck, une présentation pour une banque, un investisseur ou un associé, un dossier ou un résumé d'une page à montrer, ou veut remettre ces documents à jour après un changement de prix, d'hypothèse ou de plan, même sans dire « business plan ».
argument-hint: "[lecteur et format, par exemple « pour ma banque » ou « seulement le pitch deck »]"
---

# Business plan et pitch deck

Le fondateur défendra ces documents devant quelqu'un. Un chiffre faux, ou une promesse que le projet contredit, se voit à la première question, et le reste n'est plus cru. Les documents reprennent donc ce que le projet a établi, disent ce qui reste à prouver, et passent devant un contradicteur avant d'être remis.

- `business:redacteur` écrit les documents, sans rien inventer ;
- `scripts/assembler.py` y met les chiffres du projet : changer une hypothèse et relancer le script met tout à jour ;
- `business:avocat-du-diable` les attaque comme le ferait un lecteur exigeant ;
- toi, tu prépares, tu contrôles, tu fais corriger et tu rends compte.

Les chemins ci-dessous partent du dossier de ce skill. Donne-les en entier aux agents, qui ne voient pas ta conversation :
- la méthode de rédaction : `references/methode-livrables.md` ;
- le script d'assemblage : `scripts/assembler.py` ;
- la méthode de revue : `../challenge/references/methode-revue.md` ;
- le calcul du modèle financier : `../modele-financier/scripts/modele_financier.py`.

## 1. Vérifier que le projet est prêt

Lis `projet.yaml`, les fichiers de `business/`, `etudes/cadrage.md`, les synthèses de `etudes/marche/`, `etudes/clients/`, `etudes/finance/`, `etudes/gtm/` et `etudes/financement/`, et ce qui existe déjà dans `livrables/` et `etudes/revues/`.

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

**Il faut une étude de marché et un modèle financier** : `etudes/marche/synthese.md` et `etudes/finance/modele.yaml`. S'il manque l'un ou l'autre, arrête-toi. Dis ce qui manque, et propose `/business:etude-marche` ou `/business:modele-financier`. Un business plan écrit sans eux serait rempli de chiffres inventés, que le fondateur devrait défendre sans savoir d'où ils viennent. L'urgence n'y change rien.

Dans les autres cas, continue, mais préviens, et le document le dira aussi :
- **sans go-to-market**, il ne pourra pas dire comment arrivent les premiers clients : propose `/business:gtm` ;
- **sans entretiens analysés**, il n'aura aucune preuve venue de clients : propose `/business:decouverte-client` ;
- **sans cadrage**, il ne pourra pas comparer le projet à l'objectif du fondateur : propose `/business:demarrer`.

**Si le document demande de l'argent à son lecteur** (banque, investisseur, organisme public) et que `etudes/financement/` n'existe pas, lance d'abord le skill `business:financement` : le montant demandé doit sortir d'un calcul.

## 2. Choisir le lecteur et les documents

- **Le lecteur** vient de la demande. Si elle ne le dit pas, prends un futur associé pour un projet autofinancé, et un investisseur si `ambition: levee`. Dis ton choix dans le compte rendu.
- **Les documents** : le business plan et le pitch deck. Un seul des deux si la demande n'en nomme qu'un. Le résumé d'une page seulement s'il est demandé.
- **Les fichiers** : `business-plan.md`, `pitch-deck.md`, `une-page.md`. S'il existe déjà une version pour un autre lecteur, garde-la, et ajoute le lecteur au nom de la nouvelle : `business-plan-banque.md`.

Si le document existe déjà pour ce lecteur, c'est une **mise à jour**.

**Prépare les scénarios du document**, en suivant la partie « Les scénarios » de `../modele-financier/references/methode-modele.md` :
1. **La référence** est `gtm` s'il existe, sinon le central. C'est ce que le projet a étudié : le document n'en change pas.
2. **Sa version prudente** est `gtm_bas`, ou `bas` quand la référence est le central. Si `gtm` existe sans `gtm_bas`, ajoute-le : `bas` part du central, et il peut être plus optimiste que le plan sur certains points.
3. **Ce que le lecteur apporte.** Un futur associé, une banque ou un investisseur veut savoir ce que son arrivée change. Ajoute un scénario qui reprend la référence (`a_deux`, `avec_pret`…) et n'y met que son temps, son argent et ce qu'il faudra lui rembourser. Fais de même à partir de la version prudente, qui lui dit ce qu'il risque. Son apport est une hypothèse nommée, « décidé » si le fondateur l'a donnée, sinon « estimé », avec sa justification.

Relance `modele_financier.py` si tu as ajouté un scénario.

## 3. Lancer le rédacteur

Lance un agent `business:redacteur`. Donne-lui :
- les chemins complets de la méthode de rédaction et du script d'assemblage ;
- la date du jour ;
- le lecteur, et la décision que le fondateur attend de lui ;
- les scénarios du document : la référence, sa version prudente, et ceux qui chiffrent l'apport du lecteur ;
- les documents à écrire et leurs noms de fichiers ;
- la demande du fondateur, avec ses mots ;
- le mode, création ou mise à jour.

Il écrit les gabarits dans `livrables/gabarits/`, puis le script écrit les documents dans `livrables/`. Attends qu'il ait fini, et ne donne rien au fondateur avant la revue.

## 4. Contrôler

1. Relance l'assemblage :

   ```bash
   uv run <dossier de ce skill>/scripts/assembler.py
   ```

   Il ne doit rester ni erreur, ni chiffre sans origine, ni document trop long. S'il signale que le prévisionnel n'est plus à jour, relance `modele_financier.py`, et propose `/business:modele-financier` pour que la synthèse financière suive.
2. Lis les documents assemblés comme leur lecteur :
   - le résumé dit tout, y compris ce qui n'est pas prouvé et ce que le prévisionnel n'atteint pas ;
   - les chiffres viennent du scénario de référence, le même dans les deux documents ; la version prudente et l'apport du lecteur sont montrés à côté, jamais à sa place ;
   - chaque réserve est dite une fois, à sa place : un document qui s'excuse à chaque partie ne convainc personne ;
   - le résumé et le deck comparent quatre scénarios au plus ;
   - la limite écrite en tête du gabarit est celle de la méthode, et le script ne signale aucun document trop long ;
   - une proposition n'est pas présentée comme une décision ;
   - aucun parcours, partenaire, client ou témoignage n'est inventé ;
   - aucun mot interne au projet n'y reste : nom d'hypothèse, de scénario, de fichier ou de skill.

Corrige toi-même un écart simple, toujours dans le gabarit, jamais dans le document final : le script le remplacerait.

## 5. Faire relire

Lance un agent `business:avocat-du-diable`. Donne-lui :
- le chemin complet de la méthode de revue ;
- les chemins complets des deux scripts, assemblage et modèle financier ;
- les documents à relire, leur lecteur et la décision attendue de lui ;
- la date du jour, et le rapport à écrire : `etudes/revues/AAAA-MM-JJ-business-plan.md`.

Il écrit son rapport sans toucher aux documents. Vérifie toi-même chaque objection bloquante ou importante à l'endroit qu'elle cite : un relecteur peut se tromper, et une fausse objection abîmerait le document.

## 6. Corriger

- **Ce qui relève du texte** : corrige-le dans le gabarit, ou relance le rédacteur en mode correction, avec la liste des objections retenues.
- **Ce qui relève du projet** (une preuve qui manque, une hypothèse à vérifier, un choix à faire) : le document le dit, et tu le rapportes au fondateur. Ne change ni une hypothèse ni une décision pour faire taire une objection.

Une correction remplace un passage. Si chacune ajoute une phrase, le document s'allonge, se répète, et perd son lecteur. Un document qui tenait dans sa limite avant la revue y tient encore après : si le script le dit trop long, coupe ce qui se répète.

Relance l'assemblage. Complète ensuite la section « Suite donnée » du rapport de revue : pour chaque objection, corrigée, écrite comme réserve, laissée au fondateur, ou écartée avec la raison.

Une seule passe suffit. S'il reste une objection bloquante, dis au fondateur que le document n'est pas prêt à être envoyé, et ce qui le débloquerait.

## 7. Vérifier

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale. Ne saute pas cette étape : le document cite des sources et des entretiens que son lecteur peut demander à voir.

## 8. Rendre compte

En quelques lignes :
- les documents écrits, et pour quel lecteur ;
- l'histoire en deux phrases, avec les trois chiffres qui la portent ;
- ce que le lecteur attaquera en premier, et la réponse qu'a le fondateur, s'il en a une ;
- les scénarios ajoutés au modèle financier, avec les valeurs supposées que le fondateur doit confirmer ;
- les passages « [À compléter : …] » qu'il doit remplir, dans les gabarits, et les décisions à prendre avant de s'en servir ;
- le bilan de la revue et de la vérification.

L'envoi du document revient au fondateur : n'envoie et ne publie rien sans son accord explicite.

## Mettre à jour après un changement

- **Seuls des chiffres ont changé** (une hypothèse, le modèle) : relance `modele_financier.py`, puis `assembler.py`. Relis ensuite les phrases autour des valeurs modifiées, par exemple avec `git diff livrables/` : le chiffre est juste, mais un « suffit » ou un « dès la première année » a pu devenir faux.
- **Des faits ont changé** (entretiens, décision, nouveau plan) : relance ce skill. Le rédacteur ne reprend que ce que le changement concerne.
- **Le script refuse de remplacer un document modifié à la main** : reporte ces changements dans le gabarit, puis relance-le avec `--forcer`.

## Autres formats

Markdown par défaut. Un Google Docs, un Google Slides, un PDF ou un PowerPoint seulement si le fondateur le demande, à partir du document assemblé et sans sa première ligne technique.
