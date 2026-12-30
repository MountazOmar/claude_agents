---
name: design
description: Simplifie l'usage d'un produit SaaS de la base agent-team et lui donne une seule identité, avec moins de clics, des formulaires plus courts, des gestes fluides, et un design system que la maquette, les spécifications et le code suivent. Utilise ce skill dès que l'utilisateur parle de design system, de design language, de charte graphique, d'identité visuelle, de couleurs, de tokens, de composants ou d'UI kit, trouve qu'il y a trop de clics, d'étapes ou de champs, veut raccourcir un formulaire, fluidifier un parcours, simplifier l'UX, rendre ses écrans cohérents (« ça fait pas pareil d'une page à l'autre »), ou changer la couleur, la police ou le style du produit. Utilise-le même pour une seule couleur ou un seul formulaire, avant de toucher toi-même à la maquette, car il compte ce que coûte chaque geste avant et après, et reporte le changement partout. Il part de la maquette de /produit:prototype. Pas pour dessiner les premiers écrans, ni pour coder l'application.
argument-hint: "[rien pour tout le produit, un geste à raccourcir, ou une couleur à changer]"
---

# Design

Chaque clic, chaque champ et chaque mot qui change d'un écran à l'autre se paie plusieurs fois par jour, par des gens pressés. Ce skill les compte, retire ceux qui ne servent à rien, puis écrit dans un seul fichier ce que tout le produit partage. L'agent designer dessine. Un script compte et compare. Toi, tu cadres, tu vérifies, et tu rends compte.

Les chemins ci-dessous partent du dossier de ce skill :
- raccourcir un geste : `references/raccourcir.md` ;
- l'identité, les motifs, les mots, et le format du fichier : `references/systeme.md` ;
- le compte et le contrôle : `scripts/design.py`.

Deux situations :
- un parcours à raccourcir, des écrans à unifier, ou pas encore de `produit/design/systeme.yaml` : suis les étapes 1 à 5 ;
- une valeur à changer dans un système qui existe (couleur, arrondi, taille, police, un mot) : « Changer une valeur ».

## 1. Cadrer

Lis `projet.yaml`, `produit/fonctions.yaml` et, s'ils existent, `produit/design/design-system.md`, `produit/maquette/resultats.md` et `produit/decisions.md`.

- **Sans `produit/maquette/maquette.html`**, arrête-toi et propose `/produit:prototype` : un clic se compte sur un écran, et une couleur se juge dessus.
- **Ne pose pas de question pour commencer.** L'accent se change ensuite en une ligne. Si le fondateur a déjà un logo, une couleur ou un site, transmets-les.

## 2. Lancer le designer

Lance l'agent `produit:designer`. Donne-lui :
- le dossier du projet et la date du jour ;
- la demande du fondateur, mot pour mot, et ce qu'elle couvre : tout le produit, un geste, ou des écrans précis ;
- qui s'en sert, où, et avec quoi en main ;
- ce qui est déjà décidé.

Il connaît sa méthode : ne la lui recopie pas, et ne lui souffle pas la solution.

**Pour un seul geste ou un seul écran**, tu peux le faire toi-même en suivant les deux méthodes : c'est plus rapide. Fais de même, et dis-le, si l'agent n'existe pas dans la session ou échoue.

## 3. Vérifier son travail

```bash
uv run <dossier de ce skill>/scripts/design.py --simulation
```

- **Rien à corriger**, sinon corrige.
- **Les règles n'ont pas bougé.** Si le projet est dans git, regarde le diff de `produit/specifications/` et de `produit/domaine.yaml`. Tu n'y trouves que des lignes « Interface », des origines `M-…`, des textes d'écran et des `ecrans`. Si le modèle existe, relance aussi `uv run <dossier de ce skill>/../specifications/scripts/specifications.py` : il remet `domaine.md` à jour.
- **Ce qui est parti n'a manqué à personne.** Pour chaque champ retiré, cherche qui s'en servait : une règle, une donnée de l'agrégat, un autre écran.
- **Les images.** Ouvre celles des écrans changés, dans `produit/maquette/captures/`. Une identité se voit : deux écrans côte à côte doivent sembler du même produit.

## 4. Faire relire

Si le chemin d'une tâche a changé, ou si un formulaire a été refait, lance l'agent `produit:relecteur-ecrans` sur ces écrans seulement. Il sert de contrepoids, surtout quand tu as dessiné toi-même : quand on retire des écrans, on retire parfois ce qui aidait à comprendre. Donne-lui la maquette, ses images, qui s'en sert, et les tâches.

Vérifie chaque remarque sur l'image, corrige ce qui bloque et ce qui gêne, puis relance les deux scripts. Un clic remis pour lever un doute est un bon clic : relève la limite, et dis-le dans `design-system.md`. Un seul tour suffit.

## 5. Rendre compte

En 200 mots environ, en le tutoyant même si son produit vouvoie ses clients. Commence par ce qu'il doit ouvrir : `produit/design/design-system.html`, puis la maquette. Ensuite :
- **ce que ça change** : la phrase du script sur un mois, puis les deux ou trois gestes qui ont le plus raccourci, avant et après ;
- **l'identité**, en une phrase : l'accent, d'où il vient, et l'autre couleur possible. C'est son choix, et il se change en une ligne ;
- **ce qui a été unifié** : les mots, les boutons, les places ;
- **ce qui coûte encore**, à cause de quelle règle, et ce qu'il gagnerait à la changer ;
- **les tâches à refaire** avec des clients, si la maquette avait déjà été essayée ;
- ce que tu n'as pas pu vérifier.

Précise que les fréquences « supposées » décident de l'ordre : une vraie, prise dans un entretien, peut le changer. La suite : `/produit:specifications` si les fonctions ne sont pas encore décrites, sinon le code, qui importera `produit/design/tokens.css`.

## Changer une valeur

1. Modifie la ligne dans `produit/design/systeme.yaml`. Pour un mot, corrige aussi les boutons de la maquette et les textes cités dans les spécifications.
2. Lance `uv run <dossier de ce skill>/scripts/design.py`. S'il refuse une couleur, prends la nuance qu'il propose et dis pourquoi : rien ne se lisait sur l'autre.
3. Lance `uv run <dossier de ce skill>/../prototype/scripts/maquette.py`, et regarde les images.
4. Corrige la raison de l'accent dans `systeme.yaml` et `design-system.md` : l'ancienne ne vaut plus.
5. Réponds en 80 mots : ce qui a changé, où le voir, et ce que le script a signalé d'autre.

Quand le fondateur a tranché sur l'identité, consigne sa décision dans `produit/decisions.md`, la plus récente en haut.
