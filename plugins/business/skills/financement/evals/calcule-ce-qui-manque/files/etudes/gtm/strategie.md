# Go-to-market · Salon Pro

> 2026-12-15 · D'après : `projet.yaml`, `business/contexte.md`, `business/hypotheses.yaml`, `business/decisions.md`, `business/sources.md`, `etudes/cadrage.md`, `etudes/marche/synthese.md`, `etudes/finance/` · Confiance globale : faible

## En bref

- **Client de départ** : les gérants-propriétaires de salons de coiffure indépendants (1 à 5 postes) du sud-ouest de la Wallonie, proches de la frontière (Mouscron, Tournai et alentours), en français. Le néerlandais attend.
- **Promesse (à tester en entretien)** : « Moins de rendez-vous où personne ne vient, et moins de téléphone : le client réserve en ligne, verse un petit acompte, reçoit un SMS de rappel. »
- **Prix recommandé** : 45 € par salon et par mois (`prix_mensuel_propose`), avec une offre « salons fondateurs » à 29 € garantis 12 mois (`prix_lancement`) pour 5 salons, contre un acompte. À décider par toi.
- **Canaux à tester** : prospection écrite à une liste d'annuaires publics, communautés et prescripteurs, une demi-journée de visites. Ils servent d'abord à trouver les 15 entretiens, puis les 5 pilotes payants.
- **Modèle financier** : le scénario `gtm` donne 19 clients au mois 36 contre 36 dans le central, et n'atteint pas 1 500 € en 36 mois. Ce plan ne réalise pas l'objectif : c'est une décision à prendre (voir « Décisions pour le fondateur »).

## Client de départ

**Le segment.** Gérant-propriétaire d'un salon de coiffure indépendant de 1 à 5 postes, francophone, en Hainaut occidental et autour (zone à préciser avec un annuaire, voir « Questions ouvertes »).

**Pourquoi lui.**
- *Problème* : `absences_par_semaine` = 3 rendez-vous non honorés par salon et par semaine (estimé, confiance faible, jamais mesuré).
- *Joignable* : proche de Lille, en français, sans néerlandais. Les déplacements restent courts (cadrage, « Lieu »).
- *Taille* : `nombre_salons_independants` = 11 800 pour toute la Belgique [S-101]. Sans logiciel : 11 800 × `part_salons_sans_logiciel` 0,6 = 7 080 (estimation faible). La part francophone proche de la frontière n'est pas chiffrée : il manque une donnée.
- *Assez grand ?* Pour 1 500 € net, le plancher est 1 500 / `prix_mensuel_propose` 45 = 34 salons (avant coûts et cotisations), soit 0,5 % des 7 080 (34 / 7 080) du pays. La zone de départ est plus petite, mais l'ordre de grandeur ne la rend pas introuvable.
- *Ils se parlent* : groupes en ligne de coiffeurs belges, fournisseurs et grossistes, écoles de coiffure, fédérations professionnelles. Non vérifié, aucune recherche web n'a abouti.

**Portrait.**
- *Décide, paie, utilise* : le gérant décide et paie ; lui et ses coiffeurs utilisent l'agenda.
- *Utilise aujourd'hui* : agenda papier, téléphone, messagerie (non mesuré).
- *Ce qui pousse à chercher* : une série de rendez-vous manqués, le téléphone qui interrompt le travail. À confirmer en entretien.
- *Où le trouver* : annuaires publics d'entreprises, groupes en ligne, fournisseurs. Pas le samedi en journée : c'est probablement le jour le plus chargé (cadrage, non vérifié).

**Qui attend.**
- Salons flamands : demandent le néerlandais.
- Salons déjà équipés d'un logiciel : il faudrait les faire changer, ce qui coûte plus d'explication.
- Esthétique, barbiers, grandes chaînes : autres besoins.

## Positionnement

### Alternatives

