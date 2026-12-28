# Prévisionnel financier

> Généré par `modele_financier.py` le 2026-12-15, à partir de `etudes/finance/modele.yaml` et `business/hypotheses.yaml`. Ne le modifie pas à la main : change une hypothèse ou le modèle, puis relance le calcul.
>
> Montants en EUR, sur 36 mois. Les impôts et les charges sont des approximations : À faire valider par un professionnel.

## Indicateurs clés

| Indicateur | bas | central | haut | gtm | gtm_bas |
|---|---|---|---|---|---|
| Clients signés en 36 mois | 35 | 61 | 100 | 33 | 22 |
| Clients au mois 36 | 16 | 36 | 70 | 19 | 10 |
| Chiffre d'affaires du mois 36 | 493 | 1 417 | 3 449 | 863 | 310 |
| Chiffre d'affaires, année 1 | 205 | 1 351 | 4 134 | 940 | 145 |
| Chiffre d'affaires, année 2 | 3 267 | 9 231 | 21 679 | 5 750 | 2 090 |
| Chiffre d'affaires, année 3 | 5 381 | 15 074 | 36 011 | 9 209 | 3 395 |
| Résultat, année 1 | −767 | −402 | 890 | −313 | −713 |
| Résultat, année 2 | 692 | 3 650 | 10 631 | 2 666 | 525 |
| Résultat, année 3 | 1 637 | 6 624 | 18 631 | 4 538 | 1 108 |
| Résultat du mois 12 | −17 | 118 | 442 | 105 | −2 |
| Résultat du mois 24 | 105 | 438 | 1 225 | 306 | 73 |
| Résultat du mois 36 | 156 | 634 | 1 803 | 430 | 105 |
| Résultat cumulé sur 36 mois | 1 562 | 9 872 | 30 152 | 6 892 | 921 |
| Équilibre mensuel durable à partir du | mois 14 | mois 9 | mois 7 | mois 8 | mois 13 |
| Trésorerie de départ | 800 | 800 | 800 | 800 | 800 |
| Trésorerie la plus basse | 31 (mois 13) | 139 (mois 8) | 219 (mois 6) | 188 (mois 7) | 87 (mois 12) |
| Besoin de financement au-delà de la trésorerie de départ | 0 | 0 | 0 | 0 | 0 |
| Trésorerie au mois 36 | 2 362 | 10 672 | 30 952 | 7 692 | 1 721 |
| Résultat mensuel visé (1 500 EUR) atteint durablement à partir du | pas en 36 mois | pas en 36 mois | mois 30 | pas en 36 mois | pas en 36 mois |

Ce qui change dans chaque scénario, avec la valeur calculée entre parenthèses :
- **bas** : `prix_mensuel` = prix_mensuel_bas (31), `churn_mensuel` = churn_mensuel_haut (0,07), `delai_produit_mois` = delai_produit_mois_bas (9), `part_temps_vente` = part_temps_vente_bas (0,3), `heures_par_nouveau_client` = heures_par_nouveau_client_bas (6).
- **haut** : `prix_mensuel` = prix_mensuel_haut (49), `churn_mensuel` = churn_mensuel_bas (0,025), `delai_produit_mois` = delai_produit_mois_haut (4), `nouveaux_clients_par_mois` = nouveaux_clients_par_mois_haut (4), `part_temps_vente` = part_temps_vente_haut (0,5), `heures_par_nouveau_client` = heures_par_nouveau_client_haut (4).
- **gtm** : `prix_mensuel` = prix_mensuel_propose (45), `heures_par_nouveau_client` = heures_par_contact_courriel / (taux_rdv_courriel * taux_signature_demo) + heures_par_demo / taux_signature_demo + heures_mise_en_service (9,556), `cout_acquisition_client` = cout_par_contact_courriel / (taux_rdv_courriel * taux_signature_demo) (11,111).
- **gtm_bas** (reprend **gtm**) : `prix_mensuel` = prix_mensuel_bas (31), `churn_mensuel` = churn_mensuel_haut (0,07), `delai_produit_mois` = delai_produit_mois_bas (9), `part_temps_vente` = part_temps_vente_bas (0,3).

## Économie unitaire (scénario central, valeurs du mois 36)

| Indicateur | Valeur |
|---|---|
| Revenu par client et par mois | 39,00 |
| Coûts variables par client et par mois | 19,15 |
| Marge par client et par mois | 19,85 |
| Coût d'acquisition d'un client, net des frais d'entrée | 30,00 |
| Durée de vie moyenne d'un client | 25,0 mois |
| Valeur d'un client sur sa durée de vie | 496 |
| Rapport valeur / coût d'acquisition | 16,5 |
| Mois de marge pour rembourser l'acquisition | 1,5 |

Le temps passé par le fondateur n'y figure que si le modèle le compte comme un coût.

## Par année (scénario central)

