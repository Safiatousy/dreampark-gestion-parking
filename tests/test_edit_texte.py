"""Tests de la vue d'édition en texte.

Auteur : Salim Hadji Houssam
"""
import unittest

from view.edit_texte import editerTexte


class TestEditionTexte(unittest.TestCase):

    def test_une_statistique(self):
        texte = editerTexte({"Passages par niveau": {"A": 2, "B": 1}})
        self.assertEqual(texte, "Passages par niveau\n  A : 2\n  B : 1\n")

    def test_plusieurs_statistiques(self):
        texte = editerTexte({"T1": {"x": 1}, "T2": {"y": 2}})
        self.assertEqual(texte, "T1\n  x : 1\n\nT2\n  y : 2\n")

    def test_statistique_sans_donnee(self):
        texte = editerTexte({"Passages par client": {}})
        self.assertEqual(texte, "Passages par client\n  (aucune donnée)\n")

    def test_aucun_resultat(self):
        self.assertEqual(editerTexte({}), "")