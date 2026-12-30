# language: fr
Fonctionnalité: F-01 · Voir combien de paniers préparer, et qui saute cette semaine
  Le maraîcher ouvre l'outil la veille et lit un nombre.
  Interface : « préparez », visible sans rien toucher (M-04)

  Contexte:
    Étant donné qu'on est mercredi 6 janvier 2027, à 20 h
    Et que la Ferme du Pré Clair distribue le jeudi à 48 abonnés d'un panier chacun

  Règle: R-01 · À préparer compte les paniers de la distribution qui ne sont pas sautés
    S'applique à : APreparer
    D'après : E-02, Q-01

    Exemple: cinq absents
      Étant donné que 5 abonnés ont sauté le jeudi 7
      Quand le maraîcher regarde quoi préparer
      Alors il lit « Demain, jeudi, préparez 43 paniers » et « 48 abonnés, 5 absents »

    Exemple: un abonné à deux paniers
      Étant donné qu'aucun panier n'est sauté et que la famille Guilbaud en prend 2
      Quand le maraîcher regarde quoi préparer
      Alors il lit « 49 paniers »

  Règle: R-02 · La prochaine distribution est en tête, la suivante de la semaine en dessous
    S'applique à : APreparer
    D'après : bon sens

    Exemple: deux jours de distribution
      Étant donné que la ferme distribue aussi le samedi 9 à 37 abonnés, dont 3 absents
      Quand le maraîcher regarde quoi préparer
      Alors il lit d'abord le jeudi, puis « Samedi : 34 paniers »

    Exemple: un seul jour de distribution
      Étant donné que la ferme ne distribue que le jeudi
      Quand le maraîcher regarde quoi préparer
      Alors il ne voit aucune ligne pour le samedi

  Règle: R-03 · Chaque absence dit qui l'a donnée, la plus récente en haut
    S'applique à : APreparer
    D'après : bon sens

    Exemple: notée par le maraîcher
      Étant donné que le maraîcher a noté Marc Brosseau absent
      Quand il regarde quoi préparer
      Alors il lit « Marc Brosseau » avec « Noté par la ferme »

    Exemple: personne n'est absent
      Étant donné qu'aucun panier n'est sauté
      Quand le maraîcher regarde quoi préparer
      Alors il lit « 48 paniers », « 0 absent » et « Aucun absent pour l'instant. »

  Règle: R-04 · La distribution du jour reste en tête jusqu'à minuit
    S'applique à : APreparer
    D'après : bon sens

    Exemple: le matin même
      Étant donné qu'on est jeudi 7 janvier, à 8 h, et que 5 abonnés ont sauté
      Quand le maraîcher regarde quoi préparer
      Alors il lit « Aujourd'hui, jeudi, préparez 43 paniers »

    Exemple: le lendemain
      Étant donné qu'on est vendredi 8 janvier et que la ferme distribue aussi le samedi
      Quand le maraîcher regarde quoi préparer
      Alors il lit « Demain, samedi » en tête, puis le jeudi 14
