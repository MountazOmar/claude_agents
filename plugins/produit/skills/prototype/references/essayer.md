# Faire essayer la maquette

Une demi-heure par personne, cinq personnes, et la maquette change. L'exemple suivi ici est fictif : un outil pour des ateliers de réparation de vélos.

## 1. Qui, et combien

- **Ceux qui s'en serviront**, au profil du client de départ. Si la patronne paie et que l'apprenti s'en sert, il faut voir les deux. Pas d'ami ni de parent : ils veulent te faire plaisir.
- **Ceux qui reçoivent quelque chose** : montre leur écran à un ou deux d'entre eux. Dix minutes suffisent.
- **Cinq personnes, puis tu corriges** et tu recommences avec d'autres. Cinq suffisent à trouver la plupart des problèmes courants [1]. Ce n'est pas une mesure : « 80 % réussissent » ne veut rien dire avec cinq personnes, « quatre sur cinq » oui.
- **Une séance à blanc** avant la première, avec quelqu'un de patient, pour découvrir ce qui cloche dans la maquette ou dans tes phrases.

## 2. `produit/maquette/plan-de-test.md`

Deux pages au plus, prêtes à lire pendant la séance.

```markdown
# Essai de la maquette · <projet>

> AAAA-MM-JJ · Séances de 30 minutes · Cinq personnes au plus, puis on corrige

## Ce qu'on veut savoir
<Deux ou trois questions, tirées des paris et des risques de la première version. Pour chacune, ce qui répondrait oui, et ce qui répondrait non.>

## Qui
<Le profil, où les trouver, qui a déjà un rendez-vous et quand.>

## Avant chaque séance
<Sur quoi on la montre, comment l'ouvrir, l'écran de départ, de quoi noter.>

## Déroulé
### 1. Sa dernière fois · 5 minutes, maquette fermée
### 2. Les tâches · 15 minutes
| # | À lire tel quel | Écran de départ | Réussi si | Étapes |
|---|---|---|---|---|
| T-1 | « … » | #atelier | … | P-1 |
### 3. Après · 5 minutes
### 4. La demande · 5 minutes

## Seuils, fixés avant de commencer
| On regarde | Seuil | Sinon |
|---|---|---|

## Noter une séance
<Où, et le modèle à copier.>
```

**Sans entretien derrière toi**, la première partie passe à quinze minutes et la séance à quarante : elle remplace l'entretien que tu n'as pas fait. Reprends les questions du guide d'entretien s'il existe.

**Les seuils.** Reprends ceux du plan de lancement ou des entretiens s'ils portent sur la même décision. Sinon, propose :

| On regarde | Seuil | Sinon |
|---|---|---|
| Chaque tâche | 4 personnes sur 5 la finissent seules | on corrige l'écran, et on recommence avec d'autres |
| L'engagement | 3 personnes s'engagent | les écrans ne sont pas en cause : retour aux entretiens, sans construire |

**La demande** est un acte qui coûte quelque chose : un acompte, une date de mise en service, une présentation à l'associé. Reprends l'offre du plan de lancement s'il y en a une. « Ça vous intéresse ? » n'est pas une demande.

## 3. Mener la séance

**Pour commencer, à lire tel quel** : « Je teste la maquette, pas vous : si quelque chose coince, c'est elle qui a tort. Dites tout haut ce que vous cherchez et ce que vous vous attendez à voir. Je répondrai peu, pour voir si l'écran suffit. Est-ce que je peux prendre des notes, sans votre nom ? »

- **Maquette fermée, demande la dernière fois** : comment ça s'est passé, avec quoi, ce que ça a coûté. Une fois l'écran vu, la personne parle de l'écran.
- **Lis la tâche, donne le téléphone, tais-toi.** C'est le plus difficile, et ce qui vaut le plus [2].
- **« Je clique où ? »** Réponds : « Que feriez-vous si je n'étais pas là ? »
- **N'aide qu'au moment où elle abandonne**, et note-le : « avec aide » n'est pas « seule ».
- **Note des gestes et des mots exacts** : « cherche en haut, revient, dit "il est où mon vélo ?" ». Une personne qui parle en faisant filtre ce qu'elle dit [3] : ce qu'elle fait compte plus.
- **Après les tâches** : « Qu'est-ce qui vous a surpris ? », « Qu'est-ce qui manque pour que vous vous en serviez lundi ? » Puis la demande, et le silence.
- **À ne pas faire** : présenter le produit avant, défendre un écran, annoncer la suite, demander si ça plaît.