| Année | Nouveaux clients | Clients en fin d'année | Chiffre d'affaires | Coûts | Impôt | Résultat | Trésorerie en fin d'année |
|---|---|---|---|---|---|---|---|
| 1 (mois 1 à 12) | 11 | 10 | 1 351 | 1 753 | 0 | −402 | 398 |
| 2 (mois 13 à 24) | 25 | 26 | 9 231 | 5 581 | 0 | 3 650 | 4 048 |
| 3 (mois 25 à 36) | 25 | 36 | 15 074 | 8 450 | 0 | 6 624 | 10 672 |

## Mois par mois (scénario central)

| Mois | Nouveaux | Perdus | Clients | Chiffre d'affaires | Coûts | Résultat | Trésorerie |
|---|---|---|---|---|---|---|---|
| 1 | 0,0 | 0,0 | 0,0 | 0 | 475 | −475 | 325 |
| 2 | 0,0 | 0,0 | 0,0 | 0 | 25 | −25 | 300 |
| 3 | 0,0 | 0,0 | 0,0 | 0 | 25 | −25 | 275 |
| 4 | 0,0 | 0,0 | 0,0 | 0 | 25 | −25 | 250 |
| 5 | 0,0 | 0,0 | 0,0 | 0 | 25 | −25 | 225 |
| 6 | 0,0 | 0,0 | 0,0 | 0 | 25 | −25 | 200 |
| 7 | 1,0 | 0,0 | 1,0 | 39 | 74 | −35 | 165 |
| 8 | 2,0 | 0,0 | 3,0 | 115 | 142 | −26 | 139 |
| 9 | 2,1 | 0,1 | 4,9 | 192 | 182 | 10 | 149 |
| 10 | 2,1 | 0,2 | 6,8 | 265 | 218 | 48 | 197 |
| 11 | 2,1 | 0,3 | 8,6 | 336 | 252 | 84 | 280 |
| 12 | 2,1 | 0,3 | 10,3 | 403 | 285 | 118 | 398 |
| 13 | 2,1 | 0,4 | 12,0 | 468 | 317 | 151 | 549 |
| 14 | 2,1 | 0,5 | 13,6 | 531 | 348 | 183 | 732 |
| 15 | 2,1 | 0,5 | 15,1 | 590 | 377 | 213 | 945 |
| 16 | 2,1 | 0,6 | 16,6 | 648 | 405 | 242 | 1 187 |
| 17 | 2,1 | 0,7 | 18,0 | 703 | 433 | 270 | 1 458 |
| 18 | 2,1 | 0,7 | 19,4 | 756 | 459 | 297 | 1 755 |
| 19 | 2,1 | 0,8 | 20,7 | 807 | 483 | 323 | 2 078 |
| 20 | 2,1 | 0,8 | 21,9 | 856 | 507 | 348 | 2 427 |
| 21 | 2,1 | 0,9 | 23,1 | 902 | 530 | 372 | 2 798 |
| 22 | 2,1 | 0,9 | 24,3 | 947 | 553 | 395 | 3 193 |
| 23 | 2,1 | 1,0 | 25,4 | 991 | 574 | 417 | 3 610 |
| 24 | 2,1 | 1,0 | 26,5 | 1 032 | 594 | 438 | 4 048 |
| 25 | 2,1 | 1,1 | 27,5 | 1 072 | 614 | 458 | 4 506 |
| 26 | 2,1 | 1,1 | 28,5 | 1 110 | 632 | 478 | 4 984 |
| 27 | 2,1 | 1,1 | 29,4 | 1 147 | 650 | 496 | 5 480 |
| 28 | 2,1 | 1,2 | 30,3 | 1 182 | 668 | 514 | 5 994 |
| 29 | 2,1 | 1,2 | 31,2 | 1 216 | 684 | 531 | 6 525 |
| 30 | 2,1 | 1,2 | 32,0 | 1 248 | 700 | 548 | 7 073 |
| 31 | 2,1 | 1,3 | 32,8 | 1 279 | 715 | 564 | 7 637 |
| 32 | 2,1 | 1,3 | 33,6 | 1 309 | 730 | 579 | 8 216 |
| 33 | 2,1 | 1,3 | 34,3 | 1 338 | 744 | 594 | 8 809 |
| 34 | 2,1 | 1,4 | 35,0 | 1 365 | 758 | 608 | 9 417 |
| 35 | 2,1 | 1,4 | 35,7 | 1 392 | 771 | 621 | 10 038 |
| 36 | 2,1 | 1,4 | 36,3 | 1 417 | 783 | 634 | 10 672 |

Détail des revenus et des coûts, ligne par ligne : `etudes/finance/previsionnel.csv`.

## Sensibilité (scénario central)

Effet d'une variation de ±20 % de chaque hypothèse sur le résultat cumulé à 36 mois (9 872 EUR), de la plus influente à la moins influente.

