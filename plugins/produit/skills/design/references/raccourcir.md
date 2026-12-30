# Raccourcir un geste

Un geste est une chose que la personne vient faire : noter un vélo, marquer qu'il est prêt, voir ce qui reste à rendre. Entre son intention et le résultat, tout est de l'effort : chercher, lire, toucher, taper, attendre, se souvenir. Raccourcir un geste, c'est retirer de l'effort.

L'exemple suivi ici est fictif : un outil pour des ateliers de réparation de vélos.

## 1. Ce que le script compte

- **Un clic** par écran quitté, et un par choix qui n'a pas de réponse d'avance. Chaque étape d'un formulaire coûte donc un clic de plus.
- **Un champ** par information à taper ou à choisir dans une liste. Un champ déjà rempli, facultatif, ou que le geste laisse vide ne compte pas. Un champ `readonly` compte : dans le vrai produit, quelqu'un le remplira.

Ce compte est un signal, pas un but. La règle des « trois clics au plus » ne repose sur aucune étude : ce qui décourage est l'effort total, et un clic évident coûte moins qu'une phrase à déchiffrer [1][2]. **Si retirer un clic fait hésiter, remets-le.**

La fréquence décide de l'ordre. Un geste fait six fois par jour revient cent vingt fois par mois : une seconde gagnée là vaut mieux qu'un écran de réglages parfait. Prends le nombre dans les entretiens, sinon suppose-le et écris « supposé ».

## 2. Mesurer avant de changer

Décris d'abord chaque geste **tel qu'il est aujourd'hui** dans la maquette, avec `clics` égal à ce que l'inventaire compte, puis lance le script une fois. Il garde ces nombres dans `mesures.csv` : c'est le point de départ. Change la maquette seulement après. Sans ce premier passage, personne ne saura ce qui a été gagné.

## 3. Dans quel ordre couper

Prends les gestes du plus lourd au plus léger, et pose ces questions dans l'ordre. Les premières rapportent le plus [3].

| | La question | Ce qui part | À l'atelier de vélos |
|---|---|---|---|
| 1 | **Que se passe-t-il si on ne le demande pas ?** Si rien ne change, ça part. | un champ, un écran | la marque et le modèle : personne ne les relit |
| 2 | **Le produit le sait-il déjà ?** Déjà dit, calculable, ou presque toujours pareil. | un champ | à rendre « ce soir », déjà choisi, parce que c'est le cas huit fois sur dix |
| 3 | **Faut-il le savoir maintenant ?** | un champ au mauvais moment | le détail de la réparation se note quand le client est parti |
| 4 | **Faut-il ouvrir la fiche pour cela ?** | un écran | « Prêt » est sur la ligne du vélo |
| 5 | **Et si elle se trompe ?** Un geste qui se défait n'a pas besoin de confirmation. | une confirmation | « Gazelle bleu est prêt. Annuler » |
| 6 | **Cet écran apprend-il quelque chose ?** Un aperçu de ce qu'on vient de taper, un « Merci » avec un bouton. | un écran | le message de réussite s'affiche dans la liste où l'on revient |
| 7 | **Le geste se répète-t-il d'un coup ?** | tous les suivants | le premier jour, coller la liste des clients au lieu de les saisir |
| 8 | **Ce qui reste peut-il s'écrire plus vite ?** | de la frappe | clavier de chiffres pour un numéro, trois boutons au lieu d'une date |

Pour chaque champ qui reste, `systeme.yaml` dit pourquoi on ne peut pas s'en passer. Une raison qui commence par « ça pourrait servir » veut dire qu'il part.

## 4. Un formulaire en une étape ou en plusieurs ?

Il se raccourcit en posant moins de questions. Entasser huit champs sur un écran retire des clics et ajoute un mur.

- **Une question par écran** quand la personne ne le remplira qu'une fois, ou quand une réponse change la suite. GOV.UK commence toujours ainsi, puis regroupe ce que les essais permettent de regrouper [4].
- **Un seul écran** pour un geste de tous les jours : trois champs au plus, et le bouton visible sans défiler.
- **Ne redemande jamais** ce que la personne a déjà donné dans le même parcours [5].
- **Un champ facultatif** est d'abord un champ à retirer. S'il reste, écris « (facultatif) » dans son libellé, sans astérisque [4].

