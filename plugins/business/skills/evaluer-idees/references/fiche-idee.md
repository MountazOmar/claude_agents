# Fiche d'une idée

Une fiche réunit sur une page les faits qui permettent de comparer une idée aux autres. Ce n'est pas une étude de marché : elle dit vite si l'idée mérite qu'on y passe des semaines.

**Tes limites** : huit recherches, huit pages lues et six sources au plus, puis 600 mots hors tableaux. Le fondateur fait établir plusieurs fiches à la fois, et la plupart des idées seront écartées. Cherche donc d'abord ce qui peut tuer celle-ci, puis les prix, puis le nombre de clients. Quand la limite est atteinte, écris avec ce que tu as : ce qui manque va dans « Ce que je n'ai pas trouvé ».

**Si l'idée vient d'une carte des opportunités**, on te donne sa demande et son offre. Pars de leurs faits, en citant leurs sources par leur identifiant, sans refaire ces recherches ni redéfinir ces sources. Cherche seulement ce qui leur manque : ce qui tuerait l'idée, le prix d'un produit qui rend le même service, la taille du segment à contacter, le contenu de la première version. Quatre recherches et cinq pages suffisent alors.

## Ce qu'il faut trouver

1. **Le problème.** Une preuve que ces clients s'en plaignent, le contournent ou y perdent du temps : avis sur un logiciel du métier, discussion entre professionnels, offre d'emploi ou mission qui décrit la tâche, texte qui l'impose. Dis à quelle fréquence il revient.
2. **Ce qu'ils paient aujourd'hui.** Deux ou trois produits ou services comparables, avec leur prix lu sur la page de l'éditeur. Ramène chaque prix à un client et à un mois. Si le produit fait bien plus que l'offre envisagée, dis-le : son prix est un plafond, pas une référence. Si aucun prix n'est public, dis-le aussi.
3. **Combien ils sont**, dans la zone et le segment que le fondateur peut contacter, d'après une source officielle ou un annuaire professionnel.
4. **Où les joindre** : annuaire, fédération, salon, communauté, magasin d'applications. Précise les heures, si elles comptent.
5. **Ce qui peut bloquer** : agrément, certification, données sensibles, accès fermé à un autre logiciel, règle de la profession. Cite le texte officiel, avec « À faire valider par un professionnel ».
6. **Ce qui tuerait l'idée.** Cherche-le vraiment : un produit gratuit déjà adopté, un éditeur qui vient d'ajouter la fonction, un client qui n'achète jamais seul. Une fiche qui n'a trouvé que des raisons d'y croire a mal cherché.

Tu rapportes des faits. Tu ne notes pas l'idée et tu ne la recommandes pas : la session qui t'a lancé compare toutes les fiches, ce que tu ne peux pas faire avec une seule.

## Format

````markdown
# <Nom de l'idée>

> Fiche du AAAA-MM-JJ · <client visé, zone>

## En bref
Trois phrases : qui a le problème, ce qu'il paie aujourd'hui, ce qui tuerait l'idée.

## Le problème
## Ce qu'ils paient aujourd'hui
| Produit ou service | Pour qui | Prix publié | Par client et par mois |
|---|---|---|---|

## Combien ils sont, et où les joindre
## La première version
Le minimum pour qu'un client s'en serve et paie, en cinq puces au plus.

## Ce qui peut bloquer
## Ce qui tuerait l'idée
La raison la plus probable d'un échec, et comment la vérifier vite.

## Chiffres
```yaml
prix_mensuel: {valeur: 35, statut: estimé, source: "entre les prix publics [S-102] et [S-103]"}
taille_segment_depart: {valeur: 1800, statut: sourcé, source: "[S-101]"}
```

## Ce que je n'ai pas trouvé
## Sources
| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
````

Chaque fait cite sa source entre crochets, par exemple [S-102]. Un chiffre est `sourcé` s'il est écrit tel quel dans la source, et `estimé` si tu l'as déduit : dans ce cas, montre comment. Les identifiants restent dans la plage attribuée. La colonne « Fiabilité » commence par faible, moyenne ou forte, suivi si besoin de sa raison après deux-points, par exemple « faible : extrait de recherche seulement ».
