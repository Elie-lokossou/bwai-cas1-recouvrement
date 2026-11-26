# Architecture — Cas 1 Recouvrement automatique

## Vue d'ensemble (5 blocs)

```text
[1 Portefeuille]        clients, factures, paiements, contestations (JSON fictif)
        |
[2 Moteur déterministe] solde = montant - paiements
                        retard = aujourd'hui - échéance (min 0)
                        score = solde x retard
        |
[3 Liste priorisée]     tri par score, statut, prochaine action
        |
[4 Relances graduées]   J+3 courtoise / J+7 ferme / J+15 échéancier
                        anti-double-relance : (facture, niveau) déjà envoyé = ignoré
                        litige ou solde >= 500 000 FCFA -> escalade humaine
        |
[5 Journal d'audit]     chaque calcul, relance, escalade : horodaté et traçable
```

## Règles métier (toutes testées)

| Règle | Valeur |
|---|---|
| Solde | montant − paiements reçus |
| Retard | jours depuis l'échéance, jamais négatif, 0 si payée |
| Score de priorité | solde × retard |
| Relance niveau 1 / 2 / 3 | retard ≥ 3 / 7 / 15 jours |
| Escalade humaine | contestation, ou solde ≥ 500 000 FCFA |
| Anti-double-relance | un niveau envoyé ne repart jamais |

## Stack

Python 3 (bibliothèque standard uniquement) pour le moteur et les tests ; HTML/CSS/JS statique pour la démo. Aucune dépendance payante, aucune clé API : le prototype tourne hors ligne, ce qui rend la démo robuste en salle.

## Implications (ce que le système change pour une PME)

- **Trésorerie** : on relance d'abord les créances qui pèsent le plus (montant × ancienneté), pas au hasard.
- **Relation client** : ton gradué et courtois, jamais deux relances identiques, jamais de relance sur un litige.
- **Confiance** : le journal d'audit permet de répondre à « pourquoi ce client a-t-il été relancé ? » en une ligne.
- **Charge de travail** : l'humain ne traite que les cas sensibles (litiges, gros montants) au lieu de tout le portefeuille.
