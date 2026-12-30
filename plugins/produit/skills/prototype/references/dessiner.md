# Dessiner la maquette

Une maquette sert à apprendre avant de construire. Elle répond bien à deux questions : la personne arrive-t-elle au bout sans aide, et reconnaît-elle son problème ? Elle ne dit pas si elle s'en servira tous les jours. Seul un engagement s'en approche.

L'exemple suivi ici est fictif : un outil pour des ateliers de réparation de vélos.

## 1. Les tâches avant les écrans

Écris d'abord deux ou trois tâches : ce que la personne devra faire pendant l'essai. Elles disent quels écrans existent, et quelles données s'y trouvent.

- **Une situation, pas une consigne.** « Mme Peeters vous laisse son vélo bleu. Elle passe le reprendre ce soir. » La personne sait quoi obtenir, pas où appuyer [1].
- **Sans souffler les mots de l'écran.** Si le bouton s'appelle « Noter un vélo », la tâche ne dit ni « notez » ni « ajoutez un vélo ».
- **Avec des données présentes.** Mme Peeters et son vélo bleu existent dans la maquette, au bon endroit.
- **La plus importante d'abord** : l'étape qui fait le plus mal aujourd'hui, celle où le produit promet d'être meilleur.

## 2. La liste des écrans

Six à douze écrans suffisent : personne n'en verra davantage en un quart d'heure.

- **Suis le parcours.** Une étape tient souvent en un ou deux écrans. Celle qui se passe sur papier ou de vive voix n'en a pas : inscris-la dans `data-hors-ecran`.
- **L'autre personne a son écran** : le message que reçoit le client, tel qu'il le recevra. C'est souvent lui qui décide si le service paraît sérieux. Un message dit de qui il vient, avec le nom que cette personne connaît.
- **Le premier jour** : ce qu'on voit quand rien n'est encore noté, et quoi faire en premier.
- **Une erreur au moins**, la plus probable, avec de quoi s'en sortir.
- **Ce qui ne s'y trouve pas** : la connexion, les réglages, et les fonctions qui attendent. Une fonction montrée est une fonction dont on te parlera, au lieu du reste. Si le fondateur veut en montrer une exprès, place-la après les tâches, sur un écran à part.
- **Un seul écran « Pas encore dessiné »**, avec un lien de retour, pour les gestes plausibles que la maquette ne couvre pas. Pendant l'essai, il sert à demander : « Que pensiez-vous trouver ici ? » Dans une liste, seules les lignes utiles aux tâches mènent à leur vraie fiche. Les autres vont là.

## 3. Un écran à la fois

Avant de passer au suivant, réponds à la place de quelqu'un qui le découvre [2] :
1. Cherche-t-il à faire ce que l'écran propose ?
2. Voit-il que c'est possible ?
3. Reconnaît-il le bouton qui y mène ?
4. Une fois l'action faite, voit-il qu'elle a marché ?

Un « non » se corrige tout de suite. En pratique :
- **Une chose à faire par écran**, avec un seul bouton plein. Le reste est secondaire, ou ailleurs.
- **Ce qu'on vient chercher est en haut**, en gros : « 3 à rendre ce soir » avant la liste des onze vélos.
- **Le moins de saisie et de clics possible.** Choisis à sa place ce qui est presque toujours vrai, et laisse corriger. Chaque champ doit servir à une étape du parcours. Un geste fréquent se fait depuis la ligne, et se défait au lieu de se confirmer. Les questions qui coupent un champ ou un écran sont dans `../../design/references/raccourcir.md`, partie 3.
- **Deux fiches du même genre ont les mêmes boutons, au même endroit.** Si le bouton plein change selon la tâche, la maquette souffle la réponse, et l'essai ne prouve plus rien.
- **Une action a une réponse visible** : l'écran d'après dit ce qui vient de se passer.
- **Une erreur se rattrape** : un geste fait par mégarde s'annule depuis cette réponse, et ce qui engage quelqu'un d'autre se relit avant de partir.
- **La suite existe** : après la première ligne cochée, la deuxième se coche aussi.

## 4. Les mots

- **Sa langue.** Celle dans laquelle il travaille, d'après les entretiens. Si ce n'est pas le français, fais-la relire par quelqu'un qui la parle avant de la montrer, et dis au fondateur ce que disent les écrans. Un message reçu par quelqu'un d'autre peut être dans une autre langue : `lang="ar" dir="rtl"` sur son bloc suffit pour l'arabe.
- **Ses mots**, pris dans les entretiens : « vélos à rendre », pas « ordres de réparation ».
- **Un bouton dit ce qui va se passer** : « Prévenir la cliente », pas « Valider ». Le même mot revient dans le titre et dans la confirmation.
- **Une erreur dit quoi faire** : « Ajoute un numéro : c'est là que partira le message. »
- **Vouvoiement ou tutoiement** : comme ces gens se parlent entre professionnels, et partout pareil.

## 5. Les données

Une maquette crédible fait oublier que c'en est une. Des données bâclées font parler d'elles.