| Alternative | Ce qu'elle coûte | Ce qu'elle fait bien | Ce qu'elle fait mal |
|---|---|---|---|
| Agenda papier et téléphone | Pas de prix ; le temps du gérant (non mesuré) | Aucune formation, déjà en place | Le téléphone interrompt la coupe, aucun rappel, aucun acompte |
| Messagerie ou réseaux sociaux | Pas de prix ; temps de réponse non mesuré | Familier des clients | Doubles réservations, pas d'acompte, pas de rappel automatique |
| Logiciel de réservation du marché | 30 à 60 € par mois [S-201] (page non datée, fiabilité moyenne) | Fonctions complètes, installé | Plus de fonctions que nécessaire ; acompte et SMS à vérifier selon l'offre |
| Ne rien faire | 0 €, mais 3 absences par semaine (`absences_par_semaine`) | Pas d'effort | Perte régulière de chiffre d'affaires |

Les offres précises des concurrents belges n'ont pas été relevées (recherche web impossible) : à faire avant la semaine 4.

### Ce qui distingue le produit, et ce que ça apporte

Ne retenir que ce que contient le prototype : agenda en ligne, rappel SMS, acompte à la réservation.

- **Acompte à la réservation, d'abord** : réduit les absences. Valeur estimée : `absences_par_semaine` × 4,33 semaines × `prix_moyen_prestation` = 3 × 4,33 × 35 = 455 € de chiffre d'affaires exposé par mois. Avec `part_absences_evitees` = 0,3, environ 136 € par mois sont récupérés, soit 3 fois `prix_mensuel_propose` (136 / 45). Toutes ces entrées sont des estimations de confiance faible : la valeur se mesure en entretien et pendant les pilotes.
- **Rappel SMS** : moins d'oublis. Il coûte `cout_sms_unitaire` × `sms_par_salon_par_mois` = 0,07 × 120 = 8,40 € par salon et par mois.
- **Agenda simple, en français, sans fonctions inutiles** : moins de temps de prise en main. À confirmer.

### Catégorie, phrase de positionnement et promesse

**Catégorie** : logiciel de prise de rendez-vous en ligne pour salons de coiffure, une catégorie que le gérant connaît déjà.

**Positionnement** : « Pour les gérants de salons de coiffure indépendants qui perdent des rendez-vous non honorés, Salon Pro est un agenda de réservation en ligne qui fait verser un acompte et envoie un rappel SMS. Contrairement à l'agenda papier et au téléphone, il protège le créneau avant que le client ne l'abandonne. »

**Promesse** : « Moins de rendez-vous où personne ne vient, et moins de temps au téléphone. » À tester en entretien : aucun entretien n'a eu lieu, aucun mot de client n'est disponible.

### Pitch de 30 secondes

« Bonjour, je développe un agenda en ligne pour les salons de coiffure indépendants. Combien de rendez-vous n'ont pas été honorés chez vous le mois dernier ? Avec cet outil, le client réserve en ligne, laisse un petit acompte et reçoit un SMS la veille. Je cherche 5 salons fondateurs pour un prix réduit garanti 12 mois, en échange de retours réguliers. Seriez-vous d'accord pour 20 minutes de conversation, pour me dire si ce serait utile chez vous ? »

Preuve : aucune pour l'instant. Résultats et témoignages : « à recueillir pendant les pilotes ».

### Objections attendues

| Objection | Réponse |
|---|---|
| « Mes clients n'iront pas réserver en ligne, ni payer un acompte » | Vrai pour une partie : l'acompte peut être réservé aux clients à risque ou aux grosses prestations. À tester en entretien et pendant les pilotes. |
| « J'ai déjà mon agenda papier, ça marche » | Mesurer avec lui combien de rendez-vous ont manqué le mois dernier (`absences_par_semaine`) et ce que ça représente. |
| « Un produit qui n'existe pas encore, c'est risqué » | Les salons fondateurs paient peu, ont le prix garanti 12 mois, un acompte remboursable si le produit n'est pas livré à la date promise, et influencent les fonctions. Conditions à faire valider (À faire valider par un professionnel). |
| « Qu'est-ce qui arrive à mes données clients ? » | Conformité RGPD à préparer avant les pilotes (À faire valider par un professionnel). |

