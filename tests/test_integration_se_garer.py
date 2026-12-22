"""Tests d'intégration du scénario « Se garer ».

Auteur : Salim Hadji Houssam
"""

import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.client import Client
from model.parking import Parking
from model.place import Place


class TestIntegrationSeGarer(unittest.TestCase):
    """Scénario « Se garer » avec les vrais objets, du contrôleur jusqu'au parking.

    Aucun faux objet ici : on vérifie que contrôleur, client, accès, équipements et parking marchent ensemble.
    """

    MESSAGE_AUCUNE_PLACE = "Aucune place disponible pour votre véhicule"

    def setUp(self):
        Parking.reset()                                   # le singleton garde son état : on repart de zéro
        self.parking = Parking(nbNiveaux=0)               # parking sans place : chaque test ajoute les siennes
        self.acces = Acces(self.parking)
        self.controller = ParkingController(self.acces)

    def tearDown(self):
        Parking.reset()

    # outils (ce ne sont pas des tests)
    def ajouter_places(self, nombre):
        for numero in range(1, nombre + 1):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))

    def nouveau_client(self, numero, nom, immatriculation):
        client = Client(numero, nom, "Toulouse")
        voiture = client.nouvelleVoiture(immatriculation, 1.5, 4.2)
        return client, voiture

    # le scénario donné en exemple : le panneau suit les entrées (42 places, deux voitures entrent, 40 restent)
    # il traverse le chemin D (deux clients non abonnés) et vérifie le panneau avant et après
    def test_42_places_deux_voitures_entrent(self):
        self.ajouter_places(42)
        self.assertEqual(self.acces.actionnerPanneau(), "42 places disponibles")
        alice, _ = self.nouveau_client(1, "Alice", "AB-111-AA")
        bob, _ = self.nouveau_client(2, "Bob", "CD-222-BB")
        self.controller.se_garer(alice)
        self.controller.se_garer(bob)
        self.assertEqual(self.acces.actionnerPanneau(), "40 places disponibles")
        self.assertEqual(self.parking.nbPlacesLibres, 40)

    # chemin D du diagramme : client non abonné, place trouvée.
    # Ordre attendu : paiement, abonnements, ticket, et la voiture est garée.
    def test_classique_paiement_abonnements_ticket_et_place(self):
        self.ajouter_places(3)
        self.parking.addAbonnement(Abonnement("Jour", 20.0))
        client, voiture = self.nouveau_client(1, "Alice", "AB-111-AA")
        resultat = self.controller.se_garer(client)
        paiement = self.acces.maBorne.proposerTypePaiement()
        self.assertIn(paiement, resultat)                 # mode de paiement proposé
        self.assertIn("Jour", resultat)                   # abonnements proposés
        self.assertIn("Ticket", resultat)                 # ticket délivré
        self.assertLess(resultat.index(paiement), resultat.index("Ticket"))
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(self.parking.nbPlacesLibres, 2)

    # chemin C du diagramme : client abonné, place trouvée.
    # Ordre attendu : services, ticket, et la voiture est garée.
    def test_abonne_services_ticket_et_place(self):
        self.ajouter_places(3)
        client, voiture = self.nouveau_client(1, "Bob", "CD-222-BB")
        client.sAbonner(Abonnement("Jour", 20.0))
        resultat = self.controller.se_garer(client)
        services = self.acces.maBorne.proposerServices()
        self.assertIn(services, resultat)
        self.assertIn("Ticket", resultat)
        self.assertLess(resultat.index(services), resultat.index("Ticket"))
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(self.parking.nbPlacesLibres, 2)

    # chemin A du diagramme : super-abonné, place réservée.
    # Il entre même sans place libre, sans recherche de place et sans ticket.
    def test_super_abonne_entre_sans_ticket_ni_recherche_de_place(self):
        client, voiture = self.nouveau_client(1, "Carla", "EF-333-CC")
        client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        resultat = self.controller.se_garer(client)        # le parking n'a aucune place
        self.assertNotEqual(resultat, self.MESSAGE_AUCUNE_PLACE)
        self.assertNotIn("Ticket", resultat)
        self.assertTrue(voiture.estDansParking)

    # chemin A : un super-abonné qui entre deux fois fait deux passages, sans placement ni place prise
    def test_super_abonne_deux_entrees_deux_passages(self):
        self.ajouter_places(3)
        client, voiture = self.nouveau_client(1, "Carla", "EF-333-CC")
        client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.controller.se_garer(client)
        self.controller.reprendre_voiture(client, "EF-333-CC")
        self.controller.se_garer(client)
        self.assertEqual(voiture.nbPassages, 2)
        self.assertEqual(client.nbFrequentations, 2)
        self.assertEqual(voiture.mesPlacements, [])
        self.assertEqual(self.parking.nbPlacesLibres, 3)

    # chemin A : parking plein, le super-abonné entre quand même, sans aucun placement
    def test_super_abonne_parking_plein_entre_sans_placement(self):
        self.ajouter_places(1)
        alice, _ = self.nouveau_client(1, "Alice", "AB-111-AA")
        carla, voiture = self.nouveau_client(2, "Carla", "EF-333-CC")
        carla.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.controller.se_garer(alice)                    # la seule place est prise
        self.controller.se_garer(carla)
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(voiture.mesPlacements, [])
        self.assertEqual(voiture.nbPassages, 1)
        self.assertEqual(self.parking.nbPlacesLibres, 0)

    # suite des passages : une voiture garée en classique, puis une autre en super-abonné, le total s'additionne
    def test_client_voiture_classique_puis_voiture_super_abonne(self):
        self.ajouter_places(3)
        client = Client(1, "Alice", "Toulouse")
        v1 = client.nouvelleVoiture("AB-111-AA", 1.5, 4.2)
        v2 = client.nouvelleVoiture("CD-222-BB", 1.4, 4.0)
        self.controller.se_garer(client)                   # v1 entre comme client classique : un placement
        client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.controller.se_garer(client)                   # v2 entre comme super-abonné : une trace
        self.assertEqual((v1.nbPassages, v2.nbPassages), (1, 1))
        self.assertEqual(client.nbFrequentations, 2)
        self.assertEqual(self.parking.nbPlacesLibres, 2)   # seul v1 occupe une place

    # chemin B du diagramme : aucune place. Le message est renvoyé et la voiture reste dehors.
    def test_parking_complet(self):
        self.ajouter_places(1)
        alice, _ = self.nouveau_client(1, "Alice", "AB-111-AA")
        bob, voiture_bob = self.nouveau_client(2, "Bob", "CD-222-BB")
        self.controller.se_garer(alice)                    # la seule place est prise
        self.assertEqual(self.acces.actionnerPanneau(), "Parking complet")
        self.assertEqual(self.controller.se_garer(bob), self.MESSAGE_AUCUNE_PLACE)
        self.assertFalse(voiture_bob.estDansParking)

    # suite des passages : un client avec deux voitures les fait entrer l'une après l'autre,
    # puis la procédure s'arrête quand il n'a plus de voiture dehors (début du diagramme, la caméra)
    def test_client_avec_deux_voitures(self):
        self.ajouter_places(3)
        client = Client(1, "Alice", "Toulouse")
        v1 = client.nouvelleVoiture("AB-111-AA", 1.5, 4.2)
        v2 = client.nouvelleVoiture("CD-222-BB", 1.4, 4.0)
        self.controller.se_garer(client)                   # la première voiture entre
        self.controller.se_garer(client)                   # puis la seconde
        self.assertTrue(v1.estDansParking)
        self.assertTrue(v2.estDansParking)
        self.assertEqual(self.parking.nbPlacesLibres, 1)
        self.assertEqual(self.controller.se_garer(client), "Aucune voiture à faire entrer")

    # suite des passages : après une entrée (chemin D), le placement compte comme une fréquentation
    def test_nb_frequentations_apres_une_entree(self):
        self.ajouter_places(2)
        client, _ = self.nouveau_client(1, "Alice", "AB-111-AA")
        self.assertEqual(client.nbFrequentations, 0)
        self.controller.se_garer(client)
        self.assertEqual(client.nbFrequentations, 1)       # le placement est compté


if __name__ == "__main__":
    unittest.main()
