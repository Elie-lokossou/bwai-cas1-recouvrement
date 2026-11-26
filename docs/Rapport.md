# Rapport — Recouvrement automatique des factures impayées (BWAI 2026, Cas 1)

## 1. Contexte et problème

Les PME béninoises vendent souvent à crédit : livraison aujourd'hui, paiement à 7 ou 14 jours. Quand l'échéance passe, le suivi est manuel : un cahier, des appels au hasard, des relances oubliées ou répétées. Trois douleurs reviennent : on ne sait pas **par quel client commencer**, on relance parfois **deux fois** le même client, et on relance parfois un client qui **conteste** la livraison, ce qui dégrade la relation. Le Cas 1 du TDR demande un système de recouvrement automatique fiable : soldes et retards déterministes, liste priorisée, relances graduées et courtoises sur canal simulé, escalade humaine obligatoire pour les litiges et les gros montants, aucune double relance.

## 2. Solution proposée

Notre prototype tient en une phrase : **la machine calcule et propose, l'humain garde les cas sensibles, et tout est traçable.**

- **Portefeuille** : clients, factures, paiements (y compris partiels) et contestations, importés depuis un fichier structuré.
- **Moteur déterministe** : pour chaque facture, solde = montant − paiements reçus ; retard = jours entre l'échéance et aujourd'hui ; score de priorité = solde × retard. Aucune boîte noire : la formule est affichée à côté de chaque score et le calcul est rejouable à l'identique.
- **Liste priorisée** : les créances triées par score décroissant, avec statut (à échéance, en retard, en litige, montant élevé, payée) et prochaine action.
- **Relances graduées** sur canal simulé (WhatsApp/SMS) : niveau 1 à J+3 (rappel courtois), niveau 2 à J+7 (relance ferme et polie), niveau 3 à J+15 (proposition d'échéancier en 3 fois). Le ton monte graduellement, jamais agressif.
- **Anti-double-relance** : le système mémorise chaque (facture, niveau) envoyé ; un niveau déjà parti ne repart jamais, même si on relance le moteur.
- **Escalade humaine** : une facture contestée ou un solde ≥ 500 000 FCFA sort immédiatement du circuit automatique et est signalé à un humain, avec le motif.
- **Journal d'audit** : chaque calcul, chaque relance, chaque escalade est horodaté. C'est la pièce qui rend le système vérifiable par un comptable ou un jury.

## 3. Réalisation technique

Prototype en Python sans dépendance payante (`src/moteur.py`), données fictives dans `data/portefeuille.json` (8 clients, 12 factures, 4 paiements dont des partiels, 1 contestation). Une interface web statique (`web/index.html`) présente la liste priorisée, génère les relances et simule un paiement Mobile Money qui fait tomber un solde à zéro. Sept tests automatisés (`tests/test_moteur.py`) vérifient les règles métier : solde avec paiement partiel, facture payée, escalade sur litige sans relance, escalade sur montant élevé, ordre de priorité, seuils de relance, anti-double-relance. Tout est reproductible : mêmes données, mêmes résultats.

## 4. Résultats sur le portefeuille de démonstration

À la date de référence du 26 novembre 2026 : 1 705 000 FCFA à recouvrer, 10 factures en retard. La facture F-104 (320 000 FCFA, 30 jours de retard) est contestée : elle part en escalade humaine, aucune relance automatique. La facture F-108 (610 000 FCFA) dépasse le seuil : escalade humaine également. Les autres créances reçoivent le niveau de relance correspondant à leur retard, et une deuxième génération ne renvoie rien : l'anti-double-relance tient. Un paiement simulé de 140 000 FCFA solde F-102, qui disparaît de la liste.

## 5. Sécurité et limites

Sécurité : aucun envoi automatique sur litige ou gros montant ; journal d'audit complet ; données fictives et canal simulé dans ce prototype. Limites assumées : le score solde × retard est volontairement simple et explicable plutôt que « intelligent » ; les modèles de messages sont des gabarits, pas de la génération libre ; le branchement réel (WhatsApp Business, Mobile Money) exigerait les autorisations et consentements des clients. Ces limites sont des choix de fiabilité, alignés sur le barème : fiabilité métier et sécurité pèsent 40 points sur 100.

## 6. Perspectives

Branchement WhatsApp Business officiel, synchronisation Mobile Money pour solder automatiquement, échéanciers suivis dans le portefeuille, et tableau de bord du taux de recouvrement par niveau de relance.
