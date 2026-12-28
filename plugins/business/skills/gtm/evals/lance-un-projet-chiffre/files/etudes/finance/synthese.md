# Modèle financier · Salon Pro

> 2026-12-15 · Calcul : [prévisionnel](previsionnel.md) · Confiance globale : faible
>
> Création du modèle. Toutes les entrées de coûts, de rythme de vente, de départs et de délai de développement sont des estimations de confiance faible, sans source du registre. Seuls le budget, le temps et l'objectif sont décidés par le fondateur ; le nombre de salons est sourcé [S-101].

## En bref

1. **Rentable ?** Oui en mensuel dans les trois scénarios, mais petit : équilibre durable au mois 14 (bas), 9 (central), 7 (haut).
2. **Combien pour démarrer ?** Les 800 € (`budget_depart`) suffisent dans les trois scénarios : trésorerie la plus basse 31 € (bas, mois 13), 139 € (central, mois 8), 219 € (haut, mois 6). Besoin de financement : 0 €, mais la marge est très mince en bas.
3. **1 500 € par mois ?** Atteint seulement dans le scénario haut, au mois 30. Pas en 36 mois dans le central ni le bas. Dans l'échéance de 12 mois, aucun scénario n'y est : résultat du mois 12 de −17 € (bas), 118 € (central), 442 € (haut).
4. **Un client** laisse 19,85 € de marge par mois pour 30 € d'acquisition (central).
5. **Ce qui décide** : le prix, le temps de vente par nouveau salon et les heures disponibles. Aucun n'est mesuré à ce jour.

## L'objectif du fondateur

L'objectif est de 1 500 € net par mois d'ici 12 mois (`revenu_mensuel_vise`, `delai_revenu_vise_mois`). Le modèle le compare au résultat mensuel après cotisations estimées (`taux_charges_sur_ca`), avant impôt sur le revenu.

| Scénario | Résultat du mois 12 | Résultat du mois 36 | Objectif atteint durablement |
|---|---|---|---|
| bas | −17 | 156 | pas en 36 mois |
| central | 118 | 634 | pas en 36 mois |
| haut | 442 | 1 803 | mois 30 |

Le goulot est le temps, pas le marché : à 6 h par semaine (`heures_par_semaine`), avec `part_temps_vente` = 0,4 et `heures_par_nouveau_client` = 5, le fondateur signe environ 2,1 salons par mois dans le central, soit 36 clients au mois 36 et un chiffre d'affaires de 1 417 € ce mois-là, sous l'objectif lui-même.

Options pour l'atteindre, à décider par le fondateur. Leurs effets chiffrés ci-dessous viennent de la sensibilité de ±20 % (résultat cumulé à 36 mois, central 9 872 €) ; l'effet exact sur le mois d'atteinte demande de relancer le calcul avec le changement choisi.
- **Prix** : `prix_mensuel` +20 % fait passer le résultat cumulé à 13 720 € (−20 % : 6 024 €). Le scénario haut (49 €) est le seul qui atteigne l'objectif, avec d'autres changements.
- **Temps** : `heures_par_semaine` +20 % donne 11 926 € cumulés (−20 % : 7 711 €).
- **Vente plus rapide** : `heures_par_nouveau_client` −20 % donne 12 440 €.
- **Cible ou échéance** : repousser l'échéance ou viser moins. Le cadrage envisage 24 mois ou 500 € net.

## Économie unitaire

Scénario central, valeurs du mois 36.

| Indicateur | Valeur |
|---|---|
| Revenu par client et par mois | 39,00 € |
| Coûts variables par client et par mois (SMS, hébergement, frais de paiement, cotisations) | 19,15 € |
| Marge par client et par mois | 19,85 € |
| Coût d'acquisition | 30,00 € |
| Durée de vie moyenne | 25,0 mois |
| Valeur d'un client sur sa durée de vie | 496 € |
| Rapport valeur / coût d'acquisition | 16,5 |
| Mois de marge pour rembourser l'acquisition | 1,5 |

