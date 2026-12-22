"""Tests d'intégration du scénario « Reprendre la voiture ».

Auteur : Salim Hadji Houssam
"""

import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.client import Client
from model.parking import Parking
from model.place import Place
from model.service import Maintenance


class TestIntegrationReprendreVoiture(unittest.TestCase):
    """Scénario « Reprendre la voiture » avec les vrais objets, du contrôleur jusqu'au parking.

    Aucun faux objet ici : on teste la sortie après une entrée, et aussi sans voiture garée.
    """

    def setUp(self):
        Parking.reset()                                   # le singleton garde son état : on repart de zéro
        self.parking = Parking(nbNiveaux=0)
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))
        self.acces = Acces(self.parking)
        self.controller = ParkingController(self.acces)
        self.client = Client(1, "Alice", "Toulouse")
        self.voiture = self.client.nouvelleVoiture("AB-111-AA", 1.5, 4.2)

    def tearDown(self):
        Parking.reset()

    # cas normal : entrée puis sortie, la place est libérée et le panneau suit les deux changements
    def test_entree_puis_sortie(self):
        self.controller.se_garer(self.client)
        self.assertEqual(self.acces.monPanneau.texte, "2 places disponibles")   # après l'entrée
        place = self.voiture.placementEnCours().place
        message = self.controller.reprendre_voiture(self.client, "AB-111-AA")
        self.assertIn("AB-111-AA", message)
        self.assertTrue(place.estLibre)
        self.assertFalse(self.voiture.estDansParking)
        self.assertIsNone(self.voiture.placementEnCours())
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")   # après la sortie

    # cas limite : le client n'a aucune voiture dans le parking
    def test_client_sans_voiture_dans_le_parking(self):
        message = self.controller.reprendre_voiture(self.client)
        self.assertEqual(message, "Aucune voiture à récupérer")
        self.assertEqual(self.parking.nbPlacesLibres, 3)

    # suite des passages : après sortie puis réentrée, le client compte deux fréquentations
    def test_reentree_compte_deux_frequentations(self):
        self.controller.se_garer(self.client)
        self.controller.reprendre_voiture(self.client)
        self.controller.se_garer(self.client)
        self.assertEqual(self.client.nbFrequentations, 2)
        self.assertTrue(self.voiture.estDansParking)
        self.assertEqual(self.parking.nbPlacesLibres, 2)

    # cas d'erreur : mauvaise immatriculation, la voiture reste garée
    def test_mauvaise_immatriculation(self):
        self.controller.se_garer(self.client)
        message = self.controller.reprendre_voiture(self.client, "ZZ-999-ZZ")
        self.assertEqual(message, "Ticket invalide")
        self.assertTrue(self.voiture.estDansParking)
        self.assertEqual(self.parking.nbPlacesLibres, 2)

    # cas normal : un abonné sort sa voiture puis demande un service
    def test_abonne_sort_puis_demande_un_service(self):
        self.client.sAbonner(Abonnement("Jour", 20.0))
        self.controller.se_garer(self.client)
        self.controller.reprendre_voiture(self.client)
        self.assertIsNone(self.client.demanderMaintenance())     # pas de message de refus
        self.assertEqual(len(self.client.mesServices), 1)
        self.assertIsInstance(self.client.mesServices[0], Maintenance)


if __name__ == "__main__":
    unittest.main()
