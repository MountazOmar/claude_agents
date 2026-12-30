# Première version · Salon Pro

> 2026-12-19 · D'après : les entretiens E-05 à E-07 · Décidée par le fondateur

## En bref

Les demandes reçues par message arrivent dans un agenda que toute l'équipe lit sur son téléphone. Trois salons l'attendent. Elle tient tout juste dans les seize semaines que tu t'es données, sans marge. L'acompte en ligne attend.

## Ce que vit le client aujourd'hui

Chez E-05, sept rendez-vous sur dix arrivent en messages Instagram, recopiés dans un agenda papier. E-07 en a recopié onze en une soirée. Son équipe photographie le cahier le matin, « et à midi il est déjà faux ». E-06 paie 35 € par mois pour un logiciel que ses coiffeuses n'arrivent pas à utiliser.

## Ce qu'elle contient
<!-- version : remplie par premiere_version.py -->

- **Pour** : Salons de coiffure de 3 à 6 personnes, à Gand et à Anvers
- **Promesse** : « Les demandes reçues par message vont droit dans un agenda que toute l'équipe sait lire »
- **Engagés à s'en servir** : E-05, E-06, E-07

**Verdict : prête à construire.** Des clients l'attendent, chaque fonction a sa preuve et l'ensemble tient dans ton temps.

**Ce que le client doit pouvoir faire du début à la fin**

| Étape | Ce qui la fait passer |
|---|---|
| P-1 · La cliente demande un rendez-vous par message | F-03 |
| P-2 · Elle choisit une heure libre | F-03 |
| P-3 · Toute l'équipe voit sa journée | F-01, F-04 |
| P-4 · La cliente est rappelée la veille | F-06 (à la main) |

**Ce qu'on construit, dans cet ordre**

| Fonction | Étapes | Preuve | Pourquoi | Heures |
|---|---|---|---|---|
| F-01 · Voir la journée de toute l'équipe, sur un téléphone | P-3 | E-06, E-07 | l'équipe d'E-06 n'utilise pas son logiciel, celle d'E-07 photographie un cahier | 10 à 16 |
| F-02 · Se connecter (avec une connexion par lien envoyé par courriel) | — | indispensable | chaque salon ne voit que ses rendez-vous | 2 à 5 |
| F-03 · Répondre à un message par un lien où la cliente choisit son heure | P-1, P-2 | E-05, E-07 | c'est la condition posée par E-05, et ce qu'E-07 recopie le soir | 10 à 16 |
| F-04 · Ajouter, déplacer ou annuler un rendez-vous à la main | P-3 | E-05 | trois rendez-vous sur dix n'arrivent pas par message | 6 à 12 |
| F-05 · Compter les rendez-vous pris par lien et les absences | — | indispensable | le test se lit dans ces deux nombres | 1 à 3 |

Total : **29 à 52 h**, une estimation à corriger dès la première fonction livrée. Avec 6 h par semaine, moins 40 % pour les clients, il reste 3,6 h pour construire : **9 à 15 semaines**, pour une limite de 16. Compte sur la plus longue. En commençant le 9 janvier 2027, un client l'a entre les mains entre le 13 mars 2027 et le 24 avril 2027. Avec le test, tu as ta réponse au bout de 17 à 23 semaines.

**Ce qui se fait à la main au début**

| Fonction | Comment | Preuve | Pourquoi |
|---|---|---|---|
| F-06 · Rappeler la cliente la veille | la gérante copie le message depuis l'agenda, le soir | E-05 | les gérantes envoient déjà leurs messages, l'outil leur donne le texte |

**Ce qui attend**

| Fonction | Pourquoi | Elle revient si… | Heures |
|---|---|---|---|
| F-07 · Acompte à la réservation | aucun des trois salons du pilote ne l'a demandé | 2 salons du pilote gardent plus d'une absence par semaine | 16 à 30 |
| F-08 · Application mobile | un site bien affiché sur un téléphone suffit | une équipe cesse de s'en servir à cause du site | 60 à 120 |

**Ce qu'on ne fera pas**

| Fonction | Pourquoi |
|---|---|
| F-09 · Programme de fidélité | aucun des salons interrogés n'en a parlé |

**Le test qui décide** (8 semaines, avec les salons E-05, E-06 et E-07)

- Réussi si 2 salons sur 3 y tiennent tout leur agenda pendant 4 semaines, puis paient 39 € le mois suivant.
- Sinon : je montre ce qui a bloqué à cinq autres salons avant de continuer.

<!-- fin de la version -->

## Les choix qui se discutent

- **L'acompte en ligne (F-07) attend.** Aucun des trois salons du pilote ne l'a demandé, et il prendrait à lui seul jusqu'à huit semaines de plus.
- **Le rappel de la veille (F-06) reste à la main.** Les gérantes l'envoient déjà ; l'outil leur prépare le texte.

## Les premières séances

1. L'agenda d'une journée, avec les vrais prénoms de l'équipe d'E-06, à lui montrer le jour même.
2. La connexion, puis l'ajout d'un rendez-vous.

## Ce qui peut la faire échouer

- **Usage** : une équipe qui garde son cahier à côté. Demander à E-07 de le ranger pendant une semaine, dès que F-01 marche.
- **Technique** : une panne un mardi. L'agenda du jour part chaque matin par courriel.