- **Tout est inventé, rien n'est absurde** : des noms du pays, des prix du marché, une quantité réaliste. Au-delà d'une dizaine de lignes, écris combien il en reste.
- **Personne de réel.** Ni un client interrogé, ni une entreprise de la ville : la prochaine personne à qui tu la montres les connaît peut-être. Masque une partie des numéros de téléphone : « 0470 •• •• 56 ».
- **Rien de sensible à taper** : carte, mot de passe, pièce d'identité, santé. Ces champs sont déjà remplis, en `readonly`, pour que personne n'y mette les siens.
- **Mets le cas qui dérange** : le nom trop long, le client qui a payé la moitié, les deux frères. C'est là que les écrans cassent.
- **Tout concorde** d'un écran à l'autre : si l'accueil annonce trois vélos, la liste en montre trois, et le total est juste.

## 6. L'aspect

Vise propre et sobre. Trop brouillon, on n'y croit pas ; trop fini, on commente les couleurs et on n'ose plus critiquer [3].

- **Règle la charte** en haut du fichier : `--accent`, `--accent-texte` (le même, plus foncé s'il se lit mal) et `--accent-doux` (le même, très clair). Pars de l'endroit où l'on s'en sert (un atelier mal éclairé, une porte d'école à midi) et de ce que ces gens ont déjà sous les yeux, pas d'une mode. Dès que `produit/design/systeme.yaml` existe, n'y touche plus : `design.py` calcule et pose toutes les couleurs.
- **Une seule couleur vive**, pour agir et montrer ce qui est choisi. Un état se dit toujours avec un mot, jamais par la couleur seule.
- **Des listes et des lignes** plutôt que des cartes dans des cartes.
- **À éviter**, parce que cela sent le modèle tout fait : dégradés violets, émojis en guise d'icônes, étiquettes en capitales, chiffres décoratifs, slogans. Un émoji a sa place dans un message, si ces gens en mettent.
- **Des tailles pour un pouce et des yeux fatigués** : boutons de 44 px, texte de 16 px. Les composants les respectent déjà.

## 7. La mécanique

`maquette.py --nouvelle` crée `produit/maquette/maquette.html`. Les écrans vont dans `<main>`, dans l'ordre du parcours. Le style propre au projet va dans le dernier bloc `<style>`, et une soixantaine de lignes suffit. Il ne puise que dans les valeurs de la charte (`var(--espace-3)`, `var(--texte-aide)`, `var(--accent-doux)`), pour qu'un changement de charte se voie partout.

Tout geste est un **lien vers l'écran d'après** : pas de `<form>`, pas de `<button>`, pas d'adresse extérieure, d'image ni de police à télécharger. La maquette marche ainsi sans connexion et sur un vieux téléphone.

| Attribut | Où | Rôle |
|---|---|---|
| `class="ecran"`, `id`, `data-titre` | chaque écran | obligatoires ; l'`id` est en minuscules, sans accent |
| `data-etapes="P-1 P-2"`, `data-fonctions="F-01"` | un écran | ce qu'il montre, avec les identifiants de `fonctions.yaml` |
| `data-depart` | un seul écran | celui qui s'ouvre en premier |
| `data-tache="T-3"` | un écran | une tâche commence là, sans lien qui y mène ; on l'ouvre en ajoutant `#son-id` à l'adresse |
| `data-fin` | un écran | l'histoire s'y arrête |
| `data-qui="le client"` | un écran | quelqu'un d'autre que l'utilisateur principal le voit |
| `data-appareil="ordinateur"` | un écran | s'affiche et se mesure à la largeur d'un ordinateur |
| `data-hors-ecran="P-4"` | `<main>` | étapes sans écran |
| `data-garde="velo"`, `data-montre="velo"` | un champ, un texte | ce qu'on tape réapparaît plus loin |

### Les composants

Un écran type. `.barre`, `.contenu` et `.action-bas` se suivent ; le bouton reste visible en bas même si la page défile.

```html
<section class="ecran" id="atelier" data-titre="Les vélos à l'atelier" data-etapes="P-2" data-fonctions="F-02" data-depart>
  <header class="barre"><h1>À l'atelier</h1></header>
  <div class="contenu">
    <div class="bilan"><p><strong>11</strong> vélos chez nous</p><p><strong>3</strong> à rendre ce soir</p></div>
    <ul class="liste">
      <li><a class="ligne" href="#velo"><span class="texte"><strong>Gazelle bleu, Mme Peeters</strong><small>Freins et chaîne</small></span><span class="badge alerte">Ce soir</span></a></li>
      <li><a class="ligne" href="#pas-encore"><span class="texte"><strong>VTT noir, Hanne</strong><small>Pièce commandée</small></span><span class="valeur">Vendredi</span></a></li>
    </ul>
  </div>
  <div class="action-bas"><a class="bouton" href="#noter"><svg class="icone" aria-hidden="true"><use href="#i-plus"/></svg>Noter un vélo</a></div>
</section>
```

Le nombre qu'on vient chercher, seul et en très grand, puis une ligne qui porte son geste (la ligne ouvre la fiche, le bouton agit tout de suite) :

```html
<p class="chiffre"><strong>3</strong> vélos à rendre ce soir</p>
<li class="ligne"><a class="texte" href="#velo"><strong>Gazelle bleu, Mme Peeters</strong><small>Freins et chaîne</small></a><a class="bouton petit secondaire" href="#velo-pret">Prêt</a></li>
```

Retour, champ, choix, erreur :

```html
<header class="barre"><a class="retour" href="#atelier" aria-label="Retour"><svg class="icone" aria-hidden="true"><use href="#i-retour"/></svg></a><h1>Noter un vélo</h1></header>
<p class="champ"><label for="velo-nom">Quel vélo ?</label><input id="velo-nom" data-garde="velo"><span class="aide">La marque et la couleur suffisent</span></p>
<p class="champ"><label for="tel">Téléphone</label><input id="tel" type="tel" aria-invalid="true"><span class="erreur">Ajoute un numéro : c'est là que partira le message.</span></p>
<fieldset class="choix"><legend>À rendre</legend>
  <label><input type="radio" name="rendre" checked> Ce soir</label>
  <label><input type="radio" name="rendre"> Demain</label>
</fieldset>
```

Réponse, ligne à cocher, écran vide, message reçu :

```html
<p class="message ok"><svg class="icone" aria-hidden="true"><use href="#i-coche"/></svg><span>Vélo noté, à rendre ce soir.</span><a href="#atelier">Annuler</a></p>
<a class="ligne" href="#rendu"><span class="case"></span><span class="texte"><strong>Gazelle bleu</strong><small>Toucher quand il repart</small></span></a>
<div class="vide"><h2>Aucun vélo pour l'instant</h2><p>Note ceux qui sont déjà là.</p><a class="bouton" href="#noter">Noter le premier</a></div>
<div class="fil"><time>Aujourd'hui, 16 h 12</time><p class="bulle">Bonjour, votre vélo est prêt.</p><p class="bulle moi">Merci, je passe à 18 h !</p></div>
```

L'écran de repli, à garder pour la question qu'il permet de poser :

```html
<section class="ecran" id="pas-encore" data-titre="Pas encore dessiné">
  <div class="vide"><h2>Pas encore dessiné</h2><p>Que pensiez-vous trouver ici ?</p><a class="bouton secondaire" href="#atelier">Revenir</a></div>
</section>
```

- **Boutons** : `bouton`, puis `secondaire`, `discret`, `danger` ou `petit`. Un bouton qui attend porte `aria-busy="true"`, un bouton qu'on ne peut pas encore toucher `aria-disabled="true"`.
- **États** : `badge` et `message`, avec `ok`, `attente` ou `alerte` ; `case`, avec `cochee` et l'icône `i-coche` dedans.
- **Navigation** : `onglets`, une barre du bas de deux à quatre liens, avec `aria-current="page"` sur celui où l'on est.
- **Messages** : une `bulle` peut être un lien, dont l'adresse se souligne : `<a class="bulle" href="#page">Bonjour… <u>atelier.example/k3</u></a>`. Pour un courriel, `courriel` avec un `<dl>` pour l'expéditeur et l'objet.
- **Ordinateur** : `page` contient un `menu` et un `contenu` ; `tableau` met en forme un `<table>`, avec `nombre` sur les colonnes chiffrées.
- **Icônes** : `i-retour`, `i-fermer`, `i-plus`, `i-coche`, `i-recherche`, `i-alerte`, `i-message`, `i-telephone`, `i-calendrier`, `i-horloge`, `i-personne`, `i-crayon`, `i-document`, `i-menu`. Une icône seule a besoin d'un `aria-label` sur son lien.

La maquette se jette. Le vrai produit se code à part : son HTML n'a été écrit ni pour la sécurité ni pour durer [4].

## D'où vient cette méthode

1. Nielsen Norman Group, [« Turn User Goals into Task Scenarios for Usability Testing »](https://www.nngroup.com/articles/task-scenarios-usability-testing/), 2014.
2. Nielsen Norman Group, [« Evaluate Interface Learnability with Cognitive Walkthroughs »](https://www.nngroup.com/articles/cognitive-walkthroughs/), 2022 : quatre questions à chaque étape.
3. Nielsen Norman Group, [« UX Prototypes: Low Fidelity vs. High Fidelity »](https://www.nngroup.com/articles/ux-prototype-hi-lo-fidelity/), 2016 : une maquette fidèle donne des gestes plus réalistes, une maquette sommaire libère la critique.
4. GOV.UK, [« Making prototypes »](https://www.gov.uk/service-manual/design/making-prototypes), 2016 : ne pas recopier le code d'une maquette en production.

Les tailles et les contrastes vérifiés par le script suivent les WCAG 2.2 : [4,5 pour 1 sur un texte courant](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), et [44 px pour une cible](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), le seuil renforcé, là où 24 px est le minimum.
