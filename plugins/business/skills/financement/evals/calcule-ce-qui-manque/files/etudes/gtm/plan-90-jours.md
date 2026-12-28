# Plan des 90 jours · Salon Pro

> Du 2026-12-15 au 2027-03-15 · 6 heures par semaine (`heures_par_semaine`), le samedi · Stratégie : [strategie.md](strategie.md)

Le projet est au stade `validation`, sans entretien. Ces 90 jours valident avant de construire : 15 entretiens, puis des acomptes. Aucune ligne de produit n'est écrite avant la décision de la semaine 12.

## Objectifs à 90 jours

1. **15 entretiens** avec des gérants de salons indépendants.
   - 10 par la prospection écrite : 10 / `taux_rdv_courriel` 0,06 = 167 contacts, arrondis à 170.
   - 5 par les communautés, les prescripteurs et la visite.
2. **Au moins 3 acomptes** de « salons fondateurs » : 15 × `taux_precommande_entretien` 0,2 = 3. En dessous, le produit n'est pas validé.
3. **Une décision écrite** à la semaine 12 sur le produit, le prix et l'objectif de 1 500 €.

Les heures tiennent : 170 × `heures_par_contact_courriel` 0,1 = 17 h de contacts, 15 × `heures_par_entretien` 1 = 15 h d'entretiens, 4 h de visite, 4,5 h de suivi des acomptes, soit 40,5 h de vente et de validation sur 78 h (13 samedis × 6). Le reste (37,5 h) va à la préparation, la maquette, l'administration et la synthèse. La `part_temps_vente` de 0,4 du modèle vaut pour la phase de vente après le produit, pas ici.

## Le temps

| Activité | Heures sur 13 semaines | Heures par semaine en moyenne |
|---|---|---|
| Contacts écrits (liste, envoi, relance) | 17 | 1,3 |
| Entretiens (appel, notes) | 15 | 1,2 |
| Communautés et prescripteurs | 3 | 0,2 |
| Visite (test T3) | 4 | 0,3 |
| Maquette et page de précommande | 8 | 0,6 |
| Acomptes : suivi et relances | 4,5 | 0,3 |
| Conseils professionnels, administration | 5 | 0,4 |
| Préparation (guide, messages, liste) | 7 | 0,5 |
| Synthèse, décision | 8 | 0,6 |
| Marge (rattrapage, imprévus) | 6,5 | 0,5 |
| **Total** | **78** | **6** |

**Ce que le samedi empêche.** Les salons sont probablement occupés le samedi en journée (non vérifié). Les messages s'écrivent le matin ; les appels d'entretien sont proposés après la fermeture, en fin de journée. Si moins de 3 gérants acceptent en deux semaines (T1), la décision du créneau en semaine revient à toi (voir `strategie.md`, décision 2). Les semaines 2 (26 décembre) et 3 (2 janvier) sont des fêtes : les heures peuvent tomber, la semaine 13 sert de rattrapage.

## L'entonnoir

