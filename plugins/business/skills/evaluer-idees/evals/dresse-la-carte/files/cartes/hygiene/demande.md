# Demande · Hygiène alimentaire, Belgique

> 2026-12-18 · Cherché dans les offres d'emploi, les forums de la restauration, les rapports de l'agence de contrôle et la presse du métier, en français et en néerlandais

## En bref
Le problème le mieux prouvé est celui des traiteurs : ils refont leurs étiquettes d'allergènes à chaque changement de menu et paient quelqu'un pour le faire. Les restaurants se plaignent des relevés de température, mais beaucoup ont déjà un outil. Les cantines communales ont un vrai casse-tête et aucun budget pour lui.

## Les faits
```yaml
segments:
- id: restaurants
  nom: "Restaurants indépendants"
  taille: {valeur: 24000, statut: sourcé, source: "[S-101]"}
  decide: "le patron"
  joindre: "annuaire public des entreprises [S-101], joignables entre 15 h et 17 h"
- id: traiteurs
  nom: "Traiteurs de 5 à 20 personnes"
  taille: {valeur: 1300, statut: sourcé, source: "[S-102]"}
  decide: "le patron, avec le chef"
  joindre: "annuaire de la fédération des traiteurs, 640 membres [S-102]"
- id: food-trucks
  nom: "Food trucks"
  taille: {valeur: 900, statut: estimé, source: "autorisations de marché de trois villes, étendues au pays [S-103]"}
  decide: "le propriétaire"
  joindre: "groupes en ligne et marchés [S-103]"
- id: cantines
  nom: "Cantines d'écoles communales"
  taille: {valeur: 1900, statut: sourcé, source: "[S-104]"}
  decide: "la commune, par marché public"
  joindre: "liste publique des écoles [S-104]"
- id: boulangeries
  nom: "Boulangeries artisanales"
  taille: {valeur: inconnue, source: "cherché au registre et à la fédération, chiffres mêlés aux points de vente"}
  decide: "le patron"
  joindre: "fédération des boulangers [S-105]"

douleurs:
- id: D-01
  segment: restaurants
  douleur: "les relevés de température des frigos se font sur papier, deux fois par jour"
  frequence: "tous les jours [S-106]"
  cout: "dix minutes par jour, et une amende si la feuille manque au contrôle [S-106]"
  aujourd_hui: "une feuille accrochée au frigo, ou une application"
  paient: "une application, 29 € par mois [S-107]"
  nature: constatée
  preuves: "huit restaurateurs en parlent sur un forum du métier [S-107]"
- id: D-02
  segment: food-trucks
  douleur: "prouver la chaîne du froid lors d'un contrôle"
  frequence: "inconnu, aucun contrôle de food truck trouvé dans les rapports [S-106]"
  cout: "inconnu, aucune amende trouvée"
  aujourd_hui: "inconnu, personne n'en parle dans les groupes lus"
  paient: "rien trouvé"
  nature: déduite
  preuves: "la règle s'applique à tous les vendeurs d'aliments [S-108]"
- id: D-03
  segment: traiteurs
  douleur: "refaire les étiquettes d'allergènes à chaque changement de menu"
  frequence: "chaque semaine, 30 à 80 recettes [S-109]"
  cout: "six heures par semaine [S-109], et deux rappels de produits pour étiquette fausse en 2025 [S-106]"
  aujourd_hui: "un tableur et une imprimante d'étiquettes"
  paient: "une aide à temps partiel, environ 600 € par mois pour cette tâche [S-109]"
  nature: constatée
  preuves: "trois offres d'emploi décrivent la tâche [S-109], et cinq traiteurs s'en plaignent dans la revue du métier [S-110]"
- id: D-04
  segment: cantines
  douleur: "réunir les attestations d'hygiène de tous leurs fournisseurs"
  frequence: "chaque trimestre [S-111]"
  cout: "une journée par trimestre [S-111]"
  aujourd_hui: "des courriels et un tableur partagé fourni par la commune"
  paient: "rien : le tableur est gratuit et les communes interrogées n'ont pas de ligne de budget [S-111]"
  nature: constatée
  preuves: "compte rendu d'une réunion de responsables de cantines [S-111]"
- id: D-05
  segment: boulangeries
  douleur: "recalculer les dates limites des produits garnis"
  frequence: "à chaque nouvelle recette, deux ou trois fois par mois [S-105]"
  cout: "une heure à chaque fois [S-105]"
  aujourd_hui: "une fiche de la fédération, à remplir à la main"
  paient: "une analyse en laboratoire, 85 € par produit [S-105]"
  nature: constatée
  preuves: "questions de quatre boulangers à leur fédération [S-105]"
```

