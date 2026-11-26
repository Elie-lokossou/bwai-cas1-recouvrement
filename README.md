# Recouvrement automatique des factures impayées — BWAI 2026, Cas 1

Prototype exécutable du Cas 1 du hackathon BWAI 2026 (Benin Workshop on Artificial Intelligence, IFRI-UAC) : aider une PME béninoise à recouvrer ses factures impayées sans relancer deux fois le même client et sans jamais automatiser un litige.

## Le problème

Une PME vend à crédit, les échéances passent, et personne ne sait par quel client commencer. Les relances partent au hasard, parfois deux fois, parfois à un client qui conteste la livraison. Résultat : trésorerie bloquée et relations commerciales abîmées.

## La solution en 5 blocs

1. **Portefeuille** — clients, factures, paiements, contestations (données fictives, `data/portefeuille.json`).
2. **Moteur déterministe** — solde = montant − paiements ; retard = jours depuis l'échéance ; **score de priorité = solde × retard**, formule affichée et rejouable.
3. **Liste priorisée** — les créances triées par score, avec statut et prochaine action.
4. **Relances graduées (canal simulé)** — J+3 rappel courtois, J+7 relance ferme et polie, J+15 proposition d'échéancier. **Anti-double-relance** : un niveau déjà envoyé ne repart jamais.
5. **Escalade humaine + journal d'audit** — litige ou solde ≥ 500 000 FCFA : un humain prend la main, aucun envoi automatique. Chaque calcul et chaque décision est journalisé.

## Lancer le prototype

```bash
python3 src/moteur.py        # liste priorisée + relances + journal, en console
python3 tests/test_moteur.py # 7 tests des règles métier
```

Démo visuelle : ouvrir `web/index.html` dans un navigateur (aucune installation). Boutons : « Générer les relances dues » et « Simuler un paiement ».

## Structure du dépôt

```text
data/portefeuille.json   données fictives (8 clients, 12 factures, paiements, 1 contestation)
src/moteur.py            moteur déterministe + relances + journal
tests/test_moteur.py     tests des règles métier
web/index.html           interface de démonstration
docs/                    rapport, fiche IA, architecture, scénario démo, pitch
```

## Conformité au TDR

Données 100 % fictives, paiements et messages simulés, un seul cas traité, aucun modèle payant. Livrables : prototype exécutable, ce dépôt, rapport 3-5 pages (`docs/Rapport.md`), fiche IA (`docs/Fiche-IA.md`), scénario de démo vidéo 2-3 min (`docs/Scenario-Demo.md`).