| Étape | Taux (hypothèse) | Visé sur 90 jours | Par semaine |
|---|---|---|---|
| Contacts écrits | | 170 | 14 (sur 12 semaines ; 25 les semaines d'envoi) |
| Entretiens par courriel | `taux_rdv_courriel` 0,06 | 10 | 1 |
| Entretiens par communautés, visite | à mesurer | 5 | 0,4 |
| Salons visités | `taux_rdv_visite` 0,15 | 8 (1 samedi) | |
| Acomptes | `taux_precommande_entretien` 0,2 | 3 | |
| Pilotes (5 places) | | 3 à 5 | |

La signature après démonstration (`taux_signature_demo` 0,3) n'est mesurée qu'après la décision de développer.

## Semaine par semaine

| Semaine | Samedi | Heures | Préparation et produit | Vente et validation | Résultat attendu |
|---|---|---|---|---|---|
| 1 | 19/12 | 6 | Guide d'entretien (`/business:decouverte-client`) 1 h ; messages 1 h ; demander un rendez-vous à un professionnel 1 h | Liste de 60 salons d'annuaires publics 2 h ; repérer 3 groupes ou prescripteurs 1 h | Liste privée, messages, guide prêts ; aucun envoi |
| 2 | 26/12 | 6 | Conseil professionnel sur la prospection 1 h | 30 contacts 3 h ; 1 entretien 1 h ; un message aux communautés 1 h (après accord de l'administrateur) | 30 contacts, 1 entretien |
| 3 | 02/01 | 6 | | 30 contacts 3 h ; 2 entretiens 2 h ; relances 1 h | 60 contacts, 3 entretiens ; **verdict T1** |
| 4 | 09/01 | 6 | Maquette 0,5 h ; synthèse 0,5 h | 20 contacts 2 h ; 3 entretiens 3 h | 80 contacts, 6 entretiens ; **point 1** |
| 5 | 16/01 | 6 | Maquette 1,5 h | 25 contacts 2,5 h ; 2 entretiens 2 h | 105 contacts, 8 entretiens |
| 6 | 23/01 | 6 | Maquette 1,5 h | 25 contacts 2,5 h ; 2 entretiens 2 h ; la maquette est montrée en entretien | 130 contacts, 10 entretiens |
| 7 | 30/01 | 6 | Synthèse 1 h | Visite de 8 salons 4 h ; 1 entretien 1 h | 11 entretiens ; **verdict T3** |
| 8 | 06/02 | 6 | Page de précommande 1,5 h | 25 contacts 2,5 h ; 2 entretiens 2 h | 155 contacts, 13 entretiens ; **point 2** |
| 9 | 13/02 | 6 | Conseil professionnel (acompte, statut, TVA) 1 h | 15 contacts 1,5 h ; 2 entretiens 2 h ; propositions d'acompte 1,5 h | 170 contacts, 15 entretiens, premières propositions |
| 10 | 20/02 | 6 | Synthèse 1 h | Relances d'acompte 3 h ; démonstrations de la maquette 2 h | Acomptes |
| 11 | 27/02 | 6 | Synthèse écrite des 15 entretiens 3 h ; mise à jour des hypothèses 1 h ; dossier de décision 2 h | | Hypothèses remplacées par les taux observés |
| 12 | 06/03 | 6 | Cahier des charges du produit minimal 3 h (si la décision est positive) | Choix des 5 pilotes 1 h ; démarches du statut 2 h | **point 3**, décision écrite |
| 13 | 13/03 | 6 | Marge | Marge | Rattrapage ; préparation du développement |

## Points de décision

**Semaine 4 (9 janvier).**
- *Indicateurs* : entretiens faits ; verdict de T1 ; réponses sur le samedi.
- *Seuil* : au moins 6 entretiens faits ou fixés, dont au moins 3 en réponse à T1. Au moins 2 gérants sur 3 joignables en fin de samedi.
- *Si atteint* : continuer, T1 jusqu'à 170 contacts.
- *Sinon* : modifier le message ; ajouter T3 plus tôt ; décider du créneau en semaine ou de la zone. Si, après 80 contacts et les communautés, moins de 3 entretiens : stopper et revoir le segment.

**Semaine 8 (6 février).**
- *Indicateurs* : entretiens faits ; absences réelles ; outil actuel ; prix accepté.
- *Seuil* : au moins 12 entretiens. Les seuils de réfutation de l'étude de marché s'appliquent : moins d'un rendez-vous perdu par semaine dans la majorité des salons ; la majorité a déjà un logiciel ; dépenses sous 15 € et aucun engagement.
- *Si atteint (aucun seuil de réfutation atteint)* : ouvrir les propositions d'acompte.
- *Sinon* : arrêter ou changer de cible (point d'arrêt du cadrage).

**Semaine 12 (6 mars).**
- *Indicateurs* : 15 entretiens ; acomptes versés ; prix accepté ; décision sur l'objectif.
- *Seuil* : au moins 3 acomptes sur 15 entretiens, au prix de 29 € ou plus.
- *Si atteint* : lancer le développement du produit minimal (agenda, rappel SMS, acompte) pour les salons fondateurs, et rouvrir `/business:modele-financier` avec les taux observés. Décider de l'objectif de 1 500 € (`strategie.md`, décision 1).
- *Sinon* : ne pas développer. Changer de prix, de segment ou de promesse, puis refaire 8 entretiens ; ou arrêter. Rembourser les acomptes éventuels selon les conditions annoncées.

## Suivi

À remplir chaque samedi soir.

| Semaine | Heures passées | Contacts | Réponses | Entretiens faits | Démos de maquette | Acomptes | Prix cité | Hypothèse mesurée |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | `heures_par_contact_courriel` |
| 2 | | | | | | | | `taux_rdv_courriel` |
| 3 à 13 | | | | | | | | `absences_par_semaine`, `prix_moyen_prestation`, `taux_precommande_entretien`, `part_salons_sans_logiciel` |

Les taux observés remplacent les estimations dans `business/hypotheses.yaml` à la semaine 11.

## Messages types

Vouvoiement avec les gérants. Ne mentionne aucune personne dans les fichiers versionnés.

**Premier contact (T1)**
> Objet : Rendez-vous non honorés, 20 minutes pour en parler ?
> Bonjour, je prépare un agenda en ligne pour salons de coiffure indépendants et je cherche à comprendre comment vous gérez les rendez-vous non honorés et le téléphone. Pourriez-vous m'accorder 20 minutes, le jour et l'heure qui vous conviennent (y compris en fin de samedi) ? Je ne vends rien à ce stade. Vos coordonnées proviennent de [annuaire public] ; si vous ne souhaitez plus être contacté, répondez « stop ».
> [prénom], [lien ou numéro]

**Relance (une seule, 5 jours après)**
> Bonjour, je me permets une relance : 20 minutes suffisent, par téléphone, pour m'expliquer comment vous gérez votre agenda aujourd'hui. Votre retour m'aidera à décider si l'outil mérite d'exister. Merci, et bonne journée.

**Proposition de salon fondateur (après entretien, avec acompte)**
> Bonjour, merci pour notre échange. Comme convenu, je cherche 5 salons fondateurs : 29 € par mois garantis 12 mois (le prix catalogue sera de 45 €), un acompte de 29 € remboursable si l'outil n'est pas livré avant [date], et en échange un entretien de 15 minutes par mois et un avis honnête. Souhaitez-vous réserver une place ? Je vous envoie le lien de paiement et les conditions.

Message pour les groupes et prescripteurs (T2), à faire valider par l'administrateur :
> Bonjour, je développe un agenda en ligne pour salons de coiffure et je cherche 10 gérants pour un entretien de 20 minutes, sans engagement. Les règles du groupe permettent-elles de poster cette demande ?

## Ce qui attend ton accord

Le plan ne fait rien tout seul. Chaque action externe est lancée par toi.

- **Avant d'envoyer** : un avis professionnel sur la prospection écrite belge (semaine 2) : À faire valider par un professionnel.
- **Envois** : 170 courriels sur 7 semaines (semaines 2 à 9), après cet avis.
- **Publications** : 3 messages dans des communautés, avec l'accord de leurs administrateurs.
- **Dépenses** : nom de domaine et outil d'envoi (15 € au plus), carburant ou train et flyers pour la visite (25 € au plus), conseils professionnels (jusqu'à `cout_conseil_juridique` 300 €), création du statut (`cout_creation_entreprise` 150 €) à ne faire qu'à la décision de la semaine 12, sauf si l'acompte l'exige plus tôt. Total prévu avant la semaine 12 : environ 340 à 490 € sur 800 €.
- **Acomptes** : conditions de remboursement, TVA, facturation depuis la France vers la Belgique : À faire valider par un professionnel avant de percevoir un euro.
- **Liste de salons** : à ranger dans `etudes/gtm/liste-salons.prive.md` (ignoré par git).
