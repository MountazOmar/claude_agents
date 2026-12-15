# Méthode du modèle financier

## Ce que le modèle doit dire au fondateur

1. **Le projet peut-il devenir rentable, et à partir de quand ?** C'est le mois à partir duquel le résultat mensuel reste positif.
2. **Combien d'argent faut-il avant d'y arriver ?** C'est le creux de trésorerie, comparé au budget de départ.
3. **Quand son objectif de revenu est-il atteint ?** Le modèle peut aussi conclure qu'il ne l'est pas sur l'horizon.
4. **Que rapporte et que coûte un client ?** C'est l'économie unitaire.
5. **Quelles hypothèses décident du résultat, et comment les vérifier ?**

Un modèle qui répond à ces cinq questions avec des hypothèses tracées vaut mieux qu'un tableau détaillé dont personne ne sait d'où viennent les chiffres.

## La structure : `etudes/finance/modele.yaml`

Le script `modele_financier.py` lit ce fichier et `business/hypotheses.yaml`, puis calcule le prévisionnel.

Chaque montant est une **expression**, qui peut contenir :
- des nombres ;
- des noms d'hypothèses ;
- les opérations `+ - * /` et des parenthèses ;
- les fonctions `min(…)`, `max(…)` et `round(…)` ;
- la variable `mois`, qui vaut 1 au premier mois.

Rien d'autre n'est permis.

```yaml
devise: EUR                      # devise du modèle ; convertis les hypothèses exprimées dans une autre devise
horizon_mois: 36
tresorerie_depart: budget_depart # argent disponible au départ
objectif_mensuel: revenu_mensuel_vise   # résultat mensuel visé par le fondateur (facultatif)
clients:
  depart: 0                      # clients au départ (facultatif)
  nouveaux_par_mois: min(mois, nouveaux_clients_par_mois)   # montée en charge, puis rythme de croisière
  churn_mensuel: churn_mensuel   # part des clients qui partent chaque mois
revenus:
  - nom: Abonnements
    par_client_par_mois: prix_mensuel
  - nom: Frais de mise en service
    par_nouveau_client: frais_mise_en_service
    a_partir_du_mois: 4          # facultatif : première et dernière période de la ligne
couts:
  - nom: Hébergement et outils
    mensuel: couts_fixes_mensuels
  - nom: Messages et support
    par_client_par_mois: couts_variables_par_client
  - nom: Acquisition
    par_nouveau_client: cout_acquisition_client
  - nom: Frais de paiement
    part_du_chiffre_affaires: frais_paiement_ratio
  - nom: Création de l'entreprise
    ponctuel: cout_creation_entreprise
    au_mois: 1
impot_sur_resultat: taux_impot_resultat   # facultatif : appliqué au résultat mensuel positif
scenarios:
  bas:
    prix_mensuel: prix_mensuel_bas
    churn_mensuel: churn_mensuel_haut
  haut:
    prix_mensuel: prix_mensuel_haut
sensibilite:
  variation: 0.2                 # ±20 % sur chaque hypothèse du scénario central
```

Chaque ligne a un seul type de montant :

| Type | Calcul du mois | Exemples |
|---|---|---|
| `par_client_par_mois` | montant × clients du mois | abonnement, hébergement par client |
| `par_nouveau_client` | montant × nouveaux clients du mois | frais de mise en service, coût d'acquisition |
| `mensuel` | montant chaque mois | outils, comptable, domaine |
| `ponctuel` | montant au mois `au_mois` | création d'entreprise, conseil juridique |
| `part_du_chiffre_affaires` (coûts seulement) | taux × chiffre d'affaires du mois | frais de paiement, charges calculées sur le chiffre d'affaires |

**Chaque nombre a un nom.** Mets des noms d'hypothèses dans le modèle, pas des nombres tapés, pour que changer une hypothèse mette tout à jour. Seules les conversions d'unités restent en clair : `prix_annuel / 12`, ou `budget_depart * taux_change_eur_mad`.

## Les entrées

Reprends les noms qui existent déjà dans le projet. Pour une entrée qui manque, utilise de préférence ces noms, que les autres skills reconnaîtront.

| Entrée | Nom | D'où elle vient |
|---|---|---|
| Prix | celui du projet, par exemple `prix_mensuel` | étude de marché, entretiens, décision du fondateur |
| Rythme d'acquisition | `nouveaux_clients_par_mois` | étude de marché (SOM, adoption), capacité du fondateur |
| Départs | `churn_mensuel` | concurrents, habitudes de la cible, entretiens |
| Acquisition payée | `cout_acquisition_client` | canaux prévus : publicité, commissions, déplacements |
| Coûts par client | `couts_variables_par_client` | hébergement, messages, support |
| Frais de paiement | `frais_paiement_ratio` | prestataire de paiement |
| Coûts fixes | `couts_fixes_mensuels` | outils, comptabilité, domaine |
| Coûts ponctuels | `cout_creation_entreprise`, `cout_conseil_juridique`… | démarches, conseil |
| Charges et impôts | `taux_charges_sur_ca`, `taux_impot_resultat` | statut de l'entreprise, à faire valider par un professionnel |
| Trésorerie de départ | `budget_depart` | cadrage (`/business:demarrer`) |
| Objectif | `revenu_mensuel_vise` | cadrage |

