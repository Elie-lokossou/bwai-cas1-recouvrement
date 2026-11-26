# Dossier complet — BWAI 2026, Cas 1 : Recouvrement automatique des factures impayées

Ce document rassemble toutes les informations du hackathon et du projet, pour concevoir l'interface et présenter au jury sans rien oublier.

## 1. Le hackathon BWAI 2026

- **Nom** : BWAI — Benin Workshop on Artificial Intelligence, 6ᵉ édition, à l'IFRI-UAC.
- **Thème** : « Facturation et recouvrement clients » pour les PME béninoises.
- **Finale (pitch + évaluation)** : jeudi 26 novembre 2026, 13 h 45 – 16 h 00.
- **Remise des prix** : vendredi 27 novembre 2026, 11 h 15 – 12 h 30.
- **Équipes** : 3 à 5 membres, pluridisciplinaires, 1 référent, 1 équipe par personne, **un seul cas** traité.
- **Contraintes du TDR** : données fictives uniquement, paiements et messages simulés, aucun bonus pour traiter les deux cas, pour une interface élaborée ou pour un modèle payant.
- **Inscription** : https://bwai-ifri-uac.bj/hackathon/inscription (nom d'équipe + nom, prénoms, e-mail de chaque membre ; référent désigné).

## 2. Les deux cas du TDR

- **Cas 1 — Recouvrement automatique des factures impayées (notre choix)** : importer un portefeuille (clients, factures, paiements, contestations), calculer les soldes et retards de façon déterministe, produire une liste priorisée des créances, générer des relances graduées et courtoises sur canal simulé, escalader vers un humain pour les litiges et les gros montants, ne jamais relancer deux fois.
- **Cas 2 — Automatisation de la facturation** : produire une facture depuis une seule entrée (PDF de devis, photo de commande, message texte), sans jamais inventer un champ manquant, totaux déterministes, revue humaine des anomalies, corrections par avoir uniquement. Non traité (le TDR ne récompense pas le double cas).

## 3. Barème (sur 100)

| Critère | Points | Ce que le jury regarde |
|---|---|---|
| Fiabilité métier | 25 | Soldes justes, retards justes, aucune double relance |
| Qualité technique / reproductibilité | 20 | Code propre, mêmes données = mêmes résultats |
| Utilité | 15 | Réponse à un vrai problème de PME béninoise |
| Automatisation / IA | 15 | Automatisation utile, IA maîtrisée et honnête |
| Sécurité | 15 | Journal d'audit, escalade humaine, pas d'envoi incontrôlé |
| Présentation | 10 | Démo claire, pitch net |

## 4. Livrables demandés et leur état

| Livrable | État | Emplacement |
|---|---|---|
| Prototype exécutable | Fait, testé (7 tests OK) | `src/moteur.py`, `web/index.html` |
| Dépôt source | Fait, en ligne | https://github.com/Elie-lokossou/bwai-cas1-recouvrement |
| README | Fait | `README.md` |
| Rapport 3-5 pages | Fait (Markdown + PDF) | `docs/Rapport.md`, `docs/Rapport-BWAI-Cas1.pdf` |
| Fiche IA | Fait | `docs/Fiche-IA.md` |
| Vidéo démo 2-3 min | Faite (1 min 17, allongeable) | `demo/Video-Demo-BWAI-Cas1.mp4` |
| Slides de pitch | Fait (6 slides Figma) | https://www.figma.com/slides/ceKwOfr0VpRTRZPKYjmOvP |

## 5. Le projet en une phrase

La machine calcule et propose, l'humain garde les cas sensibles, et tout est traçable : aucun client relancé deux fois, aucun litige automatisé.

## 6. Règles métier (le cœur, toutes testées)

