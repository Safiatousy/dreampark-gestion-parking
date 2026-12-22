"""Tests unitaires de la classe Abonnement.

Auteurs : Safiatou Sy
"""

import unittest  # module de tests

from model.abonnement import Abonnement  # la classe à tester
from model.contrat import Contrat        # vrai Contrat : c'est une classe simple, pas besoin de faux


class TestAbonnement(unittest.TestCase):

    # cas normal : sans le 3e paramètre, ce n'est pas un Pack Garantie
    def test_creation_formule_classique(self):
        ab = Abonnement("Formule Classique", 30.0)
        self.assertEqual(ab.libelle, "Formule Classique")
        self.assertEqual(ab.prix, 30.0)
        self.assertFalse(ab.estPackGar)
        self.assertEqual(ab.mesContrats, [])

    # cas normal : avec estPackGar=True, l'offre donne le statut de super-abonné
    def test_creation_pack_garantie(self):
        ab = Abonnement("Pack Garantie", 150.0, estPackGar=True)
        self.assertEqual(ab.libelle, "Pack Garantie")
        self.assertEqual(ab.prix, 150.0)
        self.assertTrue(ab.estPackGar)

    # choix de la Partie 0 : jour et nuit sont de simples instances, seul le prix change
    def test_offres_jour_et_nuit(self):
        jour = Abonnement("Passager Jour", 15.0)
        nuit = Abonnement("Passager Nuit", 10.0)
        self.assertEqual((jour.libelle, jour.prix, jour.estPackGar), ("Passager Jour", 15.0, False))
        self.assertEqual((nuit.libelle, nuit.prix, nuit.estPackGar), ("Passager Nuit", 10.0, False))

    # cas normal : le contrat ajouté se retrouve dans la liste de l'offre
    def test_add_contrat(self):
        ab = Abonnement("Jour", 20.0)
        contrat = Contrat()
        ab.addContrat(contrat)
        self.assertEqual(ab.mesContrats, [contrat])

    # cas d'erreur : on refuse None
    def test_add_contrat_none_refuse(self):
        with self.assertRaises(ValueError):          # le bloc doit lever une ValueError
            Abonnement("Jour", 20.0).addContrat(None)


if __name__ == "__main__":
    unittest.main()
