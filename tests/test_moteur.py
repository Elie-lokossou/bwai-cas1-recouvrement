"""Tests du moteur de recouvrement — chaque règle métier est vérifiée."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from moteur import analyser, charger_portefeuille, generer_relances, niveau_relance

RACINE = Path(__file__).resolve().parent.parent
PORTEFEUILLE = charger_portefeuille(RACINE / "data" / "portefeuille.json")
REF = date(2026, 11, 26)


def test_solde_avec_paiement_partiel():
    creances, _ = analyser(PORTEFEUILLE, REF)
    f102 = next(c for c in creances if c["facture_id"] == "F-102")
    assert f102["solde"] == 140_000  # 240 000 - 100 000


def test_facture_payee_solde_zero():
    creances, _ = analyser(PORTEFEUILLE, REF)
    f112 = next(c for c in creances if c["facture_id"] == "F-112")
    assert f112["solde"] == 0 and f112["statut"] == "payée"


def test_litige_escalade_sans_relance():
    creances, _ = analyser(PORTEFEUILLE, REF)
    f104 = next(c for c in creances if c["facture_id"] == "F-104")
    assert f104["statut"] == "en litige"
    assert f104["prochaine_action"] == "escalade humaine immédiate"
    relances, _ = generer_relances(creances, set())
    assert all(r["facture_id"] != "F-104" for r in relances)


def test_montant_eleve_escalade():
    creances, _ = analyser(PORTEFEUILLE, REF)
    f108 = next(c for c in creances if c["facture_id"] == "F-108")
    assert f108["solde"] == 610_000 and f108["statut"] == "montant élevé"


def test_priorisation_par_score():
    creances, _ = analyser(PORTEFEUILLE, REF)
    scores = [c["score"] for c in creances]
    assert scores == sorted(scores, reverse=True)


def test_seuils_relance():
    assert niveau_relance(0) == 0
    assert niveau_relance(3) == 1
    assert niveau_relance(7) == 2
    assert niveau_relance(15) == 3
    assert niveau_relance(40) == 3


def test_anti_double_relance():
    creances, _ = analyser(PORTEFEUILLE, REF)
    premieres, journal = generer_relances(creances, set())
    secondes, _ = generer_relances(creances, journal)
    assert len(premieres) > 0
    assert secondes == []  # rien ne repart une deuxième fois


if __name__ == "__main__":
    for nom, fn in sorted(globals().items()):
        if nom.startswith("test_"):
            fn()
            print(f"OK {nom}")
    print("Tous les tests passent.")