**Ce qui manque s'estime.** Ajoute chaque entrée manquante dans `business/hypotheses.yaml`, au format des conventions :
- `statut: estimé`, `confiance: faible` ;
- une justification dans `source`, qui dit comment tu l'as obtenue ;
- `utilise_par: [modele-financier]`.

Tire-la des hypothèses existantes quand c'est possible : le rythme d'acquisition, par exemple, se déduit du SOM et de l'horizon. Ne marque jamais une hypothèse « sourcé » sans identifiant S-… du registre. Ne cherche pas sur le web : les entrées estimées qui pèsent le plus seront à sourcer par `/business:etude-marche` ou par les entretiens.

**La capacité du fondateur.** Dans un projet mené seul et à temps partiel, c'est souvent le temps qui limite le nombre de nouveaux clients, plus que la demande. Exprime-le quand c'est le cas, en ajoutant deux hypothèses : la part du temps consacrée à la vente, et les heures de vente et de mise en service par nouveau client.

```yaml
nouveaux_par_mois: min(nouveaux_clients_par_mois, heures_par_semaine * 4.33 * part_temps_vente / heures_par_nouveau_client)
```

**Le temps du fondateur n'est pas un coût en euros**, sauf s'il se verse une rémunération : dans ce cas, ajoute-la en coût `mensuel`. Le résultat du modèle est alors ce qui lui reste en plus.

**Les charges et les impôts** dépendent du statut et du pays. Modélise-les simplement : un taux sur le chiffre d'affaires ou sur le résultat. Écris « À faire valider par un professionnel » dans la synthèse.

## Les scénarios

- **central** : le modèle tel quel ;
- **bas** et **haut** : changent les hypothèses incertaines qui pèsent le plus. Prends les variantes `_bas` et `_haut` qui existent déjà, sinon ajoute-les comme hypothèses estimées.

Deux ou trois scénarios suffisent. Un scénario qui change une seule chose répond à une question précise, par exemple « et si le prix baisse de 20 % ? ».

## Le calcul

```
uv run <chemin du skill>/scripts/modele_financier.py --dossier .
```

Le script écrit `etudes/finance/previsionnel.md` et `etudes/finance/previsionnel.csv`. Ne les modifie jamais à la main.

S'il signale une erreur, corrige le modèle ou ajoute l'hypothèse manquante, puis relance. L'option `--simulation` calcule sans rien écrire.

Lis ensuite le résumé et la section « Sensibilité » : les hypothèses en tête sont celles à vérifier en priorité.

## La synthèse : `etudes/finance/synthese.md`

**Chaque nombre de la synthèse vient de `previsionnel.md`**, ou est la valeur d'une hypothèse citée par son nom. Ne calcule rien à la main. S'il te manque un chiffre, ajoute-le au modèle (une ligne, un scénario) et relance le calcul.

```markdown
# Modèle financier · <nom du projet>

> AAAA-MM-JJ · Calcul : [prévisionnel](previsionnel.md) · Confiance globale : faible | moyenne | forte

## En bref
Les réponses aux cinq questions, en cinq lignes au plus.

## L'objectif du fondateur
Atteint ou non, quand, dans quel scénario ; ce qu'il faudrait changer pour l'atteindre.

## Économie unitaire
Ce qu'un client rapporte, coûte et laisse. Le rapport entre la valeur d'un client et son coût d'acquisition. Le temps pour rembourser cette acquisition.

## Trésorerie et besoin de financement
Le creux, le mois où il survient, et sa comparaison avec le budget de départ.

## Scénarios
Un tableau des indicateurs clés par scénario, repris du prévisionnel, et ce qui change de l'un à l'autre.

## Ce qui décide du résultat
Les trois hypothèses les plus influentes, avec leur statut et leur confiance, et pour chacune le moyen de la vérifier.

## Limites
Ce que le modèle ne compte pas, et les points à faire valider par un professionnel.
```

**Repères courants dans le SaaS**, qui ne sont pas des sources :
- une valeur client d'au moins trois fois son coût d'acquisition ;
- une acquisition remboursée en moins de douze mois de marge.

Cite-les comme des repères, et comparés au modèle.
