"""Tests d'intégration des services : maintenance, entretien et livraison.

Auteur : Salim Hadji Houssam
"""

import unittest
from datetime import date, datetime, timedelta

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.client import Client
from model.parking import Parking
from model.place import Place
from model.service import Entretien, Livraison, Maintenance
from model.voiturier import Voiturier


class TestIntegrationServices(unittest.TestCase):
    """Services avec les vrais objets : la voiture entre, puis le client abonné demande un service."""

    def setUp(self):
        Parking.reset()                                   # le singleton garde son état : on repart de zéro
        self.parking = Parking(nbNiveaux=0)
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))
        self.acces = Acces(self.parking)
        self.controller = ParkingController(self.acces)
        self.client = Client(1, "Alice", "Toulouse")
        self.voiture = self.client.nouvelleVoiture("AB-111-AA", 1.5, 4.2)
        self.demain = date.today() + timedelta(days=1)    # une date toujours dans le futur

    def tearDown(self):
        Parking.reset()

    def abonner_et_garer(self):                           # petit outil
        self.client.sAbonner(Abonnement("Jour", 20.0))
        self.controller.se_garer(self.client)
        return self.voiture.placementEnCours()

    def livrer(self, heure=18):                           # petit outil
        return self.controller.demander_livraison(
            self.client, "AB-111-AA", self.demain, heure, "5 rue Alsace-Lorraine", Voiturier(7))

    # la voiture est revenue : ancien placement terminé, nouveau placement, mêmes places libres
    def verifier_voiture_regaree(self, ancien):
        self.assertFalse(ancien.estEnCours)
        self.assertIsNotNone(ancien.dateFin)
        self.assertTrue(self.voiture.estDansParking)
        self.assertIsNot(self.voiture.placementEnCours(), ancien)
        self.assertFalse(self.voiture.placementEnCours().place.estLibre)
        self.assertEqual(self.parking.nbPlacesLibres, 2)
        self.assertEqual(self.acces.monPanneau.texte, "2 places disponibles")

    # cas normal : maintenance effectuée, puis la voiture est regarée
    def test_maintenance(self):
        ancien = self.abonner_et_garer()
        message = self.controller.demander_maintenance(self.client, "AB-111-AA")
        service = self.client.mesServices[0]
        self.assertIsInstance(service, Maintenance)
        self.assertEqual(service.immatriculation, "AB-111-AA")
        self.assertIsNotNone(service.dateService)
        self.assertEqual(message, service.rapport)
        self.verifier_voiture_regaree(ancien)

    # cas normal : entretien effectué, puis la voiture est regarée
    def test_entretien(self):
        ancien = self.abonner_et_garer()
        message = self.controller.demander_entretien(self.client, "AB-111-AA")
        service = self.client.mesServices[0]
        self.assertIsInstance(service, Entretien)
        self.assertEqual(service.immatriculation, "AB-111-AA")
        self.assertEqual(message, "Entretien effectué")
        self.verifier_voiture_regaree(ancien)

    # cas normal : livraison, la voiture sort et ne revient pas, sa place est libérée
    def test_livraison(self):
        ancien = self.abonner_et_garer()
        message = self.livrer()
        service = self.client.mesServices[0]
        self.assertIsInstance(service, Livraison)
        self.assertEqual(service.immatriculation, "AB-111-AA")
        self.assertEqual(service.voiturier.numVoiturier, 7)
        self.assertIsNotNone(service.dateService)
        self.assertIn("voiturier n°7", message)
        self.assertIn("5 rue Alsace-Lorraine", message)
        self.assertFalse(self.voiture.estDansParking)
        self.assertTrue(ancien.place.estLibre)
        self.assertEqual(self.parking.nbPlacesLibres, 3)
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")

    # règle : après une maintenance, le placement du retour est marqué retourService, pas le premier
    def test_maintenance_marque_le_retour(self):
        ancien = self.abonner_et_garer()
        self.controller.demander_maintenance(self.client, "AB-111-AA")
        self.assertEqual(len(self.voiture.mesPlacements), 2)
        self.assertFalse(ancien.retourService)
        self.assertTrue(self.voiture.placementEnCours().retourService)

    # règle : même chose après un entretien
    def test_entretien_marque_le_retour(self):
        ancien = self.abonner_et_garer()
        self.controller.demander_entretien(self.client, "AB-111-AA")
        self.assertEqual(len(self.voiture.mesPlacements), 2)
        self.assertFalse(ancien.retourService)
        self.assertTrue(self.voiture.placementEnCours().retourService)

    # règle : après une livraison, la voiture ne revient pas, donc aucun nouveau placement
    def test_livraison_ne_cree_pas_de_placement(self):
        ancien = self.abonner_et_garer()
        self.livrer()
        self.assertEqual(self.voiture.mesPlacements, [ancien])
        self.assertFalse(ancien.retourService)

    # règle : une seconde entrée normale, après une sortie, n'est pas un retour de service
    def test_seconde_entree_normale_non_marquee(self):
        self.abonner_et_garer()
        self.controller.reprendre_voiture(self.client, "AB-111-AA")
        self.controller.se_garer(self.client)
        self.assertEqual(len(self.voiture.mesPlacements), 2)
        self.assertFalse(self.voiture.placementEnCours().retourService)

    # règle de comptage : le retour après une maintenance n'est pas un passage de plus
    def test_maintenance_reste_un_seul_passage(self):
        self.abonner_et_garer()
        self.controller.demander_maintenance(self.client, "AB-111-AA")
        self.assertEqual(self.voiture.nbPassages, 1)
        self.assertEqual(self.client.nbFrequentations, 1)

    # règle de comptage : une livraison ne crée pas de passage de plus
    def test_livraison_reste_un_seul_passage(self):
        self.abonner_et_garer()
        self.livrer()
        self.assertEqual(self.voiture.nbPassages, 1)
        self.assertEqual(self.client.nbFrequentations, 1)

    # règle de comptage : après une maintenance, une vraie nouvelle entrée compte un second passage
    def test_seconde_entree_normale_compte_deux_passages(self):
        self.abonner_et_garer()
        self.controller.demander_maintenance(self.client, "AB-111-AA")
        self.controller.reprendre_voiture(self.client, "AB-111-AA")
        self.controller.se_garer(self.client)
        self.assertEqual(self.voiture.nbPassages, 2)
        self.assertEqual(self.client.nbFrequentations, 2)

    # cas d'erreur : un client classique est refusé, la voiture reste à sa place
    def test_client_classique_refuse(self):
        self.controller.se_garer(self.client)
        placement = self.voiture.placementEnCours()
        message = self.controller.demander_maintenance(self.client, "AB-111-AA")
        self.assertEqual(message, Client.MESSAGE_SERVICE_REFUSE)
        self.assertIs(self.voiture.placementEnCours(), placement)
        self.assertEqual(self.client.mesServices, [])

    # cas d'erreur : heure impossible, rien n'est enregistré et la voiture ne sort pas
    def test_livraison_heure_impossible(self):
        placement = self.abonner_et_garer()
        message = self.livrer(heure=99)
        self.assertIn("Service refusé", message)
        self.assertIs(self.voiture.placementEnCours(), placement)
        self.assertEqual(self.client.mesServices, [])

    # outil : la demande est refusée, rien n'est enregistré et la voiture reste à sa place
    def verifier_refus_sans_sortie(self, message, placement):
        self.assertIn("Service refusé", message)
        self.assertTrue(self.voiture.estDansParking)
        self.assertIs(self.voiture.placementEnCours(), placement)
        self.assertEqual(self.client.mesServices, [])

    # cas d'erreur : pas de voiturier
    def test_livraison_sans_voiturier(self):
        placement = self.abonner_et_garer()
        message = self.controller.demander_livraison(
            self.client, "AB-111-AA", self.demain, 18, "5 rue Alsace-Lorraine", None)
        self.verifier_refus_sans_sortie(message, placement)

    # cas d'erreur : heure écrite en texte
    def test_livraison_heure_en_texte(self):
        placement = self.abonner_et_garer()
        self.verifier_refus_sans_sortie(self.livrer(heure="18"), placement)

    # cas d'erreur : heure qui n'est pas un entier
    def test_livraison_heure_non_entiere(self):
        placement = self.abonner_et_garer()
        self.verifier_refus_sans_sortie(self.livrer(heure=18.5), placement)

    # cas d'erreur : date écrite en texte, ou date avec une heure (datetime)
    def test_livraison_date_de_mauvais_type(self):
        placement = self.abonner_et_garer()
        for jour in ("demain", datetime.now() + timedelta(days=1)):
            message = self.controller.demander_livraison(
                self.client, "AB-111-AA", jour, 18, "5 rue Alsace-Lorraine", Voiturier(7))
            self.verifier_refus_sans_sortie(message, placement)

    # cas d'erreur : on ne demande pas de service pour la voiture d'un autre client
    def test_voiture_d_un_autre_client(self):
        self.abonner_et_garer()
        autre = Client(2, "Bob", "Albi")
        autre.sAbonner(Abonnement("Nuit", 15.0))
        message = self.controller.demander_entretien(autre, "AB-111-AA")
        self.assertIn("n'appartient pas au client", message)
        self.assertTrue(self.voiture.estDansParking)

    # cas limite : après une livraison, la voiture n'est plus là pour un autre service
    def test_service_apres_livraison_refuse(self):
        self.abonner_et_garer()
        self.livrer()
        message = self.controller.demander_entretien(self.client, "AB-111-AA")
        self.assertIn("n'est pas dans le parking", message)
        self.assertEqual(len(self.client.mesServices), 1)

    # cas particulier : le super-abonné reste sans placement après un entretien
    def test_entretien_super_abonne(self):
        self.client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.controller.se_garer(self.client)
        self.controller.demander_entretien(self.client, "AB-111-AA")
        self.assertTrue(self.voiture.estDansParking)
        self.assertEqual(self.voiture.mesPlacements, [])
        self.assertEqual(self.parking.nbPlacesLibres, 3)


if __name__ == "__main__":
    unittest.main()
