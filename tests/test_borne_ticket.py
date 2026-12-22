"""Tests unitaires de la classe BorneTicket.

Auteur : Salim Hadji Houssam
"""

import unittest
from types import SimpleNamespace  # objet fabriqué à la volée avec les attributs qu'on lui donne

from model.borne_ticket import BorneTicket


# faux client : la borne ne lit que nom, estAbonne et estSuperAbonne, donc on évite la vraie classe Client
# (un super-abonné est aussi abonné, comme dans le vrai Client)
def faux_client(nom="Dupont", abonne=False, super_abonne=False):
    return SimpleNamespace(nom=nom, estAbonne=abonne or super_abonne, estSuperAbonne=super_abonne)


class TestBorneTicket(unittest.TestCase):
    def setUp(self):
        self.borne = BorneTicket()

    # cas normal : sans abonnement, le statut est « classique »
    def test_statut_client_classique(self):
        self.assertEqual(self.borne.recupererInfosCarte(faux_client()), "classique")

    # cas normal : abonné ordinaire
    def test_statut_client_abonne(self):
        self.assertEqual(self.borne.recupererInfosCarte(faux_client(abonne=True)), "abonné")

    # cas limite : un super-abonné est aussi abonné, la borne doit répondre « super-abonné »
    def test_statut_client_super_abonne(self):
        self.assertEqual(self.borne.recupererInfosCarte(faux_client(super_abonne=True)), "super-abonné")

    # cas normal : les deux modes de paiement sont annoncés
    def test_type_paiement(self):
        texte = self.borne.proposerTypePaiement()
        self.assertIn("carte", texte)
        self.assertIn("espèces", texte)

    # cas normal : un client classique voit toutes les offres du parking (faux parking : seule mesAbonnements compte)
    def test_abonnements_proposes_a_un_client_classique(self):
        parking = SimpleNamespace(mesAbonnements=[
            SimpleNamespace(libelle="Pack Garantie", prix=150.0),
            SimpleNamespace(libelle="Formule Classique", prix=60.0),
        ])
        texte = self.borne.proposerAbonnements(faux_client(), parking)
        self.assertIn("Pack Garantie", texte)
        self.assertIn("Formule Classique", texte)

    # cas limite : un client déjà abonné reçoit un message au lieu de la liste
    def test_pas_d_abonnement_propose_a_un_abonne(self):
        parking = SimpleNamespace(mesAbonnements=[])
        texte = self.borne.proposerAbonnements(faux_client(abonne=True), parking)
        self.assertIn("déjà abonné", texte)

    # cas normal : les trois services sont annoncés
    def test_services(self):
        texte = self.borne.proposerServices()
        for service in ("Livraison", "entretien", "maintenance"):
            self.assertIn(service, texte)

    # cas normal : le ticket d'un client ordinaire porte son nom, sans mention de place réservée
    def test_ticket_client_normal(self):
        self.assertEqual(self.borne.delivrerTicket(faux_client()), "Ticket délivré à Dupont")

    # cas limite : le ticket d'un super-abonné indique sa place réservée
    def test_ticket_super_abonne_indique_la_place_reservee(self):
        ticket = self.borne.delivrerTicket(faux_client(super_abonne=True))
        self.assertIn("place réservée", ticket)


if __name__ == "__main__":
    unittest.main()
