# Design system · Panier Juste

> 2026-12-30 · Au champ le mercredi soir, au point de retrait le samedi, debout et interrompu · Maraîchers (et parfois leur salarié), sur téléphone ; leurs abonnés, par un lien reçu par SMS

## En deux phrases
L'ardoise du hangar : le compte écrit en grand, lisible bras tendu et en plein soleil. Ce qu'on reconnaît : le nombre de paniers en très grand, et le seul bouton plein juste dessous.

## Ce qu'on a raccourci
- **Noter une absence** : de 3 clics à 2. Toucher le nom suffit ; le panier visé est écrit sur la ligne avant qu'on touche. L'écran de choix de date ne sert plus qu'au cas rare.
- **Prévenir** : de 3 clics à 2. L'écran « SMS tout prêt » montrait le même texte que les SMS du téléphone, où on le relit de toute façon.

Le reste était déjà à 2 clics ou moins. Sur un mois, le total bouge peu (449 à 429) : cocher un retrait, le geste le plus fréquent, coûtait déjà un seul toucher.

## Ce qu'on a gardé
- **La recherche par nom** : 85 abonnés ne tiennent pas sur un écran.
- **« Changer la date »** coûte 4 clics au lieu de 3 : le cas courant gagne un clic, le cas rare en perd un.
- **Les deux clics de l'abonné** : ouvrir le lien ne doit rien enregistrer tout seul.
- **La relecture du SMS** avant envoi (M-05).
- **Les règles métier** sont inchangées. R-06 telle que décrite (sans réseau, rien n'est coché) oblige à retoucher quand le réseau manque.

## Les formats
| Quoi | Exemple |
|---|---|
| Date en titre | Mercredi 6 janvier |
| Date dans une ligne ou un message | demain, jeudi 7 · samedi 9 |
| Heure | mercredi à 8 h 10 |
| Quantité | 43 paniers · 1 panier |
| Qui a donné l'absence | A prévenu par le lien, lundi · Noté par la ferme, lundi |
| Message après un geste | « Noté : … », « Retiré : … », « SMS préparé pour … » |
| Liste des absents | Absents prévus : 5 |

## À décider
1. **L'accent** : bleu ardoise `#2b4866` (ma proposition, E-01 note ses absences sur une ardoise). Seconde idée : vert poireau `#245a4c`, la couleur déjà vue aux essais.
2. **« Prévenir »** : sur l'écran des retraits, il est sous la liste « Pas encore venus » et non sous le nombre, pour que les lignes ne bougent pas davantage sous le doigt. À observer à l'essai.

## Le système
<!-- design : rempli par design.py -->
### Les gestes

| Geste | Fonction | Chemin | Clics | Champs à remplir | Au départ | Souvent | Motifs |
|---|---|---|---|---|---|---|---|
| « Toucher quand le panier part » (`CocherRetrait`) | F-04 | #retrait → #retrait-coche | 1 | aucun | — | 85 par semaine, d'après E-02 | M-01, M-03 |
| « Pas de panier cette semaine » (`PageAbonne`) | F-02 | #sms-abonne → #ma-semaine → #cest-note | 2 | aucun | — | 5 par semaine, supposé | M-01, M-04 |
| « Noter une absence » (`SauterPanier`) | F-02, F-03 | #semaine → #noter → #semaine-notee | 2 | q : c'est par son nom qu'on retrouve un abonné parmi 85 | 3 clics, 1 champ | 3 par semaine, supposé | M-01, M-02, M-03 |
| « Prévenir » (`SmsDOubli`) | F-05 | #retrait-coche → #sms-ouvert → #retrait-ecrit | 2 | aucun | 3 clics | 2 par semaine, d'après E-03 | M-05 |
| « Annuler » (`DecocherRetrait`) | F-04 | #retrait-coche → #retrait | 1 | aucun | — | 2 par semaine, supposé | M-01 |
| « Annuler » (`RetablirPanier`) | F-02, F-03 | #semaine-notee → #semaine | 1 | aucun | — | 1 par mois, supposé | M-01 |
| « préparez » (`APreparer`) | F-01, F-03 | #semaine | 0 | aucun | — | 2 par semaine, supposé d'après E-02 | M-04 |
| « retirés » (`Retraits`) | F-04 | #retrait | 0 | aucun | — | 2 par semaine, supposé d'après E-02 | M-04 |

Sur un mois de 20 jours : 429 clics et 12 champs à remplir, au lieu de 449 et 12 au départ.

### Les cas plus rares

| Geste | Chemin | Ce qu'il demande |
|---|---|---|
| « Noter une absence » | #semaine → #noter → #semaine-notee → #absence → #semaine-notee-14 | 4 clics, 1 champ |

### Les motifs

| Motif | Quand | Ce qui se passe, partout pareil | Où le voir | Règles qui le citent |
|---|---|---|---|---|
| M-01 · Défaire plutôt que confirmer | un geste qui peut se défaire | il se fait au toucher ; un message en haut dit ce qui s'est passé, avec le nom ou la date, et propose « Annuler » | #semaine-notee, #semaine-notee-14, #retrait-coche, #cest-note | — |
| M-02 · La date déjà choisie | une absence se note pour le prochain panier | le panier visé est écrit sur la ligne avant qu'on la touche ; « Changer la date » le change ensuite | #noter, #semaine-notee, #absence | — |
| M-03 · Agir depuis la ligne | un geste sur un abonné ou une date d'une liste | toute la ligne se touche, et montre ce qu'elle fait : une case ou un bouton, pas un chevron | #noter, #absence, #retrait | — |
| M-04 · Le signe d'abord, l'action dessous | un écran qu'on ouvre pour savoir | une ligne dit de quoi il s'agit, puis le nombre (ou la date) très grand, une ligne de détail, et le bouton plein juste dessous ; apparu après un geste dans une liste, il va sous la liste, pour ne pas déplacer les lignes | #semaine, #semaine-notee, #semaine-notee-14, #retrait, #retrait-coche et 1 autres | — |
| M-05 · Relire avant de partir | un message part chez quelqu'un | on le voit tel qu'il partira, dans les SMS du téléphone, et c'est la personne qui l'envoie | #sms-ouvert | — |

### Par fonction

Ce que le code de chaque fonction reprend d'ici.

| Fonction | Gestes | Écrans | Composants | Motifs |
|---|---|---|---|---|
| F-01 · Voir combien de paniers préparer, et qui saute cette semaine | « préparez » | #semaine, #semaine-notee, #semaine-notee-14 | liste, ligne, message, bouton, onglets, grand | M-04 |
| F-02 · Dire « pas cette semaine » depuis un lien reçu par SMS, sans rien installer | « Noter une absence », « Annuler », « Pas de panier cette semaine » | #semaine, #noter, #semaine-notee, #sms-abonne, #ma-semaine, #cest-note | liste, ligne, message, champ, bouton, onglets, fil, bulle, grand | M-01, M-02, M-03, M-04 |
| F-03 · Noter soi-même une absence dite au marché | « préparez », « Noter une absence », « Annuler » | #semaine, #noter, #absence, #semaine-notee, #semaine-notee-14 | liste, ligne, message, champ, bouton, onglets, grand | M-01, M-02, M-03, M-04 |
| F-04 · Cocher un panier retiré, sur un téléphone | « retirés », « Toucher quand le panier part », « Annuler » | #retrait, #retrait-coche, #retrait-ecrit | liste, ligne, case, message, bouton, onglets, grand | M-01, M-03, M-04 |
| F-05 · Prévenir celui qui a oublié son panier | « Prévenir » | #retrait-ecrit, #sms-ouvert | liste, ligne, case, message, bouton, onglets, fil, bulle, grand | M-05 |

### Les mots

Un bouton commence toujours par l'un d'eux.

| Sur un bouton | Ce qu'il fait |
|---|---|
| « Noter une absence » | `SauterPanier` |
| « Annuler » | `RetablirPanier` ; `DecocherRetrait` |
| « Pas de panier cette semaine » | `PageAbonne` |
| « Prévenir » | `SmsDOubli` |
| « Changer la date » | change le panier visé par l'absence qu'on vient de noter |
| « Envoyer » | fait partir le message qu'on vient de relire, dans les SMS du téléphone |
| « Revenir sans envoyer » | quitte les SMS sans rien envoyer |
| « Revenir » | retourne à la liste |

### Les composants

| Composant | À quoi il sert | Écrans |
|---|---|---|
| `barre` | le titre de l'écran, et le retour | 12 |
| `contenu` | ce que l'écran montre, une chose sous l'autre | 10 |
| `liste` | des choses du même genre | 8 |
| `ligne` | une chose de la liste ; elle s'ouvre, se coche, ou porte son geste | 8 |
| `case` | ce qui se fait d'un seul clic, et se défait de même | 3 |
| `message` | ce qui vient de se passer, et comment le défaire | 5 |
| `champ` | une information à taper | 1 |
| `bouton` | ce que l'écran propose de faire | 9 |
| `action-bas` | la place du bouton principal, sous le pouce | 1 |
| `onglets` | les rubriques du produit, partout les mêmes | 6 |
| `vide` | rien à montrer : pourquoi, et quoi faire | 1 |
| `fil` | une conversation | 2 |
| `bulle` | un message reçu ou envoyé | 2 |
| `grand` (ajouté) | le signe : une ligne avant, le nombre très grand, une ligne après | 7 |

### Les jetons

Dans [tokens.css](tokens.css), que le code importera.

| Couleur | Valeur | Pour | Contraste |
|---|---|---|---|
| `--fond` | `#ffffff` | derrière tout | — |
| `--surface` | `#ffffff` | listes, champs, barres | — |
| `--encre` | `#1c1c1c` | le texte | 17 sur fond |
| `--encre-douce` | `#505050` | les précisions | 8 sur fond |
| `--trait` | `#c6c6c6` | ce qui sépare | — |
| `--trait-champ` | `#6f6f6f` | le bord des champs | 5 sur surface |
| `--accent` | `#2b4866` | le bouton principal | 9,4 sur surface |
| `--sur-accent` | `#ffffff` | ce qu'on lit dessus | 9,4 sur accent |
| `--accent-texte` | `#2b4866` | liens, et ce qui est choisi | 9,4 sur fond |
| `--accent-doux` | `#e6f0fb` | fond de ce qui est choisi | — |
| `--alerte` | `#882a1b` | en retard, refusé, supprimer | 7,5 sur alerte-douce |
| `--alerte-douce` | `#fee9e5` | fond d'une alerte | — |
| `--attente` | `#654502` | pas encore, à surveiller | 7,5 sur attente-douce |
| `--attente-douce` | `#fbecd7` | fond d'une attente | — |
| `--ok` | `#13572a` | fait, payé, prêt | 7,5 sur ok-doux |
| `--ok-doux` | `#e0f5e3` | fond de ce qui est fait | — |
| `--barre-fond` | `#ffffff` | la barre du haut | — |
| `--barre-encre` | `#1c1c1c` | ce qu'on lit dessus | 17 sur barre-fond |
| `--barre-trait` | `#c6c6c6` | son bord | — |

Textes : 14px, 15px, 17px, 19px, 23px, 32px, 55px. Espaces : 4px, 8px, 12px, 16px, 24px, 32px, 48px. Arrondi : 10px. Un bouton fait 56px de haut, une ligne 72px.

<!-- fin du design -->
