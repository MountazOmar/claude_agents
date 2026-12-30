# Offre · Hygiène alimentaire, Belgique

> 2026-12-18 · Cherché chez les éditeurs belges, français et néerlandais, dans les magasins d'applications et auprès des fédérations

## En bref
Les relevés de température sont un marché servi : HygiaPad équipe déjà une bonne partie des restaurants. Pour les étiquettes d'allergènes, les logiciels existants visent l'industrie ou s'arrêtent à la moitié du travail. Personne ne vend rien aux cantines communales.

## Les faits
```yaml
solutions:
- id: hygiapad
  nom: "HygiaPad"
  type: logiciel
  prix: "29 € par mois [S-201]"
  presence: installée
  source: "9 000 restaurants clients en Belgique, d'après la fédération [S-202]"
- id: froidnet
  nom: "FroidNet"
  type: logiciel
  prix: "19 € par mois, capteurs en plus [S-203]"
  presence: vendue ici
  source: "[S-203]"
- id: etiquetis
  nom: "Étiquétis Industrie"
  type: logiciel
  prix: "240 € par mois, contrat de trois ans [S-204]"
  presence: vendue ici
  source: "[S-204]"
- id: conseil-hygiene
  nom: "Cabinets de conseil en hygiène"
  type: service
  prix: "90 € de l'heure [S-205]"
  presence: vendue ici
  source: "[S-205]"
- id: recettia
  nom: "Recettia"
  type: logiciel
  prix: "35 € par mois [S-206]"
  presence: pas vendue ici
  source: "[S-206]"
- id: portail-fournisseurs
  nom: "Portail Fournisseurs"
  type: logiciel
  prix: "150 € par mois [S-207]"
  presence: vendue ici
  source: "[S-207]"

couverture:
- {douleur: D-01, solution: hygiapad, couvre: oui, pourquoi: "relevé au téléphone, historique prêt pour le contrôle", source: "[S-201]"}
- {douleur: D-01, solution: froidnet, couvre: oui, pourquoi: "capteurs automatiques et alertes", source: "[S-203]"}
- {douleur: D-01, solution: conseil-hygiene, couvre: non, manque: prix, pourquoi: "facturé à l'heure, pour des audits", source: "[S-205]"}
- {douleur: D-02, solution: froidnet, couvre: en partie, manque: métier, pourquoi: "les capteurs demandent une prise et un réseau fixe", source: "[S-203]"}
- {douleur: D-02, solution: hygiapad, couvre: en partie, manque: métier, pourquoi: "pensé pour une cuisine fixe", source: "[S-201]"}
- {douleur: D-02, solution: conseil-hygiene, couvre: non, manque: prix, pourquoi: "facturé à l'heure", source: "[S-205]"}
- {douleur: D-03, solution: etiquetis, couvre: en partie, manque: [prix, métier], pourquoi: "240 € par mois sur trois ans, prévu pour des recettes qui changent peu", source: "[S-204]"}
- {douleur: D-03, solution: hygiapad, couvre: non, manque: fonction, pourquoi: "aucune étiquette dans la liste des fonctions", source: "[S-201]"}
- {douleur: D-03, solution: recettia, couvre: en partie, manque: [pays, langue], pourquoi: "calcule les allergènes, mais pas vendu en Belgique ni en néerlandais", source: "[S-206]"}
- {douleur: D-03, solution: conseil-hygiene, couvre: en partie, manque: prix, pourquoi: "vérifie les étiquettes, à 90 € de l'heure", source: "[S-205]"}
- {douleur: D-04, solution: portail-fournisseurs, couvre: en partie, manque: [prix, métier], pourquoi: "prévu pour des acheteurs industriels", source: "[S-207]"}
- {douleur: D-04, solution: hygiapad, couvre: non, manque: fonction, pourquoi: "ne gère pas les fournisseurs", source: "[S-201]"}
- {douleur: D-04, solution: conseil-hygiene, couvre: non, manque: prix, pourquoi: "facturé à l'heure", source: "[S-205]"}
- {douleur: D-05, solution: conseil-hygiene, couvre: en partie, manque: prix, pourquoi: "renvoie vers un laboratoire", source: "[S-205]"}
- {douleur: D-05, solution: hygiapad, couvre: inconnu}
- {douleur: D-05, solution: recettia, couvre: inconnu}
```

## Les solutions, une par une
- **HygiaPad** : relevés, nettoyage, historique. Leader chez les restaurants [S-202].
- **FroidNet** : capteurs de température connectés.
- **Étiquétis Industrie** : étiquettes réglementaires pour des usines, contrat de trois ans.
- **Recettia** : éditeur français de fiches de recettes, sans offre en Belgique. Sa page ne dit rien des dates limites.
- **Portail Fournisseurs** : collecte de documents de fournisseurs, pour des groupes agroalimentaires.
- **Cabinets de conseil** : audits, formations, relecture d'étiquettes.

## Ceux qui ont essayé
Une application d'étiquettes pour petits commerces a fermé en 2023. Son fondateur dit que les boulangeries ne voulaient pas payer 40 € par mois, et que les traiteurs, eux, renouvelaient [S-208].

## Ce qui pourrait combler ces manques bientôt
HygiaPad annonce un « module étiquettes » pour la fin de 2027, sans prix ni détail [S-201].

## Ce que je n'ai pas trouvé
Ce que valent HygiaPad et Recettia pour les dates limites : leurs pages n'en parlent pas.

## Sources
| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-201 | HygiaPad, fonctions, tarifs et annonces | https://exemple.org/hygiapad | 2026-11 | 2026-12-18 | forte | fonctions, prix, module annoncé |
| S-202 | Fédération de la restauration, enquête sur l'équipement | https://exemple.org/restauration/equipement | 2026-02 | 2026-12-18 | forte | clients d'HygiaPad |
| S-203 | FroidNet, tarifs | https://exemple.org/froidnet | non datée | 2026-12-18 | forte | fonctions, prix |
| S-204 | Étiquétis Industrie, tarifs et conditions | https://exemple.org/etiquetis | 2026-08 | 2026-12-18 | forte | prix, contrat |
| S-205 | Tarifs de trois cabinets de conseil en hygiène | https://exemple.org/conseil | 2026-10 | 2026-12-18 | moyenne : trois cabinets | prix |
| S-206 | Recettia, tarifs et pays | https://exemple.org/recettia | 2026-09 | 2026-12-18 | forte | fonctions, pays, langues |
| S-207 | Portail Fournisseurs, tarifs | https://exemple.org/portail-fournisseurs | non datée | 2026-12-18 | forte | prix, clients visés |
| S-208 | Récit d'un fondateur, fermeture de son application d'étiquettes | https://exemple.org/recit/etiquettes | 2023-11 | 2026-12-18 | moyenne : un seul témoignage | échec passé |
