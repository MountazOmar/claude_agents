# Le suivi : `etudes/veille/suivi.yaml`

La liste des faits à revérifier, chacun avec ce qu'on en savait au départ. Le script ne modifie jamais ce fichier : ce qu'on apprend ensuite est dans les relevés datés.

```yaml
# Points suivis par /business:veille. Pour arrêter d'en suivre un, ajoute « actif: false ».
points:
  - id: V-01
    sujet: "Agendix : prix"
    type: prix              # prix | concurrent | reglementation | marche
    question: "Quel est le tarif mensuel affiché pour un salon, et avec quel engagement ?"
    page: https://exemple.org/tarifs
    constat: "39 € par mois et par salon, sans engagement"
    vu_le: 2026-11-20       # date de consultation de la source, pas date du jour
    source: S-201
    hypotheses: [prix_mensuel]
    priorite: 1             # 1 : changerait une décision · 2 : à savoir · 3 : contexte
    # tous_les: 15          # jours entre deux vérifications ; par défaut 30 (prix, concurrent), 60 (reglementation), 180 (marche)
```

## Choisir les points

Quinze au plus, car chaque point coûte une lecture à chaque passe. Garde ce qui, en changeant, changerait une décision du fondateur :

1. **Les prix des deux ou trois concurrents les plus proches**, surtout ceux qui appuient l'hypothèse de prix.
2. **Ce qui fonde le positionnement** : la fonction que « personne ne propose », le segment que « personne ne sert ». Formule la question pour que la réponse puisse te contredire : « Agendix propose-t-il l'acompte à la réservation ? »
3. **Les règles qui conditionnent le produit** : autorisation, paiement, données personnelles, et les textes annoncés mais pas encore en vigueur.
4. **Les conditions d'un partenaire dont le projet dépend** : commission de paiement, prix du SMS, règles d'un magasin d'applications.
5. **Un chiffre de marché** seulement s'il porte le modèle et si une nouvelle édition est attendue.

Un point porte sur un seul fait vérifiable sur une page publique. « Surveiller Agendix » n'en est pas un : l'analyste ne saurait pas quoi comparer, et chaque passe dirait autre chose.

Reprends `constat`, `vu_le` et `source` de l'étude, sans les rafraîchir de mémoire. Lie dans `hypotheses` celles qui s'appuient sur ce fait, même si elles ne citent pas la source.