| Hypothèse | Statut, confiance | Valeur | Résultat à −20 % | Résultat à +20 % |
|---|---|---|---|---|
| `prix_mensuel` | estimé, faible | 39,00 | 6 024 | 13 720 |
| `heures_par_nouveau_client` | estimé, faible | 5,00 | 12 440 | 8 075 |
| `heures_par_semaine` | décidé, forte | 6,00 | 7 711 | 11 926 |
| `part_temps_vente` | estimé, faible | 0,40 | 7 711 | 11 926 |
| `taux_charges_sur_ca` | estimé, faible | 0,22 | 11 001 | 8 743 |
| `cout_sms_unitaire` | estimé, faible | 0,07 | 10 977 | 8 767 |
| `sms_par_salon_par_mois` | estimé, faible | 120,00 | 10 977 | 8 767 |
| `churn_mensuel` | estimé, faible | 0,04 | 10 746 | 9 081 |
| `delai_produit_mois` | estimé, faible | 6,00 | 10 700 | 9 088 |
| `cout_acquisition_client` | estimé, faible | 30,00 | 10 239 | 9 505 |
| `couts_fixes_mensuels` | estimé, faible | 25,00 | 10 052 | 9 692 |
| `frais_paiement_ratio` | estimé, faible | 0,03 | 10 026 | 9 718 |
| `cout_hebergement_par_client` | estimé, faible | 1,00 | 10 003 | 9 740 |
| `cout_conseil_juridique` | estimé, faible | 300,00 | 9 932 | 9 812 |
| `cout_creation_entreprise` | estimé, faible | 150,00 | 9 902 | 9 842 |

## Hypothèses utilisées

| Hypothèse | Valeur | Unité | Statut | Confiance |
|---|---|---|---|---|
| `budget_depart` | 800 | EUR | décidé | forte |
| `churn_mensuel` | 0,04 | ratio des clients perdus par mois | estimé | faible |
| `churn_mensuel_bas` | 0,025 | ratio par mois | estimé | faible |
| `churn_mensuel_haut` | 0,07 | ratio par mois | estimé | faible |
| `cout_acquisition_client` | 30 | EUR par nouveau salon | estimé | faible |
| `cout_comptabilite_mensuel` | 0 | EUR par mois | estimé | faible |
| `cout_conseil_juridique` | 300 | EUR | estimé | faible |
| `cout_creation_entreprise` | 150 | EUR | estimé | faible |
| `cout_hebergement_par_client` | 1 | EUR par salon et par mois | estimé | faible |
| `cout_par_contact_courriel` | 0,2 | EUR par contact écrit | estimé | faible |
| `cout_sms_unitaire` | 0,07 | EUR par SMS | estimé | faible |
| `couts_fixes_mensuels` | 25 | EUR par mois | estimé | faible |
| `delai_produit_mois` | 6 | mois avant le premier client payant | estimé | faible |
| `delai_produit_mois_bas` | 9 | mois | estimé | faible |
| `delai_produit_mois_haut` | 4 | mois | estimé | faible |
| `frais_paiement_ratio` | 0,03 | ratio du chiffre d'affaires | estimé | faible |
| `heures_mise_en_service` | 1,5 | heures par nouveau salon (installation, formation à distance) | estimé | faible |
| `heures_par_contact_courriel` | 0,1 | heures par contact écrit (liste, message personnalisé, relance) | estimé | faible |
| `heures_par_demo` | 0,75 | heures par démonstration à distance (préparation comprise) | estimé | faible |
| `heures_par_nouveau_client` | 5 | heures de vente et de mise en service par nouveau salon | estimé | faible |
| `heures_par_nouveau_client_bas` | 6 | heures | estimé | faible |
| `heures_par_nouveau_client_haut` | 4 | heures | estimé | faible |
| `heures_par_semaine` | 6 | heures par semaine | décidé | forte |
| `nouveaux_clients_par_mois` | 3 | nouveaux salons par mois (plafond de demande) | estimé | faible |
| `nouveaux_clients_par_mois_haut` | 4 | nouveaux salons par mois | estimé | faible |
| `part_temps_vente` | 0,4 | ratio du temps de travail | estimé | faible |
| `part_temps_vente_bas` | 0,3 | ratio | estimé | faible |
| `part_temps_vente_haut` | 0,5 | ratio | estimé | faible |
| `prix_mensuel` | 39 | EUR par salon et par mois | estimé | faible |
| `prix_mensuel_bas` | 31 | EUR par salon et par mois | estimé | faible |
| `prix_mensuel_haut` | 49 | EUR par salon et par mois | estimé | faible |
| `prix_mensuel_propose` | 45 | EUR par salon et par mois | estimé | faible |
| `revenu_mensuel_vise` | 1 500 | EUR net par mois | décidé | forte |
| `sms_par_salon_par_mois` | 120 | SMS par salon et par mois | estimé | faible |
| `taux_charges_sur_ca` | 0,22 | ratio du chiffre d'affaires | estimé | faible |
| `taux_rdv_courriel` | 0,06 | ratio de rendez-vous (entretien ou démonstration) par contact écrit | estimé | faible |
| `taux_signature_demo` | 0,3 | ratio de salons qui signent après une démonstration | estimé | faible |