Face aux repères courants du SaaS (valeur au moins 3 fois le coût d'acquisition, remboursement en moins de 12 mois), l'économie unitaire est très favorable. Ce n'est pas un signe de solidité : le coût d'acquisition ne compte que le déplacement, sans publicité ni le temps du fondateur, qui est le vrai coût. La durée de vie de 25 mois découle du `churn_mensuel` de 0,04, estimé sans donnée.

## Trésorerie et besoin de financement

Dans le central, la trésorerie descend à 139 € au mois 8 (budget de départ 800 €), puis remonte. Les six premiers mois n'ont aucun revenu (`delai_produit_mois` = 6) et coûtent les frais fixes (`couts_fixes_mensuels`) plus 450 € de création et de conseil juridique au mois 1 (`cout_creation_entreprise`, `cout_conseil_juridique`).

| Scénario | Trésorerie la plus basse | Mois | Besoin de financement |
|---|---|---|---|
| bas | 31 € | 13 | 0 € |
| central | 139 € | 8 | 0 € |
| haut | 219 € | 6 | 0 € |

Le besoin de financement est nul, mais la marge est faible : dans le scénario bas, la trésorerie ne dépasse jamais 31 € au creux. Le modèle ne compte ni développeur externe ni publicité ni aucun aléa ; un seul de ces postes dépasse le budget. Option de financement : le bootstrap actuel convient si le fondateur développe lui-même ; s'il faut payer du développement, le budget ne suffit pas, et la question du financement se rouvre.

## Scénarios

| Indicateur | bas | central | haut |
|---|---|---|---|
| Clients au mois 36 | 16 | 36 | 70 |
| Chiffre d'affaires du mois 36 | 493 € | 1 417 € | 3 449 € |
| Résultat, année 1 | −767 € | −402 € | 890 € |
| Résultat, année 2 | 692 € | 3 650 € | 10 631 € |
| Résultat cumulé sur 36 mois | 1 562 € | 9 872 € | 30 152 € |
| Équilibre mensuel durable | mois 14 | mois 9 | mois 7 |
| Trésorerie la plus basse | 31 € | 139 € | 219 € |
| Objectif de 1 500 € atteint | pas en 36 mois | pas en 36 mois | mois 30 |

Ce qui change : **bas** = prix_mensuel_bas (31 €), churn de 0,07, produit au mois 9, moins de temps de vente (0,3) et 6 h par nouveau salon. **haut** = prix_mensuel_haut (49 €), churn de 0,025, produit au mois 4, plafond de 4 nouveaux salons, part de vente 0,5 et 4 h par nouveau salon. Le scénario haut combine toutes les hypothèses favorables à la fois ; c'est un plafond plausible, pas une prévision.

## Ce qui décide du résultat

| Hypothèse | Statut, confiance | Effet de ±20 % sur le résultat cumulé (9 872 €) | Comment la vérifier |
|---|---|---|---|
| `prix_mensuel` (39 €) | estimé, faible | 6 024 à 13 720 € | Entretiens : demander ce que le gérant paie aujourd'hui et lui proposer une précommande ou un essai daté. |
| `heures_par_nouveau_client` (5 h) | estimé, faible | 12 440 à 8 075 € | Mesurer sur 3 à 5 salons pilotes : contact, démonstration, installation. |
| `heures_par_semaine` (6 h) | décidé, forte | 7 711 à 11 926 € | Choix du fondateur. `part_temps_vente` (0,4, estimé, faible) a exactement le même effet, car les deux jouent sur la capacité de vente. |

Autres hypothèses à surveiller : `delai_produit_mois` (6 mois), qui dépend d'une compétence de développement non confirmée ; `churn_mensuel` ; le coût des SMS (`cout_sms_unitaire`, `sms_par_salon_par_mois`), à sourcer par l'étude de marché.

## Limites

- Le temps du fondateur n'est pas compté en euros ; ses 6 h par semaine plafonnent les ventes, sans que le modèle y mette de salaire.
- Les 3 scénarios ne sont pas des probabilités, et toutes les entrées estimées ont une confiance faible.
- Le modèle suppose que le fondateur sait développer. Un développement payé n'est pas modélisé.
- Le modèle ne compte pas les frais sur les acomptes encaissés pour les salons, ni les déplacements au-delà du coût d'acquisition, ni les aléas de support.
- Les frais de paiement (`frais_paiement_ratio`) portent seulement sur l'abonnement.
- Le produit est supposé vendable au bout de `delai_produit_mois`, sans prise en compte des 15 entretiens recommandés avant de développer.
- Cotisations, impôt sur le revenu, TVA, statut du fondateur (résidant en France, clients en Belgique), conditions d'utilisation, RGPD, comptabilité : le modèle n'applique qu'un taux simple sur le chiffre d'affaires (`taux_charges_sur_ca`) et aucun impôt sur le revenu. **À faire valider par un professionnel.**
- Le « net » du fondateur est lu comme le résultat après cotisations estimées. Cette lecture est à confirmer.
- Aucun entretien ni donnée sur les départs n'existe encore.
