"""Tests du résumé du parking (tableau de bord) donné par le contrôleur.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.parking import Parking


class FauxAcces:
    """Un accès réduit à ce que le contrôleur lit : le parking."""

    def __init__(self, parking):
        """Garde le parking."""
        self.monParking = parking


class FauxVoiture:
    """Une voiture réduite à son état et à ses passages."""
    def __init__(self, estDansParking, nbPassages=0):
        """Garde l'état et le nombre de passages."""
        self.estDansParking = estDansParking
        self.nbPassages = nbPassages


class FauxClient:
    """Un client réduit à ses voitures."""
    def __init__(self, voitures):
        """Garde les voitures."""
        self.mesVoitures = voitures

    @property
    def nbFrequentations(self):
        """Somme des passages des voitures."""
        return sum(v.nbPassages for v in self.mesVoitures)


class TestControllerResume(unittest.TestCase):
    """Chiffres et plan du tableau de bord."""
    def setUp(self):
        """Un parking de deux niveaux de trois places."""
        Parking.reset()
        self.parking = Parking(nbNiveaux=2, nbPlacesParNiveau=3)     # A1 A2 A3 / B1 B2 B3
        self.controleur = ParkingController(FauxAcces(self.parking))

    def tearDown(self):
        """Oublie le parking."""
        Parking.reset()

    def test_parking_vide_sans_client(self):
        """Tout est libre et les compteurs sont à zéro."""
        resume = self.controleur.resume_parking([])
        self.assertEqual(resume["libres"], 6)
        self.assertEqual(resume["total"], 6)
        self.assertEqual(resume["voituresPresentes"], 0)
        self.assertEqual(resume["passages"], 0)
        self.assertEqual(resume["clients"], 0)

    def test_les_places_sont_rangees_par_niveau_dans_l_ordre(self):
        """Le plan suit l'ordre des niveaux et des places."""
        niveaux = self.controleur.resume_parking([])["niveaux"]
        self.assertEqual(list(niveaux), ["A", "B"])
        self.assertEqual([idPlace for idPlace, libre in niveaux["A"]], ["A1", "A2", "A3"])

    def test_une_place_occupee_est_signalee(self):
        """Une place occupée n'est pas comptée libre."""
        self.parking.mesPlaces[1].estLibre = False                   # A2
        resume = self.controleur.resume_parking([])
        self.assertEqual(resume["libres"], 5)
        self.assertEqual(resume["niveaux"]["A"], [("A1", True), ("A2", False), ("A3", True)])

    def test_voitures_presentes_et_passages(self):
        """On compte les voitures garées et tous les passages."""
        c1 = FauxClient([FauxVoiture(True, 2), FauxVoiture(False, 1)])
        c2 = FauxClient([FauxVoiture(True, 4)])
        resume = self.controleur.resume_parking([c1, c2])
        self.assertEqual(resume["voituresPresentes"], 2)             # seules celles qui sont dans le parking
        self.assertEqual(resume["passages"], 7)                      # 2 + 1 + 4
        self.assertEqual(resume["clients"], 2)

    def test_client_sans_voiture(self):
        """Un client sans voiture est quand même compté."""
        resume = self.controleur.resume_parking([FauxClient([])])
        self.assertEqual(resume["clients"], 1)
        self.assertEqual(resume["voituresPresentes"], 0)


if __name__ == "__main__":
    unittest.main()
    