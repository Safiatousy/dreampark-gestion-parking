"""Tests de la vue d'édition en Excel.

Auteur : Salim Hadji Houssam
"""
import os
import tempfile
import unittest

try:
    from openpyxl import load_workbook
    from view.edit_excel import editerExcel, nomFeuille
except ImportError:
    load_workbook = None


@unittest.skipIf(load_workbook is None, "openpyxl n'est pas installé")
class TestEditionExcel(unittest.TestCase):

    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.chemin = os.path.join(self.dossier.name, "stat.xlsx")

    def tearDown(self):
        self.dossier.cleanup()

    def test_une_feuille_par_statistique(self):
        editerExcel({"Passages par niveau": {"A": 2}, "Activité par service": {"Livraison": 1}}, self.chemin)
        classeur = load_workbook(self.chemin)
        self.assertEqual(classeur.sheetnames, ["Passages par niveau", "Activité par service"])

    def test_contenu_d_une_feuille(self):
        editerExcel({"Passages par niveau": {"A": 2, "B": 1}}, self.chemin)
        feuille = load_workbook(self.chemin)["Passages par niveau"]
        self.assertEqual(feuille["A1"].value, "Nom")
        self.assertEqual(feuille["B1"].value, "Nombre")
        self.assertEqual(feuille["A2"].value, "A")
        self.assertEqual(feuille["B2"].value, 2)
        self.assertEqual(feuille["A3"].value, "B")
        self.assertEqual(feuille["B3"].value, 1)

    def test_statistique_sans_donnee(self):
        editerExcel({"Passages par client": {}}, self.chemin)
        feuille = load_workbook(self.chemin)["Passages par client"]
        self.assertEqual(feuille["A2"].value, "(aucune donnée)")

    def test_aucun_resultat_cree_quand_meme_un_fichier(self):
        editerExcel({}, self.chemin)
        self.assertTrue(os.path.exists(self.chemin))
        self.assertEqual(load_workbook(self.chemin).sheetnames, ["Statistiques"])

    def test_nom_de_feuille_valide(self):
        self.assertEqual(nomFeuille("A/B:C"), "A B C")
        self.assertEqual(len(nomFeuille("x" * 40)), 31)