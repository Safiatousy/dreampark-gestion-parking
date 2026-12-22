"""Tests de la vue d'édition en HTML.

Auteur : Salim Hadji Houssam
"""
import unittest

from view.edit_html import editerHtml


class TestEditionHtml(unittest.TestCase):

    def test_titre_et_ligne(self):
        page = editerHtml({"Passages par niveau": {"A": 2}})
        self.assertIn("<h2>Passages par niveau</h2>", page)
        self.assertIn("<tr><td>A</td><td>2</td></tr>", page)

    def test_statistique_sans_donnee(self):
        page = editerHtml({"Passages par client": {}})
        self.assertIn("<p>(aucune donnée)</p>", page)
        self.assertNotIn("<table", page)

    def test_caracteres_speciaux_proteges(self):
        page = editerHtml({"T": {"A&B <x>": 1}})
        self.assertIn("A&amp;B &lt;x&gt;", page)
        self.assertNotIn("<x>", page)

    def test_page_complete(self):
        page = editerHtml({})
        self.assertTrue(page.startswith("<!DOCTYPE html>"))
        self.assertTrue(page.endswith("</html>"))