## 5. Ce qu'on ne coupe pas

- **Une règle du métier.** Un champ qu'une règle exige (R-01) reste, comme l'ordre qu'elle impose. Si elle coûte trop de clics, dis au fondateur combien : la changer est sa décision.
- **La relecture avant ce qui ne se rattrape pas** : un message qui part chez quelqu'un, un paiement, une suppression définitive. Là, une confirmation sert, à condition de rester rare et que ses boutons nomment l'action : « Supprimer la fiche » et « La garder », pas « Oui » et « Non » [6].
- **Ce que la loi demande** : un consentement, une mention. À faire valider par un professionnel.
- **Ce qui se voit.** Un geste caché derrière un appui long ou une icône sans mot économise un clic à ceux qui savent, et perd les autres.
- **L'honnêteté.** Une option payante ou un abonnement ne se coche jamais d'avance [3].

## 6. Ce qui rend fluide

Une maquette ne montre qu'une partie de tout cela. Le reste s'écrit dans les motifs, que chaque fonction suivra.

- **Une réponse tout de suite.** Jusqu'à un dixième de seconde, on croit agir directement. Au-delà d'une seconde, on perd le fil ; au-delà de dix, on fait autre chose [7]. L'écran change donc au clic, et l'envoi se termine derrière. Un bouton qui attend le montre (`aria-busy="true"`).
- **On revient où l'on était** : dans la liste, au même endroit, avec le message qui dit ce qui s'est passé.
- **On enchaîne** : après un vélo noté, le suivant est à un clic.
- **Rien ne bouge sous le doigt.** Quand le même geste se répète sur une liste, ce qui apparaît ne décale pas la ligne suivante : le message se met en bas, dans `action-bas`, et la ligne touchée garde sa place, cochée.
- **Le produit se souvient** : le dernier choix devient celui par défaut.
- **On peut être interrompu.** À l'atelier, le téléphone sonne : ce qui est tapé est encore là au retour, même sans réseau.

## 7. Finir

1. `clics` descend au nombre que la maquette atteint maintenant. Ce sera la limite des spécifications et du code.
2. Compte aussi le cas rare : raccourcir le geste courant ne doit pas rendre l'autre impossible. Il va dans `exception`.
3. Mets à jour `plan-de-test.md` : les écrans de départ, les réussites. Si des clients ont déjà essayé la maquette, note la date et les tâches dont le chemin a changé. Elles sont à refaire, et les séances d'avant ne se comptent pas avec celles d'après.
4. Dis ce que tu n'as pas raccourci, et pourquoi.

## D'où vient cette méthode

1. Nielsen Norman Group, [« The 3-Click Rule for Navigation Is False »](https://www.nngroup.com/articles/3-click-rule/), 2019.
2. Nielsen Norman Group, [« Interaction Cost »](https://www.nngroup.com/articles/interaction-cost-definition/), 2013 : la somme des efforts, dans la tête et avec les doigts.
3. Nielsen Norman Group, [« Less Effort, More Completion: The EAS Framework for Simplifying Forms »](https://www.nngroup.com/articles/eas-framework-simplify-forms/), 2025 : éliminer d'abord, automatiser ensuite, simplifier ce qui reste. L'institut Baymard a compté en 2024 [11,3 champs en moyenne dans une commande en ligne](https://baymard.com/blog/checkout-flow-average-form-fields), là où la plupart des sites n'en ont besoin que de 8.
4. GOV.UK, [« Structuring forms »](https://www.gov.uk/service-manual/design/form-structure), 2016, revu en 2018, et [« Question pages »](https://design-system.service.gov.uk/patterns/question-pages/) : une question ne se pose que si l'on sait ce qu'on fera de la réponse.
5. WCAG 2.2, [critère 3.3.7, « Redundant Entry »](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html).
6. Nielsen Norman Group, [« Confirmation Dialogs Can Prevent User Errors (If Not Overused) »](https://www.nngroup.com/articles/confirmation-dialog/), 2018.
7. Nielsen Norman Group, [« Response Times: The 3 Important Limits »](https://www.nngroup.com/articles/response-times-3-important-limits/), 1993.
