"""Tests d'intégration des statistiques : vrais objets, vraie classe Statistiques, vrai contrôleur.

Auteur : Salim Hadji Houssam
"""

import os
import tempfile
import unittest
from datetime import date, timedelta

try:
    import openpyxl
except ImportError:
    openpyxl = None

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.client import Client
from model.parking import Parking
from model.place import Place
from model.statistiques import Statistiques
from model.voiturier import Voiturier


class TestIntegrationStatistiques(unittest.TestCase):
    """Statistiques avec les vrais objets : de l'activité du parking jusqu'aux fichiers édités."""

    def setUp(self):
        Parking.reset()                                   # le singleton garde son état : on repart de zéro
        self.parking = Parking(nbNiveaux=0)
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))
        self.acces = Acces(self.parking)
        self.alice = Client(1, "Alice", "Toulouse")
        self.bob = Client(2, "Bob", "Albi")
        self.carole = Client(3, "Carole", "Castres")
        self.alice.nouvelleVoiture("AB-111-AA", 1.5, 4.2)
        self.bob.nouvelleVoiture("BB-222-BB", 1.5, 4.2)
        self.carole.nouvelleVoiture("CC-333-CC", 1.5, 4.2)
        self.clients = [self.alice, self.bob, self.carole]
        self.statistiques = Statistiques(self.parking, self.clients)
        self.controller = ParkingController(self.acces, self.statistiques)
        self.dossier = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dossier.cleanup()
        Parking.reset()

    def chemin(self, nom):                                # petit outil
        return os.path.join(self.dossier.name, nom)

    def faire_l_activite(self):                           # petit outil : le scénario du tableau
        self.alice.sAbonner(Abonnement("Jour", 20.0))
        self.controller.se_garer(self.alice)
        self.controller.demander_maintenance(self.alice, "AB-111-AA")
        demain = date.today() + timedelta(days=1)
        self.controller.demander_livraison(
            self.alice, "AB-111-AA", demain, 18, "5 rue Alsace-Lorraine", Voiturier(7))
        for _ in range(3):                                # Bob : 3 entrées, 2 sorties
            self.controller.se_garer(self.bob)
            if _ < 2:
                self.controller.reprendre_voiture(self.bob, "BB-222-BB")
        self.carole.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.controller.se_garer(self.carole)
        self.controller.demander_entretien(self.carole, "CC-333-CC")

    # les cinq statistiques calculées sur de vrais objets
    def test_statistiques_apres_activite(self):
        self.faire_l_activite()
        s = self.statistiques
        self.assertEqual(s.passagesParVoiture(), {"AB-111-AA": 1, "BB-222-BB": 3, "CC-333-CC": 1})
        self.assertEqual(s.passagesParClient(), {"Alice (n°1)": 1, "Bob (n°2)": 3, "Carole (n°3)": 1})
        self.assertEqual(s.passagesParNiveau(), {"A": 4})            # Carole : pas de place, donc pas de niveau
        self.assertEqual(s.activiteParService(), {"Maintenance": 1, "Entretien": 1, "Livraison": 1})
        self.assertEqual(s.clientsReguliers(), {"Bob (n°2)": 3})     # Alice et Carole sont abonnées

    # le contrôleur renvoie le texte construit avec les vraies clés « Nom (n°id) »
    def test_consulter_texte(self):
        self.faire_l_activite()
        texte = self.controller.consulter_statistiques()
        self.assertIn("Passages par niveau\n  A : 4", texte)
        self.assertIn("Clients réguliers\n  Bob (n°2) : 3", texte)

    # un seuil plus haut : plus aucun client régulier, la vue le dit
    def test_consulter_seuil_plus_haut(self):
        self.faire_l_activite()
        texte = self.controller.consulter_statistiques(seuil=4)
        self.assertIn("Clients réguliers\n  (aucune donnée)", texte)

    # aucune activité : le contrôleur répond par le message, sans rien écrire
    def test_aucune_donnee(self):
        self.assertEqual(self.controller.consulter_statistiques(), "Aucune donnée disponible")
        chemin = self.chemin("stat.html")
        self.assertEqual(self.controller.editer_statistiques("html", chemin), "Aucune donnée disponible")
        self.assertFalse(os.path.exists(chemin))

    # le fichier HTML contient les vraies données
    def test_editer_html(self):
        self.faire_l_activite()
        chemin = self.chemin("stat.html")
        self.controller.editer_statistiques("html", chemin)
        with open(chemin, encoding="utf-8") as fichier:
            page = fichier.read()
        self.assertIn("<h2>Clients réguliers</h2>", page)
        self.assertIn("<td>Bob (n°2)</td><td>3</td>", page)

    # le fichier Excel : une feuille par statistique, avec les vraies données
    @unittest.skipIf(openpyxl is None, "openpyxl n'est pas installé")
    def test_editer_excel(self):
        self.faire_l_activite()
        chemin = self.chemin("stat.xlsx")
        self.controller.editer_statistiques("excel", chemin)
        classeur = openpyxl.load_workbook(chemin)
        self.assertEqual(len(classeur.sheetnames), 5)
        lignes = list(classeur["Clients réguliers"].iter_rows(values_only=True))
        self.assertEqual(lignes, [("Nom", "Nombre"), ("Bob (n°2)", 3)])


if __name__ == "__main__":
    unittest.main()