## Prix et offre

### Ce que le client paie aujourd'hui, et ce que le problème lui coûte

- Alternatives payantes : 30 à 60 € par mois [S-201], un seul relevé, non daté.
- Coût du problème : 455 € de chiffre d'affaires exposé par mois, voir le calcul ci-dessus. C'est un plafond théorique, sans mesure.
- Plancher de coûts variables par salon : `cout_sms_unitaire` × `sms_par_salon_par_mois` + `cout_hebergement_par_client` = 0,07 × 120 + 1 = 9,40 €, plus les frais de paiement et les cotisations qui suivent le chiffre d'affaires (`frais_paiement_ratio`, `taux_charges_sur_ca`).

### Métrique de valeur

Par salon et par mois, tout compris (agenda, SMS dans la limite d'un usage normal, acompte). Elle est lisible et suit la taille du salon. Évite de facturer chaque SMS : cela ferait hésiter à envoyer des rappels, alors que ce sont eux qui font la valeur. Piste à garder pour les salons à nombreux postes : un prix par poste, à voir après les pilotes.

### Options

Seul le scénario `gtm` (45 €) est calculé par le modèle ; les autres prix sont à chiffrer par `/business:modele-financier` si tu les retiens.

| Option | Prix | Logique | Avantages | Risques | Effet dans le modèle |
|---|---|---|---|---|---|
| A. Bas de fourchette | 31 à 39 € (`prix_mensuel`, `prix_mensuel_bas`) | Comme le bas des concurrents [S-201] | Facile à accepter | Petit revenu : 39 € demandent 39 salons pour 1 500 € | `prix_mensuel` 39 est dans le central, qui n'atteint pas 1 500 € en 36 mois |
| B. Milieu de fourchette (recommandée) | 45 € (`prix_mensuel_propose`) | Vaut environ le tiers de ce que l'acompte peut récupérer | Revenu +15 % face à 39 € ; 34 salons pour 1 500 € | Jamais testé ; si les concurrents sont à 30 €, il faut le justifier | Scénario `gtm` : voir plus bas |
| C. Haut de fourchette | 49 € (`prix_mensuel_haut`) | Le haut du scénario optimiste | Moins de salons nécessaires | Plus difficile à signer sans preuve | Dans le scénario `haut`, avec d'autres changements : atteint 1 500 € au mois 30 |
| D. Annuel d'avance | à choisir, par exemple 2 mois offerts | Trésorerie et rétention | Argent d'avance, moins de départs | Demande de la confiance dans un produit neuf ; frais fiscaux et paiement à valider (À faire valider par un professionnel) | Non modélisé |
| E. Frais de mise en service | par exemple une somme unique | `heures_mise_en_service` = 1,5 h par salon | Rémunère l'installation | Freine la signature | Non modélisé |

### Offre de lancement

« Salons fondateurs » : 5 places.
- **Prix** : `prix_lancement` = 29 € par mois, garantis 12 mois, puis le prix catalogue.
- **Engagement du salon** : un acompte équivalent à un mois (29 €), à la précommande, remboursable si le produit n'est pas livré dans le délai annoncé (par exemple `delai_produit_mois` = 6 mois) ; un entretien de 15 minutes par mois ; un témoignage s'il est satisfait.
- **À la fin** : passage au prix catalogue, ou résiliation sans frais.
- **Pourquoi payant** : un acompte prouve l'intérêt, ce qu'une réponse en entretien ne peut pas faire. Pas de pilote gratuit.
- Cette offre n'est pas dans le modèle financier, qui ne connaît qu'un prix.
- Moyens de paiement en Belgique : à étudier (virement, carte, solutions locales). Non sourcé. Prix hors taxes, ou toutes taxes comprises ? À décider. TVA, statut, facturation depuis la France : À faire valider par un professionnel. Percevoir un acompte avant d'avoir un statut : même chose.

### Recommandation, à décider par le fondateur

Prix catalogue de 45 € hors taxes, offre fondateurs à 29 €. Pendant les entretiens, tester trois niveaux (35, 45, 55 €) en demandant « à quel prix cela devient trop cher, et à quel prix trop bon marché pour être sérieux ? », mais ne tenir compte que de ce que les gérants paient (acompte) ou paient déjà. Si le prix accepté sous acompte est inférieur à 35 €, les options du modèle (le temps, le montant visé) deviennent plus contraignantes.

## Canaux

### Canaux envisagés

Les formules viennent de la méthode : `heures_par_contact / (taux_rdv × taux_signature_demo) + heures_par_demo / taux_signature_demo + heures_mise_en_service`.

| Canal | Comment atteindre la cible | Heures par client signé | Coût par client signé | Délai | Compatible ? | Verdict |
|---|---|---|---|---|---|---|
| Prospection écrite (`courriel`) | Liste de salons issue d'annuaires publics, message court, demande d'un appel de 20 minutes | 0,1 / (0,06 × 0,3) + 0,75 / 0,3 + 1,5 = 9,6 h | 0,2 / (0,06 × 0,3) = 11 € | 2 à 3 semaines | Oui : s'écrit le samedi, les gérants répondent quand ils veulent. Entretien et démonstration : voir le conflit du samedi | **À tester** |
| Communautés et prescripteurs | Groupes en ligne de coiffeurs belges, fournisseurs, écoles, fédérations : un message ou une introduction | Non estimé (aucun taux) ; le test le mesure | Proche de 0 € | 2 à 4 semaines | Oui, à distance et le samedi | **À tester** |
| Visite directe (`visite`) | Passer en salon près de la frontière, laisser un mot, fixer un rendez-vous | 0,5 / (0,15 × 0,3) + 0,75 / 0,3 + 1,5 = 15,1 h | 3 / (0,15 × 0,3) = 67 € | 1 samedi | Partiel : le samedi est la journée la plus chargée en salon (non vérifié) | **À tester** une fois, en semaine 7 |
| Téléphone | Appeler les salons | non estimé | non estimé | rapide | Non le samedi (salons occupés) ; règles de démarchage à vérifier | Plus tard, si créneau en semaine |
| Événements professionnels | Salons professionnels de la coiffure en Belgique | non estimé | entrée et trajets | un événement à trouver (non vérifié) | Dépend de la date et du budget | Plus tard, après les pilotes |
| Contenu et référencement | Fiches locales, guides sur les absences | non estimé | faible | plusieurs mois | Oui, mais lent | Plus tard |
| Publicité en ligne | Annonces locales | non estimé | Budget absent (800 € au total) | rapide | Non : le budget ne laisse pas d'essai crédible | Écarté |
| Recommandation | Les salons fondateurs en parlent à leurs voisins et collègues | non estimé | proche de 0 € | après les pilotes | Oui | À cultiver dès les premiers clients |

Comparaison avec le modèle financier : `heures_par_nouveau_client` = 5 h dans le central, contre 9,6 h par la prospection écrite. Le scénario `gtm` prend les valeurs de l'entonnoir, plus prudentes. `cout_acquisition_client` passe de 30 € à 11 € parce qu'une démonstration à distance supprime le déplacement ; c'est une estimation fragile, qu'il faut contrôler quand les pilotes seront installés.

### Canaux à tester

| Test | Ce qu'on fait | Budget | Durée | Seuil, fixé d'avance | Si atteint | Sinon |
|---|---|---|---|---|---|---|
| T1. Prospection écrite | 60 contacts de la liste d'annuaires, avec une relance | 7 h, au plus 15 € (nom de domaine, outil d'envoi) | semaines 2 et 3 | Au moins 3 gérants acceptent un entretien (5 %, `taux_rdv_courriel` = 0,06 donnerait 3,6) | Continuer jusqu'à 170 contacts en tout | Changer le message et retester 30 contacts en semaine 4. Si moins de 2 : abandonner le canal |
| T2. Communautés et prescripteurs | Contacter 3 groupes ou prescripteurs : une demande d'entretien, avec l'accord de l'administrateur | 3 h, 0 € | semaines 1 à 4 | Au moins 4 gérants volontaires | Les garder comme canal principal des pilotes | Remplacer par la visite ou le téléphone |
| T3. Visite | 8 salons visités un samedi près de la frontière, laisser un mot et prendre rendez-vous | 6 h (dont trajet), environ 25 € | semaine 7 | Au moins 2 rendez-vous sur 8 (`taux_rdv_visite` = 0,15 donnerait 1,2 ; le seuil est plus haut car 15 h par client signé est cher) | Prévoir une deuxième demi-journée | Écarter la visite |

