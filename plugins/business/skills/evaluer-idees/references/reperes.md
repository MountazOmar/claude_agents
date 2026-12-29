# Repères pour estimer les ventes d'une idée

Avant d'avoir parlé à un client, personne ne connaît les vrais taux d'une idée. Ces repères donnent un point de départ commun, pour que deux idées vendues de la même façon soient jugées de la même façon. Le script `comparer_idees.py` lit les valeurs de ce bloc et s'en sert quand une idée ne donne pas les siennes :

```yaml
moyens:
  part_temps_vente: {valeur: 0.5, statut: estimé, source: "la moitié du temps pour vendre, l'autre pour le produit et les clients"}
  heures_premiere_version: {valeur: 150, statut: estimé, source: "une première version simple ; sert seulement à l'option --seuils"}

vente:
  visite:
    nom: en visite
    contacts: visites
    contacts_par_client: {valeur: 25, statut: estimé, source: "4 % de ventes, entre les 2 % publiés pour le porte-à-porte [S-007] et ce que donne un rendez-vous en personne [S-008]"}
    heures_par_nouveau_client: {valeur: 10, statut: estimé, source: "25 visites à trois ou quatre par heure, puis 3 heures de démonstration et de mise en route"}
    part_du_segment_par_an: {valeur: 0.04, statut: estimé, source: "chaque prospect visité une fois par an"}
  distance:
    nom: par téléphone et en visio
    contacts: conversations
    contacts_par_client: {valeur: 115, statut: sourcé, source: "4,6 % des conversations donnent un rendez-vous [S-003], et 18,7 % des démonstrations une vente [S-004]"}
    heures_par_nouveau_client: {valeur: 20, statut: estimé, source: "115 conversations à huit par heure, cinq démonstrations de 45 minutes, 2 heures de mise en route"}
    part_du_segment_par_an: {valeur: 0.02, statut: estimé, source: "un peu moins de 1 % par conversation, deux conversations par prospect et par an"}
  libre-service:
    nom: en libre-service
    contacts: visiteurs
    contacts_par_client: {valeur: 250, statut: sourcé, source: "0,4 % des visiteurs : de 0,2 % pour un essai sans carte à 1 % pour un essai avec carte [S-006]"}
    heures_par_nouveau_client: {valeur: 10, statut: estimé, source: "250 visiteurs, à 25 par heure passée à se faire connaître"}
    part_du_segment_par_an: {valeur: 0.02, statut: estimé, source: "aucun chiffre publié ; la plupart des prospects d'un métier ne verront jamais le site"}

# Part des clients qui partent chaque mois, selon le prix mensuel en euros
churn_mensuel:
  - {jusqu_a: 25, valeur: 0.06, statut: sourcé, source: "6,1 % [S-001] ; 5,5 à 6,3 % chez les indépendants [S-002]"}
  - {jusqu_a: 100, valeur: 0.05, statut: estimé, source: "entre les deux valeurs publiées [S-001]"}
  - {jusqu_a: 500, valeur: 0.035, statut: estimé, source: "entre les deux valeurs publiées [S-001]"}
  - {valeur: 0.022, statut: sourcé, source: "médiane au-dessus de 500 $ par mois [S-001]"}
```

`contacts_par_client` dit ce que demande une vente. `part_du_segment_par_an` borne ce qu'un groupe de prospects peut donner : 600 cabinets en libre-service font 12 nouveaux clients par an au mieux, quel que soit le temps passé.

## Ce qu'il faut en savoir

- **Ils servent à comparer, pas à prévoir.** Ils viennent surtout d'éditeurs et d'agences américains ou britanniques, qui vendent des outils de vente et mesurent leurs propres clients. Compte sur un ordre de grandeur, juste à un facteur deux près.
- **Ils décrivent des entreprises déjà lancées.** Un fondateur seul, avec un produit neuf et sans témoignage de client, commence plus bas.
- **Le courriel à froid ne suffit pas.** Un envoi sur 300 donne un rendez-vous (0,34 % [S-005]), donc un client pour environ 1 600 destinataires. Il ouvre la porte à un appel, il ne le remplace pas.
- **Une offre gratuite sans limite fait partir plus de clients** : près de 11 % par mois, contre 5,5 à 6,3 % après un essai [S-002].

