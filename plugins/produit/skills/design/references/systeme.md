# Le système : une identité, des motifs, des mots

Un produit paraît soigné quand la même chose s'y présente et s'y fait partout de la même façon. Une personne seule n'y arrive pas de mémoire, d'une fonction à l'autre. Elle y arrive avec un fichier court, que les écrans, les spécifications et le code suivent.

**Garde-le petit.** Un grand design system ne se rembourse pas sur un premier produit [1]. Celui-ci tient en un fichier écrit à la main ; le script calcule, dessine et compare le reste.

| Fichier, dans `produit/design/` | Qui l'écrit | Ce qu'il contient |
|---|---|---|
| `systeme.yaml` | toi | les choix, et eux seuls |
| `design-system.md` | toi autour, le script pour les tableaux | ce que lisent le fondateur et celui qui code |
| `design-system.html` | le script | le système à regarder, avec les vrais composants de la maquette |
| `tokens.css` | le script | les couleurs, tailles et espaces que le code importera |
| `mesures.csv` | le script | ce que coûtait et coûte chaque geste |

## 1. Partir de ce qui existe

```bash
uv run <chemin du script> --inventaire
```

Il liste les boutons et leurs allures, les champs, les composants, les styles écrits à la main, et le coût de chaque chemin. Les écarts y sautent aux yeux [2] : deux mots pour un même geste, un bouton au milieu ici et en bas ailleurs.

## 2. Le format de systeme.yaml

```yaml
identite:
  caractere: "Un établi bien rangé : clair, direct, lisible à un mètre"
  signe: "le nombre de vélos à rendre ce soir, en très grand, en haut de l'atelier"
  adresse: tu                  # tu | vous
  accent: "#1f5fa8"            # la seule couleur à choisir : les autres s'en calculent
  raison: "le bleu des bacs à pièces, déjà sur l'enseigne"
  gris: froid                  # chaud | froid | neutre

gestes:                        # le nom de la commande ou de la vue, comme dans domaine.yaml
  VelosDuJour:
    mot: "à rendre ce soir"    # ce que dit l'écran, quand on ne fait que regarder
    fonction: F-02             # ou plusieurs : [F-02, F-03]
    chemin: [atelier]
    souvent: "8 par jour, supposé"
    clics: 0
  NoterVelo:
    mot: "Noter le vélo"       # ce que dit le bouton qui le fait
    fonction: F-01
    chemin: [atelier, noter, velo-note]        # du premier écran au résultat
    souvent: "6 par jour, d'après E-02"
    clics: 2                   # au plus
    champs:                    # l'id du champ, et pourquoi on ne peut pas s'en passer
      velo-nom: "c'est à lui qu'on reconnaît la réparation"
      velo-tel: "c'est là que partira le message (R-01)"
    motifs: [M-01, M-02]
  MarquerPret:
    mot: "Prêt"
    fonction: F-02
    chemin: [atelier, velo-pret]
    exception: [atelier, velo, velo-pret]      # facultatif : le cas rare, qui reste possible
    souvent: "6 par jour, d'après E-02"
    clics: 1
    motifs: [M-01, M-03]

motifs:
  M-01: {nom: "Défaire plutôt que confirmer", quand: "un geste qui peut se défaire", fait: "il se fait tout de suite ; un message le dit et propose « Annuler »", ecrans: [velo-note, velo-pret]}
  M-02: {nom: "Déjà rempli", quand: "une information connue, ou presque toujours la même", fait: "le champ est rempli d'avance et reste modifiable", ecrans: [noter]}
  M-03: {nom: "Agir depuis la ligne", quand: "un geste fréquent sur une chose de la liste", fait: "son bouton est sur la ligne ; la fiche garde le reste", ecrans: [atelier]}

mots:                          # les autres boutons, partout les mêmes
  Annuler: "défait le geste qu'on vient de faire"
  Prévenir: "ouvre le message au client, déjà écrit"
  Envoyer: "fait partir le message qu'on vient de relire"
```

