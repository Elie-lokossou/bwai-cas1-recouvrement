# Fiche IA — Cas 1 Recouvrement automatique

## Où est l'IA, où elle n'est pas

| Fonction | Approche | Pourquoi |
|---|---|---|
| Soldes, retards, priorités | **Calcul déterministe** (aucune IA) | L'argent exige des chiffres vérifiables et rejouables ; une erreur de modèle ici serait une faute métier |
| Classement des créances | Formule explicite : score = solde × retard | Explicable au jury et au comptable, en une phrase |
| Rédaction des relances | **Gabarits gradués** (3 niveaux de ton) | Ton contrôlé, jamais agressif, aucun risque d'hallucination sur un montant |
| Litiges et gros montants | **Escalade humaine systématique** | Une contestation est une relation commerciale, pas un calcul |

## Évaluation

7 tests automatisés couvrent les règles métier (soldes partiels, seuils J+3/J+7/J+15, escalades, anti-double-relance, ordre de priorité). Sur le portefeuille fictif : 100 % des litiges escaladés, 0 double relance sur générations répétées, 0 relance sur facture payée.

## Erreurs possibles et garde-fous

- **Paiement non enregistré** → le solde resterait faux. Garde-fou : le journal affiche chaque calcul (montant − paiements = solde), l'erreur est visible et corrigeable.
- **Contestation non déclarée** → une relance partirait sur un litige. Garde-fou : dès qu'une contestation est enregistrée, la facture sort du circuit automatique immédiatement.
- **Ton inadapté** → gabarits relus, escalade dès 500 000 FCFA, l'humain peut toujours reprendre la main.

## Limites

Pas de prédiction de probabilité de paiement (choix assumé : explicabilité d'abord) ; pas de génération libre de texte ; canal simulé dans le prototype, branchement réel soumis aux consentements clients.
