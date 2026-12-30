# Cadrage : objectif et moyens

> 2026-12-14 · D'après `business/contexte.md`, `business/hypotheses.yaml` et `etudes/marche/synthese.md`

## Verdict

- **800 € et le samedi** : suffisants pour commencer à tester l'idée (entretiens, maquette). Pour construire et exploiter le produit, rien ne permet encore de le dire : aucun coût n'est chiffré.
- **1 500 € net par mois dans un an** : ne tient pas en l'état. C'est un jugement, pas un calcul démontré : le temps disponible est très court et tombe probablement au pire moment pour joindre les salons.

## Ce que le fondateur veut et peut

| Donnée | Valeur | Hypothèse | Statut |
|---|---|---|---|
| Budget de départ | 800 EUR | `budget_depart` | décidé |
| Temps | 6 h par semaine, le samedi | `heures_par_semaine` | décidé |
| Revenu visé | 1 500 EUR net par mois | `revenu_mensuel_vise` | décidé |
| Échéance | 12 mois, soit vers décembre 2027 | `delai_revenu_vise_mois` | décidé |
| Résidence | Lille (marché visé : Belgique) | sans objet | dit par le fondateur |

## Ce que l'objectif demande

**Plancher** : `revenu_mensuel_vise` / `prix_mensuel` = 1 500 / 39 = 38,5, soit **au moins 39 salons payants**. Le prix est estimé, confiance faible [S-201].

Ce plancher ignore les coûts, les cotisations, les impôts et les résiliations. Aucun de ces taux n'est dans les hypothèses. Scénarios illustratifs, sans valeur de prévision :

| Part du chiffre d'affaires qui reste en net (scénario) | Chiffre d'affaires mensuel | Salons à 39 € |
|---|---|---|
| 100 % (plancher théorique) | 1 500 € | 39 |
| 2/3 | 2 250 € | 58 |
| 1/2 | 3 000 € | 77 |

**Taille du marché** : 39 salons sur `nombre_salons_independants` = 11 800 [S-101] font 0,33 %. Sur les salons sans logiciel (11 800 × `part_salons_sans_logiciel` 0,6 = 7 080, estimation de confiance faible), 0,55 %. La taille du marché n'est pas le frein apparent. L'étude ne dit pas combien de salons une personne seule peut atteindre.

## Ce que les moyens permettent

### Budget

| Dépense | Dans les 800 € | Hors budget |
|---|---|---|
| Aucune dépense n'est chiffrée dans le projet | à établir | à établir |

À chiffrer : hébergement, nom de domaine, envoi des SMS, frais de paiement sur les acomptes, déplacements en Belgique, création du statut, rédaction des conditions d'utilisation et conformité RGPD (À faire valider par un professionnel). Les SMS sont un coût qui croît avec le nombre de salons et qui réduit la marge.

Le temps du fondateur n'est pas compté en euros. Il n'est pas gratuit pour autant.

### Temps

`heures_par_semaine` × 52 = 6 × 52 = **312 heures au plus** d'ici l'échéance, sans vacances ni semaine manquée. Elles doivent couvrir les entretiens, le développement, la vente, l'installation chez les clients et le support.

- **Le samedi** : on suppose que c'est une grosse journée en salon (non vérifié). Si c'est le cas, les gérants ne seront pas disponibles pour un entretien ou une démonstration.
- **Vente** (scénario) : si le produit est vendable après 6 mois, il faut signer 39 salons en 6 mois, soit 6 à 7 par mois, ou environ 1,5 par samedi, sans aucune résiliation.
- **Support** : un salon dont la réservation tombe un mardi attend une réponse le jour même.
- **Compétences** : on ne sait pas si le fondateur sait développer. Sans cela, le budget et le délai changent complètement.

### Lieu

Lille est proche de la frontière belge, mais le projet vise toute la Belgique.

- Les entretiens sur place coûtent du temps et de l'argent. Commencer près de la frontière, côté francophone, les limite.
- Le chiffre de 11 800 salons couvre tout le pays, Flandre comprise, où il faut vendre en néerlandais. La part réellement accessible est plus petite et n'est pas chiffrée.
- Vendre depuis la France à des salons belges touche au statut, à la TVA intracommunautaire et à la facturation. À faire valider par un professionnel.
- Les moyens de paiement attendus en Belgique pour les acomptes restent à étudier.
- Si le fondateur est salarié, vérifier que le contrat permet une activité à côté. À faire valider par un professionnel.

## Conflits à trancher

1. **Le samedi contre la disponibilité des salons.**
   - Ajouter un créneau en semaine (une demi-journée, le midi, le lundi) : lève le blocage, demande du temps en plus.
   - Vendre à distance, par messages et rendez-vous en soirée : moins de déplacements, résultat incertain.
   - S'associer à quelqu'un qui vend en semaine : revenu à partager.
   - Garder le samedi seul et vérifier d'abord que des gérants acceptent d'être vus ce jour-là : peu coûteux, peut conclure que non.
2. **1 500 € net en 12 mois.**
   - Garder le montant, repousser l'échéance (par exemple 24 mois) : environ 624 heures au lieu de 312.
   - Garder 12 mois, viser moins (par exemple 500 € net, au moins 13 salons à 39 € avant coûts et impôts).
   - Garder les deux et augmenter le temps : à chiffrer avec le fondateur.
3. **Toute la Belgique ou une zone.**
   - Se limiter d'abord aux salons francophones proches de Lille : déplacements courts, marché plus petit.
   - Toute la Belgique : demande le néerlandais et de la vente à distance.

## Premier prototype

- **Dedans**, dans l'ordre :
  1. 15 entretiens avec des gérants, comme le recommande l'étude : absences réelles, logiciel actuel, dépenses, créneaux où ils sont joignables.
  2. Une maquette de la réservation avec acompte, et une demande d'engagement concret (précommande ou essai daté).
  3. Ensuite seulement : agenda en ligne et rappel avant rendez-vous pour quelques salons pilotes.
- **Plus tard** : application mobile, caisse, gestion des stocks, version néerlandaise, statistiques.

**Point d'arrêt proposé (à confirmer)** : après les 15 entretiens, arrêter ou changer de cible si les seuils de réfutation de l'étude sont atteints.