- **`souvent`** commence par un nombre et `par jour`, `par semaine`, `par mois` ou `le premier jour`.
- **`champs`** reprend l'`id` du champ dans la maquette. Celui que le geste traverse sans le remplir, comme la recherche d'une liste où l'on vient ajouter, s'écrit `q: laissé vide` : il ne compte pas.
- **`composants`**, facultatif, déclare les tiens : `jauge: "la part déjà faite"`, pour les classes `jauge` et `jauge-…`. Leur style ne dépend pas de l'endroit où ils sont posés : `.jauge`, pas `.ligne .jauge`. Sinon le même composant change d'allure d'un écran à l'autre.
- Dans `identite`, facultatifs aussi :

| Clé | Valeurs | Pour |
|---|---|---|
| `contraste` | `normal`, `fort` | `fort` au soleil, ou pour des yeux fatigués |
| `densite` | `serree`, `normale`, `aeree` | `aeree` pour des gants ou des mains prises, `serree` pour de longues listes sur un ordinateur |
| `texte` | 16 à 20 | la taille du texte courant ; les autres suivent |
| `barre` | `claire`, `pleine` | `pleine` donne à la barre du haut la couleur de l'accent |
| `rayon` | 0 à 28 | des angles vifs aux angles ronds |
| `police`, `police_titre` | des polices déjà sur les téléphones, comme `Georgia, serif` | sans elles, celle du téléphone : lisible, et rien à télécharger |
| `couleurs` | `{ok: "#205f39"}` | imposer une couleur que le calcul ne donne pas |

## 3. L'identité

- **Le caractère** se dit avec une image du métier, pas avec « moderne, simple et intuitif » : personne ne choisirait le contraire.
- **Le signe** est la seule chose qu'on doit reconnaître de loin. Prends ce que la personne vient chercher : un nombre, un nom, un état. Il se voit sur le premier écran, une fois.
- **L'accent** vient du lieu ou du métier : une enseigne, un outil, une blouse. Pas d'une mode, ni de la page de départ, dont tous les projets héritent. Un rouge vif sur un bouton dit « danger » avant de dire ce qu'il fait. Le script refuse une couleur sur laquelle rien ne se lit, et propose la nuance la plus proche.
- **La raison** s'écrit, parce que le fondateur tranchera. Propose un accent, garde une seconde idée pour ton compte rendu.
- **Un état se dit avec un mot**, jamais par la couleur seule.

## 4. Les motifs

Un motif répond à une situation, un composant n'est qu'une pièce [3]. Trois à huit suffisent. N'écris que ceux qui servent au moins deux fois, ou qu'une fonction attend. Voici les plus utiles, à adapter :

| Motif | Quand | Ce qui se passe |
|---|---|---|
| Défaire plutôt que confirmer | un geste qui peut se défaire | il se fait tout de suite ; un message le dit et propose « Annuler » |
| Relire avant de partir | un message, un paiement, une suppression définitive | on voit exactement ce qui part ; le bouton nomme l'action |
| Déjà rempli | une information connue, ou presque toujours la même | le champ est rempli d'avance et reste modifiable |
| Agir depuis la ligne | un geste fréquent sur une chose de la liste | son bouton est sur la ligne ; la fiche garde le reste |
| Revenir à sa place | la fin d'un geste | on retrouve la liste, au même endroit, avec le message |
| Rien à montrer | une liste vide | l'écran dit pourquoi, et propose le premier geste |
| L'erreur à sa place | une information manque ou ne va pas | sous le champ, ce qu'il faut faire ; rien de tapé ne se perd |
| Le réseau manque | un envoi qui n'aboutit pas | la saisie est gardée, l'écran le dit, et l'envoi repart seul |

## 5. Les mots

- **Un geste, un verbe**, du bouton d'entrée au message : « Noter un vélo », « Noter le vélo », « Vélo noté ». « Ajouter », puis « Enregistrer », puis « Validé » font trois gestes dans la tête de celui qui lit.
- **Ceux du métier** : le mot vient du `langage` de `domaine.yaml`, qui dit aussi lesquels éviter.
- **`mots`** est une liste fermée. Un nouveau bouton reprend un mot d'ici avant d'en apporter un.
- **« Valider », « OK », « Continuer »** ne disent pas ce qui va se passer.

## 6. Dessiner avec le système

