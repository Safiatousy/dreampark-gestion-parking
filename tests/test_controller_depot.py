"""Tests de l'enregistrement et du chargement par le contrôleur, avec un faux dépôt.

Auteur : Salim Hadji Houssam
"""
import unittest

from controller.parking_controller import ParkingController


class FauxDepot:
    """Un dépôt qui note ses appels et peut échouer sur demande."""

    def __init__(self):
        """Au départ tout réussit et rien n'a été appelé."""
        self.appels = []
        self.erreur = None       # l'erreur à lever, None pour réussir

    def _noter(self, appel):
        """Note l'appel, puis lève l'erreur demandée."""
        self.appels.append(appel)
        if self.erreur is not None:
            raise self.erreur

    def enregistrer(self, parking, clients):
        """Note l'enregistrement demandé."""
        self._noter(("enregistrer", parking, clients))

    def charger(self, parking, clients):
        """Note le chargement demandé."""
        self._noter(("charger", parking, clients))

    def fermer(self):
        """Note la fermeture."""
        self.appels.append(("fermer",))


class FauxAcces:
    """Un accès réduit à son parking."""

    def __init__(self):
        """Un objet quelconque tient lieu de parking."""
        self.monParking = object()


class TestControllerDepot(unittest.TestCase):
    """Réussite, échec, absence de dépôt et protection de la base."""

    def setUp(self):
        """Un contrôleur branché sur un faux dépôt."""
        self.depot = FauxDepot()
        self.acces = FauxAcces()
        self.controleur = ParkingController(self.acces, depot=self.depot)
        self.clients = []

    def test_enregistrer_reussi(self):
        """Le dépôt reçoit le parking et la liste des clients."""
        self.assertEqual(self.controleur.enregistrer(self.clients), "Données enregistrées")
        self.assertTrue(self.controleur.enregistrementReussi)
        self.assertEqual(self.depot.appels, [("enregistrer", self.acces.monParking, self.clients)])

    def test_charger_reussi(self):
        """Le chargement réussi est mémorisé."""
        self.assertEqual(self.controleur.charger(self.clients), "Données chargées : 0 client(s)")
        self.assertTrue(self.controleur.chargementReussi)

    def test_enregistrer_qui_echoue(self):
        """L'erreur devient un message."""
        self.depot.erreur = OSError("disque plein")
        self.assertEqual(self.controleur.enregistrer(self.clients), "Enregistrement impossible : disque plein")
        self.assertFalse(self.controleur.enregistrementReussi)

    def test_charger_qui_echoue(self):
        """L'erreur devient un message, et l'échec est mémorisé."""
        self.depot.erreur = ValueError("place inconnue")
        self.assertEqual(self.controleur.charger(self.clients), "Chargement impossible : place inconnue")
        self.assertFalse(self.controleur.chargementReussi)

    def test_apres_un_chargement_rate_on_n_ecrit_pas(self):
        """La base n'est pas écrasée par un état incomplet."""
        self.depot.erreur = ValueError("place inconnue")
        self.controleur.charger(self.clients)
        self.depot.erreur = None
        self.depot.appels.clear()
        self.assertEqual(self.controleur.enregistrer(self.clients),
                         ParkingController.MESSAGE_ENREGISTREMENT_BLOQUE)
        self.assertFalse(self.controleur.enregistrementReussi)
        self.assertEqual(self.depot.appels, [])

    def test_un_chargement_reussi_leve_la_protection(self):
        """Si un nouveau chargement réussit, on peut de nouveau enregistrer."""
        self.depot.erreur = ValueError("place inconnue")
        self.controleur.charger(self.clients)
        self.depot.erreur = None
        self.controleur.charger(self.clients)
        self.assertEqual(self.controleur.enregistrer(self.clients), "Données enregistrées")

    def test_sans_depot(self):
        """Sans dépôt, un message le dit et rien ne plante."""
        controleur = ParkingController(self.acces)
        self.assertEqual(controleur.enregistrer(self.clients), ParkingController.MESSAGE_SANS_DEPOT)
        self.assertEqual(controleur.charger(self.clients), ParkingController.MESSAGE_SANS_DEPOT)
        controleur.fermer()

    def test_fermer(self):
        """Le contrôleur ferme le dépôt."""
        self.controleur.fermer()
        self.assertEqual(self.depot.appels, [("fermer",)])


if __name__ == "__main__":
    unittest.main()
