# Première version · Panier Juste

> 2026-11-28 · D'après : entretiens E-01 à E-04, leur synthèse, la stratégie de lancement · Proposition, à décider par le fondateur

## En bref

Le maraîcher voit le mercredi soir combien de paniers préparer. L'abonné prévient par un lien reçu par SMS, sans rien installer. Trois fermes sont engagées depuis les essais de la maquette (maquette/resultats.md). Restent à essayer : le lien des abonnés, et la saisie d'une absence sur l'écran corrigé.

## Ce que vit le client aujourd'hui

Une heure et demie le mercredi soir à relire des messages [E-02]. Quatre paniers préparés pour rien un vendredi, à 14 € l'un [E-01].

## Ce qu'elle contient

<!-- version : remplie par premiere_version.py -->

- **Pour** : Maraîchers de 40 à 100 paniers par semaine, seuls ou à deux, autour de Nantes
- **Promesse** : « Mercredi soir, vous savez combien de paniers préparer, sans relire vos messages »
- **Engagés à s'en servir** : E-01, E-02, E-06

**Verdict : prête à construire.** Des clients l'attendent, chaque fonction a sa preuve et l'ensemble tient dans ton temps.

**Ce que le client doit pouvoir faire du début à la fin**

| Étape | Ce qui la fait passer |
|---|---|
| P-1 · L'abonné dit qu'il ne prendra pas son panier cette semaine | F-02, F-03 |
| P-2 · Le maraîcher sait combien de paniers préparer | F-01, F-03 |
| P-3 · Chaque panier retiré est coché, au point de retrait | F-04 |
| P-4 · L'abonné qui a oublié son panier est prévenu | F-05 (à la main) |
| P-5 · Les légumes des paniers sautés sont vendus au marché | F-10 (à la main) |

**Ce qu'on construit, dans cet ordre**

| Fonction | Étapes | Preuve | Pourquoi | Heures |
|---|---|---|---|---|
| F-01 · Voir combien de paniers préparer, et qui saute cette semaine | P-2 | E-01, E-02, E-06 | c'est le nombre que cherche E-02 le mercredi soir | 6 à 12 |
| F-02 · Dire « pas cette semaine » depuis un lien reçu par SMS, sans rien installer | P-1 | E-01, E-03 | les absences arrivent trop tard, et les abonnés d'E-03 n'installeront rien | 8 à 14 |
| F-03 · Noter soi-même une absence dite au marché | P-1, P-2 | E-02 | une partie des absences arrive de vive voix | 2 à 4 |
| F-04 · Cocher un panier retiré, sur un téléphone | P-3 | E-02 | samedi, personne ne savait si l'absence de deux familles était prévue | 4 à 8 |
| F-06 · Se connecter (avec une connexion par lien envoyé par courriel) | — | indispensable | chaque ferme ne voit que ses abonnés | 2 à 4 |

Total : **22 à 42 h**, une estimation à corriger dès la première fonction livrée. Avec 8 h par semaine, moins 50 % pour les clients, il reste 4 h pour construire : **6 à 11 semaines**, pour une limite de 12. Compte sur la plus longue. En commençant le 11 janvier 2027, un client l'a entre les mains entre le 22 février 2027 et le 29 mars 2027. Avec le test, tu as ta réponse au bout de 11 à 16 semaines.

**Ce qui se fait à la main au début**

| Fonction | Comment | Preuve | Pourquoi |
|---|---|---|---|
| F-05 · Prévenir celui qui a oublié son panier | l'outil écrit le SMS, le maraîcher l'envoie depuis son téléphone | E-03 | un à deux par semaine, le SMS tout prêt suffit |
| F-10 · Vendre les légumes des paniers sautés | le maraîcher, comme aujourd'hui, sur son étal | E-01 | ils vont déjà au marché, l'outil n'y change rien |
| F-11 · Entrer les abonnés d'une ferme | le fondateur, à partir de la liste de la ferme, avec un petit script | indispensable | sans abonnés, il n'y a rien à compter |

**Ce qui attend**

| Fonction | Pourquoi | Elle revient si… | Heures |
|---|---|---|---|
| F-07 · Payer son abonnement en ligne | les abonnés paient au trimestre, et personne ne s'en plaint | 2 fermes du pilote le demandent | 20 à 40 |
| F-08 · Reporter un panier sauté à la semaine suivante | chaque ferme a sa règle, on commence par les compter | 2 fermes du pilote le font déjà à la main | 6 à 12 |

**Ce qu'on ne fera pas**

| Fonction | Pourquoi |
|---|---|
| F-09 · Recettes de la semaine | aucun maraîcher n'en a parlé |

**Le test qui décide** (5 semaines, avec les fermes E-01, E-02 et E-06)

- Réussi si 2 fermes sur 3 préparent leurs paniers avec l'outil 4 semaines de suite, puis paient 19 € le mois suivant.
- Sinon : je retourne voir comment elles comptent avant d'ajouter quoi que ce soit.

<!-- fin de la version -->

## Les choix qui se discutent

- **Le lien par SMS** porte tout le reste. Si les abonnés ne s'en servent pas, le maraîcher recompte comme avant.
- **Le paiement en ligne** attend : personne ne s'est plaint du virement au trimestre [E-04].

## Les premières séances

F-06 peut commencer. F-01 attend la décision sur les paniers reportés (Q-01), F-04 la réponse sur le réseau (Q-05). F-02 attend l'essai du SMS par deux ou trois abonnés, F-03 un nouvel essai de l'écran corrigé.

## Ce qui peut la faire échouer

- **Les abonnés n'utilisent pas le lien.** Essai : montrer le SMS et la page à deux ou trois d'entre eux.
- **Le point de retrait est tenu par quelqu'un d'autre** que le maraîcher [E-02]. Essai : lui faire cocher des paniers sur la maquette.

## À décider

1. F-08 (report des paniers sautés) : E-01 et E-06 le font déjà à la main, sa condition de retour est remplie. Avec elle, le total passe de 22 à 42 h à 28 à 54 h, et le haut de la fourchette dépasse la limite de 12 semaines. Je recommande de la laisser attendre le test.