Commence par T2 et T1 : ils ne coûtent rien et apprennent le plus. La mesure de T1 donne la première valeur réelle de `taux_rdv_courriel`.

### Règles de prospection

À faire valider par un professionnel : aucune règle ci-dessous n'est sourcée (aucune recherche web).
- **Courriel, messagerie, SMS** : la Belgique impose en général un consentement préalable pour les envois électroniques commerciaux aux personnes ; la situation d'un salon (société ou personne physique, adresse générique ou nominative) change la règle. À vérifier avant d'envoyer quoi que ce soit.
- **Téléphone** : une liste d'opposition au démarchage existe en Belgique (« Ne m'appelez plus » à vérifier) ; le fondateur étant en France, la règle applicable est à confirmer.
- **Données personnelles** : n'utiliser que les coordonnées professionnelles publiées pour être contactées, ne garder que les données utiles, prévoir un moyen de se désinscrire. Aucune collecte massive.
- **Listes** : la liste de salons (noms, adresses, courriels) va dans `etudes/gtm/liste-salons.prive.md`, ignoré par git, jamais dans une étude versionnée.
- **Mention** à chaque message : qui tu es, comment tu as eu l'adresse, comment ne plus être contacté.
- **Préférence** : les canaux où le client vient à toi (communautés, recommandation) et les contacts d'entreprise publiés.

