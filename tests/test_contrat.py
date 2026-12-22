"""Tests unitaires de la classe Contrat.

Auteurs : Safiatou Sy
"""

import unittest                 # module de tests
from datetime import datetime   # pour fabriquer des dates dans les tests

from model.contrat import Contrat  # la classe à tester


class TestContrat(unittest.TestCase):

    # cas normal : avec une date de début donnée, le contrat la garde, sans date de fin, et il est en cours
    def test_creation_contrat(self):
        debut = datetime(2026, 11, 13)      # une date précise : 13/11/2026
        contrat = Contrat(debut)
        self.assertEqual(contrat.dateDebut, debut)
        self.assertIsNone(contrat.dateFin)
        self.assertTrue(contrat.estEnCours)

    # cas limite : sans date, on prend l'instant présent (on l'encadre avant/après car il change)
    def test_date_debut_par_defaut(self):
        avant = datetime.now()
        contrat = Contrat()
        apres = datetime.now()
        self.assertTrue(avant <= contrat.dateDebut <= apres)

    # cas normal : une date de fin donnée est bien retenue
    def test_date_fin_fournie(self):
        fin = datetime(2026, 12, 13)        # une date de fin : 13/12/2026
        self.assertEqual(Contrat(dateFin=fin).dateFin, fin)

    # règle : estEnCours se déduit de dateFin, un contrat qui a une date de fin est terminé
    def test_contrat_avec_date_fin_n_est_pas_en_cours(self):
        self.assertFalse(Contrat(dateFin=datetime(2026, 12, 13)).estEnCours)

    # cas normal : rompre le contrat le date et le termine
    def test_rompre_contrat(self):
        contrat = Contrat()
        avant = datetime.now()
        self.assertTrue(contrat.rompreContrat())
        apres = datetime.now()
        self.assertTrue(avant <= contrat.dateFin <= apres)
        self.assertFalse(contrat.estEnCours)

    # cas limite : un contrat déjà terminé ne change plus
    def test_rompre_contrat_deja_termine(self):
        fin = datetime(2026, 12, 13)
        contrat = Contrat(dateFin=fin)
        self.assertFalse(contrat.rompreContrat())
        self.assertEqual(contrat.dateFin, fin)


if __name__ == "__main__":
    unittest.main()