| Règle | Valeur exacte |
|---|---|
| Solde d'une facture | montant − paiements reçus |
| Retard | jours entre l'échéance et aujourd'hui, jamais négatif, 0 si payée |
| Score de priorité | **solde × jours de retard** (formule affichée à l'écran) |
| Relance niveau 1 | retard ≥ 3 jours : rappel courtois |
| Relance niveau 2 | retard ≥ 7 jours : relance ferme et polie |
| Relance niveau 3 | retard ≥ 15 jours : proposition d'échéancier en 3 fois |
| Escalade humaine | contestation (litige), ou solde ≥ 500 000 FCFA |
| Anti-double-relance | un couple (facture, niveau) déjà envoyé ne repart jamais |

## 7. Données de démonstration (fictives)

- 8 clients PME (Cotonou, Calavi, Porto-Novo, Parakou), canaux WhatsApp ou SMS.
- 12 factures, 4 paiements (dont des partiels), 1 contestation.
- Date de référence : 26 novembre 2026.
- Résultats : **1 705 000 FCFA** à recouvrer, **10 factures** en retard, **2 escalades** humaines.
- Cas d'école à montrer : F-104 contestée (320 000 FCFA, 30 jours) → escalade, zéro envoi automatique ; F-108 (610 000 FCFA) → escalade montant ; F-102 (140 000 FCFA, 22 jours) → relance niveau 3, puis paiement simulé → solde zéro.

## 8. Base pour concevoir l'interface (direction pensée)

### Écrans à prévoir

1. **Vue d'ensemble** : 4 indicateurs (total à recouvrer, factures en retard, escalades humaines, relances envoyées).
2. **Liste priorisée** : tableau trié par score décroissant ; colonnes facture, client, solde, retard, score, statut, prochaine action. La formule du score reste visible sous le tableau.
3. **Relances** : les messages générés, par niveau, avec le canal (WhatsApp/SMS simulé) et le client.
4. **Journal d'audit** : chaque calcul, relance et escalade, horodaté.

### États d'une facture (à distinguer visuellement)

- **À échéance** : pas encore de retard, action « surveiller ».
- **En retard** : niveau de relance 1, 2 ou 3 selon le retard.
- **En litige** : escalade humaine immédiate, jamais de relance automatique.
- **Montant élevé** : escalade humaine (seuil 500 000 FCFA).
- **Payée** : solde zéro, aucune action.

### Actions de l'utilisateur

- « Générer les relances dues » : envoie (simulé) uniquement les niveaux pas encore envoyés.
- « Simuler un paiement » : solde une facture et la retire des relances.
- Toute action écrit une ligne dans le journal d'audit.

### Contraintes de conception

- L'utilisateur type est un commerçant sur téléphone bas de gamme, en plein soleil, 3 secondes d'attention : chiffres gros, statuts lisibles d'un coup d'œil, une seule action principale par écran.
- Le score doit toujours montrer sa formule : la confiance vient de l'explication, pas du chiffre seul.
- Les escalades humaines doivent sauter aux yeux : ce sont les seuls cas où l'humain doit agir.

## 9. Pitch (60 secondes)

« Les PME béninoises perdent de l'argent parce qu'elles relancent au hasard. Notre système calcule chaque solde, classe les créances par priorité avec une formule simple et affichée, envoie des relances graduées et courtoises, et passe la main à un humain dès qu'il y a un litige ou un gros montant. Aucune double relance, et un journal qui prouve chaque décision. C'est le recouvrement, sans abîmer la relation client. »

## 10. Scénario de démo (2-3 minutes)

1. Le problème : 12 factures, par qui commencer ?
2. La liste priorisée : 1 705 000 FCFA, score = solde × retard.
3. Les relances : 3 niveaux de ton, recliquer ne renvoie rien (anti-double-relance).
4. L'humain garde la main : F-104 contestée, F-108 gros montant, journal d'audit.
5. Le paiement simulé : F-102 tombe à zéro. Clôture : « Aucun client relancé deux fois, aucun litige automatisé, tout est vérifiable. »