- **Un composant existant d'abord.** Ils sont dans `../../prototype/references/dessiner.md`, partie 7. N'en ajoute un que si aucun ne convient, avec son rôle dans `composants`.
- **Le même endroit** : un seul bouton plein par écran, toujours à la même place ; la même barre du bas partout ; deux fiches du même genre avec les mêmes boutons. Une aide, une icône ou un bouton qui se répète garde son nom et sa place [4].
- **Aucune valeur à la main.** Le style du projet n'emploie que les jetons : `var(--espace-1)` à `var(--espace-7)` ; `var(--texte-note)`, `-aide`, `--texte`, `-fort`, `-titre`, `-chiffre`, `-geant` ; `var(--rayon)` ; les couleurs par leur rôle. C'est ce qui permet de tout changer en une ligne.
- **Le bloc `:root` de la maquette appartient au script** : il le réécrit à chaque passage.

## 7. Accorder les spécifications

Elles décrivent les règles du métier, pas l'écran. Le script y ajoute une ligne « Interface » par geste, sous la présentation de la fonction : les clics et les champs à ne pas dépasser, et les motifs à suivre. À toi le reste :
- une règle qui n'existe qu'à cause d'un motif le cite : `D'après : M-01` ;
- deux fonctions qui traitent la même situation autrement suivent le même motif, sauf si une règle du métier les sépare ;
- les textes cités dans les exemples sont ceux de la maquette ;
- un écran renommé, ajouté ou retiré se corrige dans les `ecrans` de `domaine.yaml`.

**Ne change pas ce que dit une règle du métier.** Signale-la.

## 8. Le document

`design-system.md`, 500 mots au plus hors tableaux. N'y recopie pas le total du mois : il change à chaque geste ajouté, et le script le donne.

```markdown
# Design system · <nom du produit>

> <date> · <où l'on s'en sert, par qui, avec quoi en main>

## En deux phrases
<le caractère et le signe : ce qu'on doit ressentir et reconnaître>

## Ce qu'on a raccourci
<une ligne par geste changé : avant, après, comment>

## Ce qu'on a gardé
<les clics et les champs qui restent volontairement, et la règle ou la raison>

## Les formats
<dates, heures, montants, noms : un exemple de chaque, le même partout>

## À décider
<ce que le fondateur doit trancher : l'accent, un geste qui coûte cher à cause d'une règle>

## Le système
<!-- design : rempli par design.py -->
<!-- fin du design -->
```

## 9. Quand il change

- **Une couleur, une taille, un arrondi** : une ligne dans `systeme.yaml`, puis le script. Rien d'autre.
- **Une nouvelle fonction** : pars d'ici. Un mot, un motif ou un composant qui manque s'ajoute au fichier avant de se dessiner.
- **Une limite dépassée** : cherche d'abord à raccourcir. La relever est un choix, à écrire sous « Ce qu'on a gardé ».

Ce système ne contient ni thème sombre, ni animations, ni version pour un logiciel de dessin. Ajoute-les quand un client le demande.

## D'où vient cette méthode

1. Nielsen Norman Group, [« Design Systems 101 »](https://www.nngroup.com/articles/design-systems-101/).
2. Brad Frost, [« Interface Inventory »](https://bradfrost.com/blog/post/interface-inventory/), 2013 : rassembler tout ce qui existe avant d'unifier.
3. GOV.UK Design System : [les motifs](https://design-system.service.gov.uk/patterns/) d'un côté, [les composants](https://design-system.service.gov.uk/components/) de l'autre.
4. WCAG 2.2, critères [3.2.3, « Consistent Navigation »](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html), et [3.2.4, « Consistent Identification »](https://www.w3.org/WAI/WCAG22/Understanding/consistent-identification.html). Et Nielsen Norman Group, [« Maintain Consistency and Adhere to Standards »](https://www.nngroup.com/articles/consistency-and-standards/), 2021.

Les nuances se calculent dans l'espace [Oklab](https://bottosson.github.io/posts/oklab/) de Björn Ottosson, où une même clarté se voit pareil d'une teinte à l'autre. Les contrastes suivent les WCAG 2.2 : 4,5 pour un texte, [3 pour le bord d'un champ](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html), et [jamais la couleur seule](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
