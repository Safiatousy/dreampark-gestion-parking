"""Tests unitaires de la classe Client.

Auteur : Salim Hadji Houssam
"""

import sys
import unittest
from datetime import date
from types import SimpleNamespace  # SimpleNamespace : un objet fabriqué à la volée avec les attributs qu'on lui donne
from unittest.mock import patch

from model.abonnement import Abonnement
from model.client import Client


# faux services : on teste les demandes du client sans dépendre des classes de model/service.py
class FauxService:
    def __init__(self, *args):
        self.args = args # tuple des arguments reçus à la création (ex. : date, date de livraison, heure, adresse)


class FauxMaintenance(FauxService):
    pass


class FauxEntretien(FauxService):
    pass


class FauxLivraison(FauxService):
    pass


# un faux module « service » : il a les trois noms que Client va chercher avec « from model.service import ... »
FAUX_MODULE_SERVICE = SimpleNamespace(
    Maintenance=FauxMaintenance, Entretien=FauxEntretien, Livraison=FauxLivraison
)


class TestClient(unittest.TestCase):
    def setUp(self):
        self.client = Client(1, "Dupont", "12 rue des Lilas, Toulouse")
        # faux abonnements : Client n'utilise que estPackGar et addContrat (qui ne fait rien ici)
        self.abo_classique = SimpleNamespace(libelle="Formule Classique", estPackGar=False,
                                             addContrat=lambda contrat: None)
        self.pack_garanti = SimpleNamespace(libelle="Pack Garantie", estPackGar=True,
                                            addContrat=lambda contrat: None)

    # cas normal : un client neuf garde ses informations, sans voiture ni service
    def test_creation_client(self):
        self.assertEqual(self.client.idClient, 1)
        self.assertEqual(self.client.nom, "Dupont")
        self.assertEqual(self.client.adresse, "12 rue des Lilas, Toulouse")
        self.assertEqual(self.client.mesVoitures, [])
        self.assertEqual(self.client.mesServices, [])

    # cas normal : deux clients sont deux objets, reconnus par leur idClient
    def test_deux_clients_distincts(self):
        autre = Client(2, "Martin", "3 avenue Jaurès, Toulouse")
        self.assertEqual((autre.idClient, autre.nom), (2, "Martin"))
        self.assertEqual((self.client.idClient, self.client.nom), (1, "Dupont"))   # le premier n'a pas changé

    # cas normal : sans abonnement, le client est « classique »
    def test_client_classique_au_depart(self):
        self.assertFalse(self.client.estAbonne)
        self.assertFalse(self.client.estSuperAbonne)

    # cas normal : un abonnement ordinaire rend abonné, mais pas super-abonné
    def test_s_abonner(self):
        self.client.sAbonner(self.abo_classique)
        self.assertTrue(self.client.estAbonne)
        self.assertFalse(self.client.estSuperAbonne)

    # cas normal : le Pack Garantie rend super-abonné
    def test_s_abonner_pack_garanti_donne_super_abonne(self):
        self.client.sAbonner(self.pack_garanti)
        self.assertTrue(self.client.estAbonne)
        self.assertTrue(self.client.estSuperAbonne)

    # cas limite : s'abonner deux fois ne cumule pas les abonnements, le dernier remplace le précédent
    def test_s_abonner_deux_fois_ne_cree_pas_de_doublon(self):
        self.client.sAbonner(self.abo_classique)
        self.client.sAbonner(self.pack_garanti)
        self.assertIs(self.client.monAbonnement, self.pack_garanti)

    # cas normal : se désabonner remet le client en « classique »
    def test_se_desabonner(self):
        self.client.sAbonner(self.abo_classique)
        self.client.seDesabonner()
        self.assertFalse(self.client.estAbonne)

    # cas limite : se désabonner sans abonnement ne doit pas lever d'erreur
    def test_se_desabonner_sans_abonnement(self):
        self.client.seDesabonner()
        self.assertFalse(self.client.estAbonne)

    # cas normal : s'abonner crée un contrat en cours, rangé dans l'offre (vraie classe Abonnement)
    def test_s_abonner_cree_un_contrat(self):
        offre = Abonnement("Jour", 20.0)
        self.client.sAbonner(offre)
        self.assertTrue(self.client.monContrat.estEnCours)
        self.assertEqual(offre.mesContrats, [self.client.monContrat])

    # cas normal : se désabonner rompt le contrat, qui reste dans l'historique de l'offre
    def test_se_desabonner_rompt_le_contrat(self):
        offre = Abonnement("Jour", 20.0)
        self.client.sAbonner(offre)
        contrat = self.client.monContrat
        self.client.seDesabonner()
        self.assertFalse(contrat.estEnCours)
        self.assertIsNotNone(contrat.dateFin)
        self.assertIsNone(self.client.monContrat)
        self.assertEqual(offre.mesContrats, [contrat])

    # règle : se réabonner, même à la même offre, rompt l'ancien contrat et en crée un nouveau
    def test_reabonnement_rompt_l_ancien_contrat(self):
        offre = Abonnement("Jour", 20.0)
        self.client.sAbonner(offre)
        ancien = self.client.monContrat
        self.client.sAbonner(offre)
        nouveau = self.client.monContrat
        self.assertIsNot(nouveau, ancien)
        self.assertFalse(ancien.estEnCours)
        self.assertTrue(nouveau.estEnCours)
        self.assertEqual(offre.mesContrats, [ancien, nouveau])

    # cas normal : nouvelleVoiture crée de vraies Voiture (classe simple, pas besoin de faux) et les range
    def test_nouvelle_voiture(self):
        v1 = self.client.nouvelleVoiture("AB-123-CD", 1.5, 2.4)
        v2 = self.client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.assertEqual(len(self.client.mesVoitures), 2)
        self.assertIn(v1, self.client.mesVoitures)
        self.assertIn(v2, self.client.mesVoitures)

    # règle : la voiture créée connaît son propriétaire
    def test_nouvelle_voiture_connait_son_proprietaire(self):
        voiture = self.client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.assertIs(voiture.proprietaire, self.client)

    # cas limite : sans voiture, aucune fréquentation
    def test_nb_frequentations_sans_voiture(self):
        self.assertEqual(self.client.nbFrequentations, 0)

    # cas normal : les fréquentations sont la somme des passages de toutes les voitures
    # (fausses voitures : seul nbPassages compte ici, le comptage lui-même est testé dans test_voiture.py)
    def test_nb_frequentations_additionne_les_passages(self):
        self.client.mesVoitures.append(SimpleNamespace(nbPassages=2))
        self.client.mesVoitures.append(SimpleNamespace(nbPassages=1))
        self.assertEqual(self.client.nbFrequentations, 3)

    # cas normal : la maintenance crée un service et l'ajoute au client
    # (patch.dict remplace model.service par le faux le temps du « with », puis remet l'original)
    def test_demander_maintenance(self):
        self.client.sAbonner(self.abo_classique)       # les services sont réservés aux abonnés
        with patch.dict(sys.modules, {"model.service": FAUX_MODULE_SERVICE}):
            self.client.demanderMaintenance()
        self.assertEqual(len(self.client.mesServices), 1)
        self.assertIsInstance(self.client.mesServices[0], FauxMaintenance)

    # cas normal : idem pour l'entretien
    def test_demander_entretien(self):
        self.client.sAbonner(self.abo_classique)
        with patch.dict(sys.modules, {"model.service": FAUX_MODULE_SERVICE}):
            self.client.demanderEntretien()
        self.assertEqual(len(self.client.mesServices), 1)
        self.assertIsInstance(self.client.mesServices[0], FauxEntretien)

    # cas normal : la livraison reçoit la date, l'heure et l'adresse demandées (args[0] est la date du jour)
    def test_demander_livraison(self):
        self.client.sAbonner(self.abo_classique)
        with patch.dict(sys.modules, {"model.service": FAUX_MODULE_SERVICE}):
            self.client.demanderLivraison(date(2026, 12, 1), 18, "5 rue Alsace-Lorraine")
        service = self.client.mesServices[0]
        self.assertIsInstance(service, FauxLivraison)
        self.assertEqual(service.args[1:], (date(2026, 12, 1), 18, "5 rue Alsace-Lorraine"))

    # cas limite : plusieurs demandes se cumulent dans mesServices, la seconde n'écrase pas la première
    def test_plusieurs_demandes_s_accumulent(self):
        self.client.sAbonner(self.abo_classique)
        with patch.dict(sys.modules, {"model.service": FAUX_MODULE_SERVICE}):
            self.client.demanderMaintenance()
            self.client.demanderEntretien()
        self.assertEqual(len(self.client.mesServices), 2)

    # cas d'erreur : un client classique est refusé pour les trois services, rien n'est enregistré
    def test_services_refuses_a_un_client_classique(self):
        refus = Client.MESSAGE_SERVICE_REFUSE
        self.assertEqual(self.client.demanderMaintenance(), refus)
        self.assertEqual(self.client.demanderEntretien(), refus)
        self.assertEqual(self.client.demanderLivraison(date(2026, 12, 1), 18, "5 rue Alsace-Lorraine"), refus)
        self.assertEqual(self.client.mesServices, [])

    # cas limite : un client qui s'est désabonné redevient classique, il est refusé
    def test_service_refuse_apres_desabonnement(self):
        self.client.sAbonner(self.abo_classique)
        self.client.seDesabonner()
        self.assertEqual(self.client.demanderEntretien(), Client.MESSAGE_SERVICE_REFUSE)
        self.assertEqual(self.client.mesServices, [])

    # cas limite : un super-abonné est aussi abonné, il a droit aux services (vraies classes de service)
    def test_service_accepte_pour_un_super_abonne(self):
        self.client.sAbonner(self.pack_garanti)
        self.assertIsNone(self.client.demanderEntretien())     # pas de message de refus
        self.assertEqual(len(self.client.mesServices), 1)

    # cas normal : entrerParking ne fait que passer la main à l'accès ; on utilise un faux accès
    # pour tester Client tout seul, sans vrai parking
    def test_entrer_parking_delegue_a_l_acces(self):
        faux_acces = SimpleNamespace(lancerProcedureEntree=lambda c: f"entrée de {c.nom}")
        self.assertEqual(self.client.entrerParking(faux_acces), "entrée de Dupont")


if __name__ == "__main__":
    unittest.main()