## Les segments, un par un
**Restaurants.** Le relevé papier agace tout le monde. L'éditeur HygiaPad écrit que « 8 restaurants sur 10 perdent dix heures par semaine » avec l'hygiène [S-107], sans dire d'où vient ce chiffre : les restaurateurs du forum parlent de dix minutes par jour.

**Traiteurs.** Une carte change chaque semaine, et chaque plat a sa liste d'allergènes. « Je passe mon lundi sur les étiquettes », dit l'un d'eux [S-110]. Doute : les plus petits n'ont que dix recettes et s'en sortent seuls.

**Food trucks.** La règle les concerne, mais aucun rapport de contrôle ne les cite et aucun ne s'en plaint.

**Cantines.** Le problème est réel et revient chaque trimestre. Personne n'a de budget pour lui.

**Boulangeries.** Peu de témoignages, mais des analyses déjà payées.

## Ce qui peut bloquer un nouveau venu
Une étiquette fausse engage la responsabilité du traiteur, et peut-être celle de l'éditeur [S-108]. À faire valider par un professionnel. Aucun agrément n'est demandé pour l'outil.

## Écartés
- Grandes chaînes de restauration : équipées par leur maison mère.

## Ce que je n'ai pas trouvé
Le nombre de boulangeries artisanales. Le nombre de contrôles par métier.

## Sources
| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-101 | Office de statistique, restaurants par taille | https://exemple.org/stat/restaurants | 2026-04 | 2026-12-18 | forte | nombre de restaurants |
| S-102 | Fédération des traiteurs, rapport annuel | https://exemple.org/traiteurs/rapport | 2026-03 | 2026-12-18 | forte | nombre de traiteurs, annuaire |
| S-103 | Autorisations de marché de trois villes | https://exemple.org/marches | 2026-01 | 2026-12-18 | moyenne : trois villes seulement | nombre de food trucks |
| S-104 | Liste officielle des écoles communales | https://exemple.org/ecoles | 2026-09 | 2026-12-18 | forte | nombre de cantines |
| S-105 | Fédération des boulangers, questions des membres | https://exemple.org/boulangers/questions | 2026-06 | 2026-12-18 | moyenne : quatre questions | dates limites, analyses |
| S-106 | Agence de contrôle, rapport d'activité 2025 | https://exemple.org/controle/2025 | 2026-05 | 2026-12-18 | forte | contrôles, amendes, rappels |
| S-107 | Forum des restaurateurs, et page d'HygiaPad | https://exemple.org/forum/temperatures | 2026-10 | 2026-12-18 | moyenne : huit messages ; le chiffre de l'éditeur n'a pas d'origine | relevés de température |
| S-108 | Règlement sur l'hygiène et l'information du consommateur | https://exemple.org/reglement | 2014 | 2026-12-18 | forte | règles |
| S-109 | Trois offres d'emploi de traiteurs | https://exemple.org/emploi/traiteurs | 2026-11 | 2026-12-18 | moyenne : trois offres | étiquettes, temps, salaire |
| S-110 | Revue du métier, enquête sur l'étiquetage | https://exemple.org/revue/etiquettes | 2026-09 | 2026-12-18 | moyenne : cinq témoignages | étiquettes |
| S-111 | Compte rendu, réunion des cantines communales | https://exemple.org/communes/cantines | 2026-05 | 2026-12-18 | moyenne : douze communes | attestations, budget |
