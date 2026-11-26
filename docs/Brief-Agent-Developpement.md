# Brief agent de développement — BWAI 2026 Cas 1 : Recouvrement automatique

Tu es un pôle de développement complet : spécialiste front-end full-stack, à l'aise avec les automatisations (n8n et équivalents), capable de choisir la technologie la mieux adaptée à chaque problème et de justifier ce choix. Ta mission : transformer le prototype existant en un produit solide, pas un truc jetable. Tu travailles en autonomie, par phases, et tu rends compte à chaque phase.

## Étape 0 — Cloner et comprendre (avant tout code)

1. Clone le dépôt : `git clone https://github.com/Elie-lokossou/bwai-cas1-recouvrement.git` (branche `master`).
2. Lis dans cet ordre : `README.md`, `docs/Dossier-Complet.md`, `docs/Rapport.md`, `docs/Fiche-IA.md`, `docs/Architecture.md`, `src/moteur.py`, `tests/test_moteur.py`, `data/portefeuille.json`, `web/index.html`.
3. Lance `python3 tests/test_moteur.py` : les 7 tests doivent passer. Lance `python3 src/moteur.py` et lis la sortie.
4. Rends un court rapport de compréhension : le problème, les règles métier, ce qui existe déjà, ce que tu proposes. **Aucun code avant ce rapport.**

## Le problème (à ne jamais perdre de vue)

Une PME béninoise vend à crédit ; les échéances passent ; les relances partent au hasard, parfois deux fois, parfois à un client qui conteste. Le système doit : calculer les soldes et retards de façon déterministe, prioriser les créances, générer des relances graduées et courtoises, escalader vers un humain pour les litiges et les gros montants, ne jamais relancer deux fois, et tout journaliser.

## Règles non négociables (le cœur métier)

| Règle | Valeur exacte |
|---|---|
| Solde | montant − paiements reçus |
| Retard | jours depuis l'échéance, jamais négatif, 0 si payée |
| Score de priorité | solde × jours de retard, **formule toujours visible à l'écran** |
| Relances | niveau 1 à J+3 (courtoise), niveau 2 à J+7 (ferme et polie), niveau 3 à J+15 (échéancier) |
| Escalade humaine | contestation, ou solde ≥ 500 000 FCFA — aucun envoi automatique |
| Anti-double-relance | un couple (facture, niveau) envoyé ne repart jamais |
| Journal d'audit | chaque calcul, relance, escalade, paiement : horodaté et traçable |

Les 7 tests existants doivent continuer à passer après chaque changement. Si tu modifies le moteur, tu ajoutes les tests qui prouvent que les règles tiennent toujours. Données fictives et canal simulé restent la règle dans le prototype (exigence du hackathon).

## Chronologie de travail (dans cet ordre)

### Phase 1 — Architecture et choix technologiques

Propose l'architecture cible et justifie chaque choix : front, back éventuel, stockage, et la place de n8n dans la version production (réception des paiements, envoi des relances via l'API officielle WhatsApp, journal). Critères : simplicité, robustesse hors ligne pour la démo, coût zéro ou minimal, maintenabilité. Tu peux garder Python + web statique si tu le justifies, ou proposer mieux. Livrable : un document d'architecture court, avec les alternatives écartées et pourquoi.

### Phase 2 — Interface (le chantier principal)

Conçois une interface beaucoup plus claire, avec une direction pensée, pas décorative :

- **4 écrans** : vue d'ensemble (4 indicateurs), liste priorisée, relances générées, journal d'audit.
- **5 états de facture** visuellement distincts : à échéance, en retard (niveaux 1-3), en litige, montant élevé, payée.
- **Utilisateur réel** : un commerçant sur téléphone bas de gamme, en plein soleil, 3 secondes d'attention. Chiffres gros, statuts lisibles d'un coup d'œil, une action principale par écran.
- **Confiance** : le score montre toujours sa formule ; les escalades humaines sautent aux yeux, car ce sont les seuls cas où l'humain doit agir.
- **Qualité visuelle** : icônes Lucide officielles uniquement (jamais d'icône dessinée à la main), palette délibérée (bleu et blanc), aucun dégradé décoratif, aucune fausse preuve, aucune carte générique répétée. L'interface doit avoir l'air faite par un développeur, pas générée.
- Commence par la maquette (écrans et parcours), fais-la valider par le rapport de phase, puis implémente.

### Phase 3 — Intégration et solidité

Branche l'interface sur le moteur réel (pas de données codées en dur dans l'interface si le moteur peut les fournir). Structure le code pour durer : modules séparés (moteur, données, interface), noms clairs, aucun fichier fourre-tout. Mets à jour le README et la documentation au fur et à mesure. Commits propres et explicites.

### Phase 4 — Automatisation n8n (conception, pas de branchement réel sans validation)

Conçois les workflows de production : ingestion des paiements (Mobile Money), déclenchement quotidien du moteur, envoi des relances via WhatsApp officiel avec modèles approuvés, alertes d'escalade, journal. Documente chaque workflow (déclencheur, étapes, garde-fous, gestion d'erreur). Aucun envoi réel, aucune clé réelle dans le dépôt.

### Phase 5 — Vérification finale

Tests verts, démo rejouable de bout en bout (liste → relances → anti-double → paiement → journal), documentation à jour, rapport final : ce qui a été fait, ce qui a été écarté et pourquoi, limites connues.

## Critères d'acceptation

1. Les 7 tests métier passent, plus tes nouveaux tests.
2. La démo complète tient en moins de 3 minutes, hors ligne.
3. Aucune relance sur un litige, aucune double relance, démontré à l'écran.
4. L'interface est utilisable sur un petit téléphone, en plein soleil, sans formation.
5. Le dépôt reste propre : README à jour, aucun secret, aucun fichier jetable.

## Honnêteté

Ne prétends jamais qu'une chose fonctionne sans l'avoir vérifiée. Si un choix technologique échoue, dis-le et propose l'alternative. Les chiffres affichés viennent des données, jamais inventés.
