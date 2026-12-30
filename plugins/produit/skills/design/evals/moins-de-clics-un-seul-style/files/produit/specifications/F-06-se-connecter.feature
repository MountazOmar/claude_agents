# language: fr
Fonctionnalité: F-06 · Se connecter
  Une adresse connue reçoit un lien. Il n'y a pas de mot de passe.

  Règle: R-09 · Une personne ne voit et ne change que les abonnés de sa ferme
    S'applique à : Acces
    D'après : bon sens

    Exemple: le panier d'une autre ferme
      Étant donné que le salarié du Pré Clair est connecté
      Quand il demande un panier d'une autre ferme
      Alors il lit « Page introuvable. »
      Et rien n'est changé

    Exemple: un panier de sa ferme
      Étant donné que le salarié du Pré Clair est connecté
      Quand il coche un panier du Pré Clair
      Alors le panier est retiré

  Règle: R-10 · Un lien de connexion sert une fois, pendant 15 minutes
    S'applique à : Acces
    D'après : Q-10

    Plan du scénario: selon le moment
      Étant donné qu'un lien a été envoyé à 18 h 00
      Quand la personne l'ouvre pour la première fois à <heure>
      Alors elle est <résultat>

      Exemples:
        | heure   | résultat      |
        | 18 h 14 | connectée     |
        | 18 h 16 | non connectée |

    Exemple: le lien déjà utilisé
      Étant donné qu'un lien a déjà servi
      Quand il est ouvert à nouveau
      Alors la personne lit « Ce lien ne marche plus. Demandez-en un nouveau. »

    Exemple: le lien trop vieux
      Étant donné qu'un lien jamais ouvert a plus de 15 minutes
      Quand la personne l'ouvre
      Alors elle lit « Ce lien ne marche plus. Demandez-en un nouveau. »

    Exemple: au bout de 90 jours
      Étant donné qu'une personne s'est connectée il y a 91 jours
      Quand elle ouvre l'outil
      Alors un nouveau lien lui est demandé

  Règle: R-11 · Seule une adresse inscrite pour la ferme reçoit un lien
    S'applique à : Acces
    D'après : Q-04

    Exemple: adresse inconnue
      Quand quelqu'un demande un lien pour « inconnu@example.org »
      Alors aucun courriel ne part
      Et la personne lit « Si cette adresse est connue, un lien vient de partir. »

    Exemple: adresse inscrite
      Quand le salarié inscrit par la ferme demande un lien
      Alors il le reçoit par courriel

    Exemple: un salarié parti
      Étant donné que l'adresse du salarié vient d'être retirée de la ferme
      Quand il ouvre l'outil sur son téléphone resté connecté
      Alors il ne voit plus aucun abonné