## Effet sur le modèle financier

Le scénario `gtm` de `etudes/finance/modele.yaml` change trois entrées (`previsionnel.md`) :
- `prix_mensuel` = `prix_mensuel_propose` (45) ;
- `heures_par_nouveau_client` = 0,1 / (0,06 × 0,3) + 0,75 / 0,3 + 1,5 = 9,556 ;
- `cout_acquisition_client` = 0,2 / (0,06 × 0,3) = 11,111.

Il ne peut pas tenir compte de l'offre de lancement (un seul prix dans le modèle), ni de frais de mise en service, ni d'un paiement annuel. Il ne change ni le délai du produit (`delai_produit_mois` = 6) ni la part de temps de vente.

| Indicateur (`previsionnel.md`) | central | gtm |
|---|---|---|
| Clients au mois 36 | 36 | 19 |
| Chiffre d'affaires du mois 36 | 1 417 | 863 |
| Résultat du mois 12 | 118 | 105 |
| Résultat du mois 36 | 634 | 430 |
| Résultat cumulé sur 36 mois | 9 872 | 6 892 |
| Équilibre mensuel durable à partir du | mois 9 | mois 8 |
| Trésorerie la plus basse | 139 (mois 8) | 188 (mois 7) |
| Résultat visé (1 500 €) atteint durablement | pas en 36 mois | pas en 36 mois |

**Lecture.** Le prix plus élevé aide, mais la vente à distance par écrit demande 9,6 h par client contre 5 h dans le central. Dans la formule du modèle, 6 h × 4,33 × `part_temps_vente` 0,4 / 9,556 = 1,1 nouveau salon par mois, contre environ 2,1 dans le central. Le temps du fondateur reste le goulot. Pour 34 salons à 45 €, il faudrait 34 × 9,556 = 325 heures de vente, plus que les 312 heures de l'année (`heures_par_semaine` × 52) tout compris. L'objectif de 1 500 € net par mois à 12 mois n'est pas atteint, et ce plan ne le prétend pas.