## Adapter un repère à une idée

Garde le repère, sauf raison précise. Si tu le remplaces, écris la valeur dans les `chiffres` de l'idée, avec cette raison dans `source`. `heures_par_nouveau_client` et `part_du_segment_par_an` bougent ensemble : deux fois plus de ventes par contact, c'est presque deux fois moins d'heures par client, et deux fois plus de clients dans le même segment.

- **Connaître trois clients potentiels** aide pour les trois premières ventes, pas pour les vingt suivantes. Le critère `acces` en tient déjà compte : ne touche pas au repère. Un réseau entier qui recommande le produit (franchise, association, fédération) est une raison valable.
- **Vendre dans un magasin d'applications** (Shopify, WordPress…) est du libre-service : les visiteurs viennent du magasin. Baisse les heures seulement si la fiche montre que des produits comparables y trouvent des clients.
- **Vendre par un revendeur ou un prescripteur** (comptable, installateur) demande d'abord de convaincre ce partenaire, à distance ou en visite. Prends la façon de vendre qui sert à le convaincre.

## Sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | What Is a Good Customer Churn Rate? (ChartMogul) | https://chartmogul.com/blog/good-customer-churn-rate/ | 2022-02-23 | 2026-12-28 | moyenne : médianes des clients de l'éditeur, relevées de novembre 2021 à janvier 2022 | clients perdus chaque mois, selon le prix |
| S-002 | 7 Key Takeaways from the 2024 State of Independent SaaS Report (Startups For the Rest of Us) | https://www.startupsfortherestofus.com/episodes/episode-721-7-key-takeaways-from-the-2024-state-of-independent-saas-report | 2024-07-09 | 2026-12-28 | moyenne : moyennes citées à l'oral, un peu moins de 700 réponses déclarées | clients perdus chaque mois chez les indépendants |
| S-003 | B2B cold calling statistics 2026: Benchmarks from 175,000+ dials (Belkins) | https://belkins.io/blog/cold-calling-benchmarks | 2026-06-26 | 2026-12-28 | moyenne : appels de 2025 d'une agence de prospection | rendez-vous obtenus par téléphone |
| S-004 | B2B Demo Conversion Statistics 2026 (Visionary Marketing) | https://visionary-marketing.co.uk/blog/b2b-demo-conversion-statistics-2026 | 2026-04 | 2026-12-28 | moyenne : 18 400 démonstrations chez 47 clients d'une agence | ventes après une démonstration |
| S-005 | B2B Cold Email Statistics 2026 (Visionary Marketing) | https://visionary-marketing.co.uk/blog/b2b-cold-email-statistics-2026 | 2026-04 | 2026-12-28 | moyenne : 28 400 prospects chez 47 clients d'une agence | rendez-vous obtenus par courriel |
| S-006 | The SaaS Conversion Report (ChartMogul) | https://chartmogul.com/reports/saas-conversion-report/ | 2026-02-04 | 2026-12-28 | moyenne : 200 éditeurs, chiffres déclarés | visiteurs qui s'inscrivent, puis qui paient |
| S-007 | Sales Canvassing: Hard Work That Pays Off Big (HubSpot) | https://blog.hubspot.com/sales/canvassing-tips | 2025-10-08 | 2026-12-28 | faible : reprend un autre éditeur, sans méthode | ventes en porte-à-porte |
| S-008 | In-Person Sales Generate 3x Higher Conversions (SaaStr) | https://www.saastr.com/in-person-sales-generate-3x-higher-conversions-per-the-cros-of-toast-splunk-brex-and-slice | non datée | 2026-12-28 | faible : témoignages de directeurs commerciaux | ventes après un rendez-vous en personne |
