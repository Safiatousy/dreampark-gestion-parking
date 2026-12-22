"""Tests unitaires des classes de service.

Auteur : Salim Hadji Houssam
"""

import unittest
from datetime import date, datetime
from types import SimpleNamespace

from model.service import Service, Maintenance, Entretien, Livraison


class TestService(unittest.TestCase):

    # cas normal : un service neuf a une date de demande, mais ni date de service ni rapport
    def test_creation_service(self):                           # B.14.1
        s = Service(date(2026, 11, 25))
        self.assertEqual(s.dateDemande, date(2026, 11, 25))
        self.assertIsNone(s.dateService)                       # pas encore effectué
        self.assertIsNone(s.rapport)


class TestMaintenance(unittest.TestCase):

    def setUp(self):
        self.voiture = SimpleNamespace(immatriculation="AB-123-CD")   # fausse voiture : seule l'immatriculation sert
        self.maintenance = Maintenance(date(2026, 11, 25))

    # cas normal : une maintenance est un service pas encore effectué
    def test_maintenance_est_un_service(self):
        self.assertIsInstance(self.maintenance, Service)
        self.assertEqual(self.maintenance.dateDemande, date(2026, 11, 25))
        self.assertIsNone(self.maintenance.dateService)        # avant d'être effectuée
        self.assertIsNone(self.maintenance.rapport)

    # cas normal : la maintenance est datée et son rapport cite la voiture
    def test_effectuer_maintenance(self):                      # B.14.2
        self.maintenance.effectuerMaintenance(self.voiture)
        self.assertIsNotNone(self.maintenance.dateService)
        self.assertIn("AB-123-CD", self.maintenance.rapport)   # le rapport parle de cette voiture


class TestEntretien(unittest.TestCase):

    def setUp(self):
        self.entretien = Entretien(date(2026, 11, 25))

    # cas normal : un entretien est un service sans rapport au départ
    def test_entretien_est_un_service(self):
        self.assertIsInstance(self.entretien, Service)
        self.assertIsNone(self.entretien.rapport)

    # cas normal : l'entretien est daté et a un rapport
    def test_effectuer_entretien(self):                        # B.14.3
        self.entretien.effectuerEntretien()
        self.assertIsNotNone(self.entretien.dateService)
        self.assertIn("Entretien", self.entretien.rapport)


class TestLivraison(unittest.TestCase):

    def setUp(self):
        self.livraison = Livraison(date(2026, 11, 25), date(2026, 12, 1), 18, "12 rue des Lilas")

    # cas normal : la livraison garde la date, l'heure et l'adresse demandées
    def test_creation_livraison(self):
        self.assertIsInstance(self.livraison, Service)
        self.assertEqual(self.livraison.dateLiv, date(2026, 12, 1))
        self.assertEqual(self.livraison.heure, 18)
        self.assertEqual(self.livraison.adresseLiv, "12 rue des Lilas")
        self.assertIsNone(self.livraison.voiturier)            # pas de voiturier au départ
        self.assertIsNone(self.livraison.dateService)

    # cas normal : la livraison garde le voiturier donné
    def test_livraison_avec_voiturier(self):
        voiturier = SimpleNamespace(numVoiturier=1)            # faux voiturier
        l = Livraison(date(2026, 11, 25), date(2026, 12, 1), 18, "12 rue des Lilas", voiturier)
        self.assertIs(l.voiturier, voiturier)

    # cas normal : la livraison est datée et son rapport reprend la demande
    def test_effectuer_livraison(self):                        # B.14.4
        self.livraison.effectuerLivraison()
        self.assertIsNotNone(self.livraison.dateService)
        self.assertIn("12 rue des Lilas", self.livraison.rapport)   # la demande du client est respectée
        self.assertIn("18", self.livraison.rapport)

    # cas limites : le jour même de la demande, à 0 h ou à 23 h, la livraison est acceptée
    def test_livraison_aux_limites_acceptee(self):
        jour = date(2026, 11, 25)
        self.assertEqual(Livraison(jour, jour, 0, "12 rue des Lilas").heure, 0)
        self.assertEqual(Livraison(jour, jour, 23, "12 rue des Lilas").heure, 23)

    # cas d'erreur : heure hors de 0 à 23, ou absente
    def test_livraison_heure_refusee(self):
        for heure in (-1, 24, None):
            with self.assertRaises(ValueError):
                Livraison(date(2026, 11, 25), date(2026, 12, 1), heure, "12 rue des Lilas")

    # cas d'erreur : date absente, ou avant le jour de la demande
    def test_livraison_date_refusee(self):
        for jour in (date(2026, 11, 24), None):
            with self.assertRaises(ValueError):
                Livraison(date(2026, 11, 25), jour, 18, "12 rue des Lilas")

    # cas d'erreur : heure en texte ou à virgule
    def test_livraison_heure_de_mauvais_type(self):
        for heure in ("18", 18.5):
            with self.assertRaises(ValueError):
                Livraison(date(2026, 11, 25), date(2026, 12, 1), heure, "12 rue des Lilas")

    # cas d'erreur : date en texte, ou date avec une heure (datetime)
    def test_livraison_date_de_mauvais_type(self):
        for jour in ("2026-12-01", datetime(2026, 12, 1, 18)):
            with self.assertRaises(ValueError):
                Livraison(date(2026, 11, 25), jour, 18, "12 rue des Lilas")

    # cas d'erreur : adresse absente, vide ou faite seulement d'espaces
    def test_livraison_adresse_refusee(self):
        for adresse in ("", "   ", None):
            with self.assertRaises(ValueError):
                Livraison(date(2026, 11, 25), date(2026, 12, 1), 18, adresse)

    # règle : effectuer une livraison ne modifie pas une autre
    def test_deux_livraisons_distinctes(self):
        autre = Livraison(date(2026, 11, 25), date(2026, 12, 2), 9, "3 avenue de Muret")
        self.livraison.effectuerLivraison()
        self.assertIsNone(autre.dateService)                   # effectuer l'une ne touche pas l'autre


if __name__ == "__main__":
    unittest.main()