## Ce qui décide

| Hypothèse | Pourquoi elle compte | Comment le plan la vérifie |
|---|---|---|
| `absences_par_semaine` et `prix_moyen_prestation` | Elles fondent la valeur de l'acompte et le prix | 15 entretiens : absences du dernier mois, prix des prestations |
| Le gérant accepte l'acompte à la réservation, et ses clients aussi | Cœur du produit | Acomptes versés, semaines 9 à 11 (au moins 3 sur 15) |
| `taux_rdv_courriel` | Il fixe le coût en heures de chaque client | T1 |
| `part_salons_sans_logiciel` | Taille du marché atteignable | Entretiens : outil actuel |
| `prix_mensuel_propose` | Premier levier de la sensibilité | Trois niveaux de prix en entretien, puis le prix des acomptes |
| Le samedi est-il joignable ? | Conditionne toute la vente | Semaines 2 à 4 : combien de gérants acceptent un appel le samedi soir |
| `delai_produit_mois`, compétences de développement | Aucune compétence connue du fondateur | À répondre en semaine 1 |

## Décisions pour le fondateur

Aucune de ces décisions n'est écrite dans `business/decisions.md`.

1. **1 500 € net par mois à 12 mois** : non atteint dans les quatre scénarios sur 12 mois, et atteint seulement dans le scénario `haut` au mois 30. Aucun des leviers testés à ±20 % (prix, heures de vente, temps) ne comble l'écart à lui seul (`etudes/finance/synthese.md`). Options :
   - repousser l'échéance (le cadrage envisage 24 mois ; pour le scénario `gtm`, le résultat du mois 24 est de 306 € par mois) ;
   - réduire le montant visé : le scénario `gtm` donne 430 € au mois 36 ;
   - augmenter le temps ou s'associer à quelqu'un qui vend en semaine : le revenu se partage ;
   - arrêter si les entretiens réfutent le problème.
   *Recommandation* : ne pas trancher avant la semaine 12. Le plan sert à savoir si ce produit mérite ces heures, pas à garantir le montant.
2. **Un créneau en semaine** (le lundi, souvent jour de fermeture de salons, à vérifier) : une heure en plus par semaine (7 h au lieu de 6, hors de `heures_par_semaine`) lève le conflit du samedi. *Recommandation* : commencer le samedi après la fermeture ; ne l'ajouter que si T1 donne moins de 3 entretiens en deux semaines.
3. **Prix** : options A à E ; recommandation B, à 45 €.
4. **Zone** : Hainaut occidental d'abord, en français (recommandé), ou toute la Belgique (néerlandais requis).
5. **Statut et acompte** : créer le statut avant de percevoir un acompte ? Budget du modèle : `cout_creation_entreprise` 150 € et `cout_conseil_juridique` 300 € (sur 800 €). À faire valider par un professionnel.
6. **Point d'arrêt** : reprendre celui du cadrage (seuils de réfutation de l'étude de marché après les entretiens), avec le seuil des acomptes de la semaine 12.

## Questions ouvertes

- Le fondateur sait-il développer ? Parle-t-il néerlandais ? Est-il salarié ? Connaît-il des gérants ? (déjà posées dans `business/contexte.md`)
- Combien de salons francophones y a-t-il à moins de 50 km de Lille ? À compter dans un annuaire public en semaine 1.
- Quels sont les prix actuels des logiciels de réservation en Belgique, et quels moyens de paiement les salons utilisent-ils ? Recherche web refusée par les autorisations : non faite. À reprendre.
- Quels salons ou associations professionnels de la coiffure en Belgique ? Non vérifié.
- Règles belges de prospection, de TVA et d'acompte : À faire valider par un professionnel.

## Sources

Aucune source ajoutée : les outils de recherche web ont été refusés. Les sources utilisées viennent du registre existant : S-101 et S-201.
