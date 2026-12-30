# language: fr
Fonctionnalité: F-04 · Cocher un panier retiré, sur un téléphone
  La personne au point de retrait coche chaque panier qui part, et voit ce qui reste.
  Interface : « retirés », visible sans rien toucher (M-04)
  Interface : « Toucher quand le panier part », 1 clic au plus (M-01, M-03)
  Interface : « Annuler », 1 clic au plus (M-01)

  Contexte:
    Étant donné qu'on est samedi 9 janvier 2027, à 11 h
    Et que 34 paniers sont à retirer, 3 abonnés sont absents et 32 paniers sont partis

  Règle: R-05 · Seuls les paniers à préparer se cochent, les absents sont listés à part
    S'applique à : Retraits, CocherRetrait
    D'après : E-02, Q-06

    Exemple: les absents prévus
      Quand le salarié ouvre les retraits
      Alors il lit « Il reste à retirer 2 paniers » et « 32 paniers retirés sur 34 »
      Et Hélène Praud est sous « Absents prévus : 3 », sans case à cocher

    Exemple: un absent se présente
      Étant donné qu'Hélène Praud est annoncée absente
      Quand elle arrive au point de retrait
      Alors le salarié n'a pas de case à cocher pour elle

  Règle: R-06 · Cocher un panier le retire de ce qui reste, une seule fois
    S'applique à : CocherRetrait
    D'après : E-02, Q-05

    Exemple: un panier part
      Quand le salarié coche la famille Caillaud
      Alors il lit « Il reste à retirer 1 panier » et « 33 paniers retirés sur 34 »

    Exemple: deux téléphones cochent le même panier
      Étant donné que la maraîchère vient de cocher la famille Caillaud
      Quand le salarié la coche aussi
      Alors le panier est retiré une seule fois, et il lit « Il reste à retirer 1 panier »

    Exemple: pas de réseau
      Étant donné que le téléphone n'a pas de réseau
      Quand le salarié coche la famille Caillaud
      Alors elle n'est pas cochée
      Et il lit « Pas de réseau : ce panier n'est pas coché. Réessayez. »

    Exemple: un foyer à deux paniers
      Étant donné que la famille Caillaud prend 2 paniers et qu'il en reste 3
      Quand le salarié coche la famille Caillaud, marquée « 2 paniers »
      Alors il lit « Il reste à retirer 1 panier »

  Règle: R-07 · Une coche se défait tant qu'on est le jour de la distribution
    S'applique à : DecocherRetrait
    D'après : bon sens

    Exemple: coché par erreur
      Étant donné que Julien Pasquier, coché par erreur, est sous « Partis » avec deux autres cochés après lui
      Quand le salarié touche son nom sous « Partis »
      Alors Julien Pasquier est de nouveau sous « Pas encore venus »

    Exemple: le lendemain
      Étant donné qu'on est dimanche 10 janvier
      Quand le salarié regarde le retrait du samedi 9
      Alors aucune coche ne peut être défaite

  Règle: R-08 · Les retraits ne s'ouvrent que le jour d'une distribution
    S'applique à : Retraits, CocherRetrait
    D'après : bon sens

    Exemple: un mercredi
      Étant donné qu'on est mercredi 6 janvier
      Quand le maraîcher ouvre les retraits
      Alors il lit « Pas de retrait aujourd'hui. Prochain : jeudi 7 janvier. »

    Exemple: le jour même
      Étant donné qu'on est jeudi 7 janvier
      Quand le maraîcher ouvre les retraits
      Alors il voit les paniers du jeudi à cocher
