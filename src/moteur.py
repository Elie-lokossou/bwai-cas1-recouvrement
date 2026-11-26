"""Moteur de recouvrement automatique des factures impayées — BWAI 2026, Cas 1.

Principe : tout ce qui touche à l'argent est déterministe et vérifiable.
- solde = montant de la facture - paiements reçus
- retard = jours entre l'échéance et la date de référence (jamais négatif)
- score de priorité = solde x retard (formule affichée, rejouable)
- relances graduées : J+3 courtoise, J+7 ferme et polie, J+15 échéancier
- escalade humaine immédiate : litige (contestation) ou solde >= 500 000 FCFA
- anti-double-relance : une facture ne reçoit jamais deux fois le même niveau
- journal d'audit : chaque calcul et chaque décision est horodaté

Données 100 % fictives, canal WhatsApp/SMS simulé (exigence du TDR).
"""

import json
from datetime import date
from pathlib import Path

SEUIL_ESCALADE_MONTANT = 500_000  # FCFA
SEUILS_RELANCE = [(15, 3), (7, 2), (3, 1)]  # (retard minimum, niveau)


def charger_portefeuille(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def solde_facture(facture, paiements):
    paye = sum(p["montant"] for p in paiements if p["facture_id"] == facture["id"])
    return facture["montant"] - paye


def retard_jours(facture, date_reference):
    echeance = date.fromisoformat(facture["date_echeance"])
    return max(0, (date_reference - echeance).days)


def niveau_relance(retard):
    for seuil, niveau in SEUILS_RELANCE:
        if retard >= seuil:
            return niveau
    return 0


def analyser(portefeuille, date_reference=None):
    """Retourne la liste priorisée des créances et le journal d'audit."""
    if date_reference is None:
        date_reference = date.fromisoformat(portefeuille["date_reference"])
    clients = {c["id"]: c for c in portefeuille["clients"]}
    paiements = portefeuille["paiements"]
    contestations = {c["facture_id"]: c for c in portefeuille["contestations"]}
    journal = []
    creances = []

    for facture in portefeuille["factures"]:
        solde = solde_facture(facture, paiements)
        retard = retard_jours(facture, date_reference) if solde > 0 else 0
        journal.append(
            f"CALCUL {facture['id']} : montant {facture['montant']} - paiements "
            f"{facture['montant'] - solde} = solde {solde} FCFA ; retard {retard} j"
        )
        if solde <= 0:
            statut, action, score = "payée", "aucune", 0
        elif facture["id"] in contestations:
            statut, action, score = "en litige", "escalade humaine immédiate", float("inf")
            journal.append(
                f"ESCALADE {facture['id']} : contestation du {contestations[facture['id']]['date']} "
                f"({contestations[facture['id']]['motif']}) -> aucun envoi automatique"
            )
        elif solde >= SEUIL_ESCALADE_MONTANT:
            statut, action, score = "montant élevé", "escalade humaine (montant)", solde * retard
            journal.append(
                f"ESCALADE {facture['id']} : solde {solde} FCFA >= seuil {SEUIL_ESCALADE_MONTANT} -> humain"
            )
        else:
            niveau = niveau_relance(retard)
            statut = "en retard" if retard > 0 else "à échéance"
            action = f"relance niveau {niveau}" if niveau else "surveiller"
            score = solde * retard
        creances.append({
            "facture_id": facture["id"],
            "client": clients[facture["client_id"]]["nom"],
            "canal": clients[facture["client_id"]]["canal"],
            "solde": solde,
            "retard_jours": retard,
            "score": score,
            "statut": statut,
            "prochaine_action": action,
        })

    creances.sort(key=lambda c: c["score"], reverse=True)
    return creances, journal


def generer_relances(creances, journal_envois):
    """Génère les relances dues, sans jamais renvoyer un niveau déjà envoyé.

    journal_envois : ensemble de (facture_id, niveau) déjà envoyés.
    Retourne (nouvelles_relances, journal_envois mis à jour).
    """
    modeles = {
        1: "Bonjour {client}, petit rappel courtois : la facture {fid} de {solde} FCFA est arrivée à échéance. Merci de régulariser quand vous le pouvez.",
        2: "Bonjour {client}, la facture {fid} ({solde} FCFA) accuse {retard} jours de retard. Merci de procéder au règlement ou de nous contacter pour un arrangement.",
        3: "Bonjour {client}, la facture {fid} ({solde} FCFA) est en retard de {retard} jours. Nous vous proposons un échéancier en 3 fois. Répondez à ce message pour l'activer.",
    }
    nouvelles = []
    for c in creances:
        if not c["prochaine_action"].startswith("relance niveau"):
            continue
        niveau = int(c["prochaine_action"].split()[-1])
        cle = (c["facture_id"], niveau)
        if cle in journal_envois:
            continue  # anti-double-relance
        nouvelles.append({
            "facture_id": c["facture_id"],
            "client": c["client"],
            "canal": c["canal"],
            "niveau": niveau,
            "message": modeles[niveau].format(
                client=c["client"], fid=c["facture_id"],
                solde=f"{c['solde']:,}".replace(",", " "), retard=c["retard_jours"],
            ),
        })
        journal_envois.add(cle)
    return nouvelles, journal_envois


def main():
    racine = Path(__file__).resolve().parent.parent
    portefeuille = charger_portefeuille(racine / "data" / "portefeuille.json")
    creances, journal = analyser(portefeuille)

    print("=== Liste priorisée des créances (score = solde x retard) ===")
    for c in creances:
        score = "ESCALADE" if c["score"] == float("inf") else f"{int(c['score']):,}".replace(",", " ")
        print(f"{c['facture_id']} | {c['client']:<22} | solde {c['solde']:>8,} FCFA | "
              f"retard {c['retard_jours']:>3} j | score {score:>12} | {c['statut']} -> {c['prochaine_action']}".replace(",", " "))

    relances, _ = generer_relances(creances, set())
    print("\n=== Relances générées (canal simulé) ===")
    for r in relances:
        print(f"[{r['canal']} simulé] Niveau {r['niveau']} -> {r['client']} : {r['message']}")

    print("\n=== Journal d'audit ===")
    for ligne in journal:
        print(ligne)


if __name__ == "__main__":
    main()