**Où la montrer** : sur ton ordinateur (le téléphone s'y affiche dans un cadre), ou sur un téléphone, plus proche du vrai. Pour le téléphone, `maquette.py --servir` donne une adresse à ouvrir sur le même Wi-Fi ; sans Wi-Fi, partage la connexion de ton téléphone avec l'ordinateur. Copier le fichier sur le téléphone suffit parfois : essaie la veille, car certains l'ouvrent sans que les liens répondent. Une mise en ligne est possible, sur accord du fondateur.

## 4. Noter une séance

Dans la fiche de la personne, `etudes/clients/entretiens/E-NN.md`. Elle garde son numéro si elle a déjà été interrogée ; sinon, prends le suivant et la fiche habituelle. Ajoute :

```markdown
## Essai de la maquette · AAAA-MM-JJ

| Tâche | Résultat | Ce qu'elle a fait, ses mots |
|---|---|---|
| T-1 | seule | directement |
| T-2 | avec aide | cherche « prêt » dans la liste, n'ouvre pas la fiche. « Il est où, le bouton ? » |
| T-3 | pas finie | lit le message, craint qu'il parte tout seul |

- **Demande** : acompte de 30 € pour une place en avril
- **Réponse** : versé
```

Résultat : `seule`, `avec aide` ou `pas finie`. La réponse à la demande est un fait : versé, date fixée, refusé et pourquoi, sans réponse.

## 5. Analyser

Lis toutes les fiches qui ont une section « Essai de la maquette ». Compte ce qui est écrit : une tâche non notée n'est ni réussie ni ratée, dis qu'elle manque.

1. **Les tâches.** Combien seules, avec aide, pas finies, face au seuil fixé avant. Un seuil manqué est manqué : ne le change pas après coup.
2. **Ce qui a bloqué.** Regroupe par cause, pas par écran. D'abord ce qui a empêché quelqu'un de finir, puis ce qui a ralenti plusieurs personnes. Cinq corrections au plus, la plus simple possible pour chacune, et là où ils ont cherché : si trois personnes appuient sur la liste, c'est la liste qui doit répondre.
3. **Ce qu'ils ont raconté.** Un acte passé soutient une fonction : ajoute la personne à sa `preuve`. **Réussir une tâche ne prouve rien sur le besoin** : on peut comprendre un écran dont on n'a que faire. Un compliment non plus.
4. **Les engagements.** Qui a versé, fixé une date, accepté de présenter l'outil ? Ceux-là entrent dans `attendue_par`, et eux seuls.
5. **Ce qu'ils ont réclamé.** Une condition pour s'engager est une preuve. Une idée lancée en passant se note en `plus-tard`, avec qui l'a dite. Relis aussi les `revient_si` de ce qui attend : une condition remplie se signale et se chiffre, sans décider à la place du fondateur.

La décision vient de la combinaison :

| Les tâches | Les engagements | Alors |
|---|---|---|
| tenues | tenus | on construit : `/produit:premiere-version` recalcule avec les nouvelles preuves |
| manquées | tenus | on corrige l'écran, et d'autres personnes l'essaient avant qu'on construise cette fonction ; celles dont la tâche est passée peuvent commencer |
| tenues | manqués | on comprend l'outil sans en avoir besoin : ni nouveaux écrans, ni code, retour aux entretiens |
| manquées | manqués | le besoin d'abord : des écrans meilleurs ne le créeront pas |

**Moins de cinq séances** : dis ce qu'on sait déjà, et n'annonce pas de résultat. Trois personnes bloquées au même endroit suffisent pour corriger tout de suite.

### `produit/maquette/resultats.md`

Une section par série, la plus récente en haut. Quatre cents mots au plus.

```markdown
# Essais de la maquette · <projet>

## Série du AAAA-MM-JJ · <n> personnes (E-02, E-05…)

**Décision proposée** : <une phrase>

### Les tâches
| Tâche | Seules | Avec aide | Pas finies | Seuil | Tenu ? |
|---|---|---|---|---|---|

### Ce qui a bloqué, et ce qu'on change
| Ce qui s'est passé | Qui | Écran | Correction |
|---|---|---|---|

### Ce qu'on a appris sur le besoin
<Des faits, avec les identifiants. Ce qui contredit l'idée de départ d'abord.>

### Les engagements
<Qui, quoi, quand. Et qui a refusé, avec sa raison.>
```

## D'où vient cette méthode

1. Nielsen Norman Group, [« Why You Only Need to Test with 5 Users »](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/), 2000, et [« Usability Testing 101 »](https://www.nngroup.com/articles/usability-testing-101/), 2026.
2. GOV.UK, [« Using moderated usability testing »](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing), 2017 : des tâches qui ne soufflent pas la réponse, une personne qu'on rassure, un animateur qui se tait.
3. Nielsen Norman Group, [« Thinking Aloud: The #1 Usability Tool »](https://www.nngroup.com/articles/thinking-aloud-the-1-usability-tool/), 2012, avec ses limites.

Demander la dernière fois avant de montrer, et un engagement à la fin, vient de Rob Fitzpatrick, *The Mom Test*. Les seuils sont des règles de prudence, pas des mesures.
