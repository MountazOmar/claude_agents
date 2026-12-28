# Format d'un volet d'étude de marché

Écris le fichier en Markdown, avec ces sections, dans cet ordre :

````markdown
# <Volet> · <nom du projet>

> Étude du <AAAA-MM-JJ> · Confiance globale : faible | moyenne | forte

## En bref

Trois à cinq puces : ce qu'un fondateur pressé doit retenir. Chaque chiffre est suivi de sa source entre crochets, par exemple [S-203].

## Résultats

Les sous-sections demandées par la méthode du volet.

## Chiffres clés

| Indicateur | Valeur | Source ou calcul | Confiance |
|---|---|---|---|

## Hypothèses proposées

Une entrée par chiffre réutilisable dans le modèle financier, au format des hypothèses du projet :

```yaml
nombre_clients_potentiels:
  valeur: 1234
  unite: entreprises
  statut: sourcé        # sourcé | estimé
  confiance: moyenne    # faible | moyenne | forte
  source: S-201         # ou, pour une estimation, sa justification
  mis_a_jour: AAAA-MM-JJ
  utilise_par: [etude-marche]
```

## Questions ouvertes

Ce qui reste incertain, et comment le lever : entretiens, enquête, source payante.

## Sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
````

Les identifiants restent dans la plage attribuée. La colonne « Fiabilité » commence par le niveau, suivi si besoin de sa raison après deux-points, par exemple « faible : extrait de recherche seulement » :

- **forte** : source officielle ou primaire, lue en entier ;
- **moyenne** : source secondaire sérieuse ;
- **faible** : extrait de recherche seulement, source douteuse ou ancienne.
