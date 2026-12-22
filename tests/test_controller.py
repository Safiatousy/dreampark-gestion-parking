"""Tests unitaires du contrôleur.

Auteur : Salim Hadji Houssam
"""

import unittest
from types import SimpleNamespace  # objet fabriqué à la volée avec les attributs qu'on lui donne

from controller.parking_controller import ParkingController
from model.client import Client


class TestParkingController(unittest.TestCase):

    def setUp(self):
        self.recus = []  # les clients reçus par le faux accès

        def lancer(client):
            self.recus.append(client)
            return f"Bienvenue {client.nom}"

        # faux accès : il note le client reçu et renvoie un message ; on teste ainsi le contrôleur seul,
        # sans vrai parking
        self.acces = SimpleNamespace(lancerProcedureEntree=lancer)
        self.controller = ParkingController(self.acces)

    # cas normal : le contrôleur renvoie tel quel le message de l'accès
    def test_se_garer_renvoie_le_message_de_l_acces(self):
        client = Client(1, "Alice", "Toulouse")
        message = self.controller.se_garer(client)
        self.assertEqual(message, "Bienvenue Alice")

    # cas normal : l'accès reçoit bien le client (le même objet) et une seule fois
    def test_se_garer_transmet_le_bon_client(self):
        client = Client(1, "Alice", "Toulouse")
        self.controller.se_garer(client)
        self.assertEqual(len(self.recus), 1)
        self.assertIs(self.recus[0], client)

    # cas normal : la sortie transmet le client et l'immatriculation à l'accès, et renvoie son message
    def test_reprendre_voiture_transmet_a_l_acces(self):
        sorties = []                                    # ce que le faux accès a reçu

        def sortir(client, immatriculation):
            sorties.append((client, immatriculation))
            return f"Au revoir {client.nom}"

        controller = ParkingController(SimpleNamespace(lancerProcedureSortie=sortir))
        client = Client(1, "Alice", "Toulouse")
        message = controller.reprendre_voiture(client, "AB-123-CD")
        self.assertEqual(message, "Au revoir Alice")
        self.assertEqual(sorties, [(client, "AB-123-CD")])

    # cas limite : sans immatriculation, l'accès reçoit None
    def test_reprendre_voiture_sans_immatriculation(self):
        sorties = []
        faux_acces = SimpleNamespace(lancerProcedureSortie=lambda c, i: sorties.append(i))
        ParkingController(faux_acces).reprendre_voiture(Client(1, "Alice", "Toulouse"))
        self.assertEqual(sorties, [None])

    # cas normal : le contrôleur ne dépend pas du statut du client (classique, abonné, super-abonné)
    # (faux abonnements : Client n'utilise que estPackGar et addContrat)
    def test_se_garer_pour_chaque_type_de_client(self):
        classique = Client(1, "Alice", "Toulouse")
        abonne = Client(2, "Bob", "Toulouse")
        abonne.sAbonner(SimpleNamespace(estPackGar=False, addContrat=lambda contrat: None))
        super_abonne = Client(3, "Carla", "Toulouse")
        super_abonne.sAbonner(SimpleNamespace(estPackGar=True, addContrat=lambda contrat: None))

        self.assertEqual(self.controller.se_garer(classique), "Bienvenue Alice")
        self.assertEqual(self.controller.se_garer(abonne), "Bienvenue Bob")
        self.assertEqual(self.controller.se_garer(super_abonne), "Bienvenue Carla")


# --- les services, avec de faux objets -----------------------------------------
# Tous les faux notent leurs appels dans la même liste « journal » : on vérifie ainsi l'ordre.
class FauxService:

    def __init__(self, journal):
        self.journal = journal
        self.rapport = None

    def effectuerMaintenance(self, v):
        self.journal.append("maintenance")
        self.rapport = "rapport maintenance"

    def effectuerEntretien(self):
        self.journal.append("entretien")
        self.rapport = "rapport entretien"

    def effectuerLivraison(self):
        self.journal.append("livraison effectuée")
        self.rapport = "rapport livraison"


class FauxClient:

    def __init__(self, journal, voitures, refus=None, erreur=None):
        self.journal = journal
        self.mesVoitures = voitures
        self.mesServices = []
        self.refus = refus          # message renvoyé à la place de l'enregistrement
        self.erreur = erreur        # message d'une ValueError (livraison impossible)

    def _demander(self):
        if self.erreur is not None:
            raise ValueError(self.erreur)
        if self.refus is not None:
            return self.refus
        self.journal.append("demande")
        self.mesServices.append(FauxService(self.journal))

    def demanderMaintenance(self):
        return self._demander()

    def demanderEntretien(self):
        return self._demander()

    def demanderLivraison(self, dateLiv, heure, adresseLiv):
        return self._demander()


class TestControllerServices(unittest.TestCase):

    def setUp(self):
        journal = self.journal = []
        # une voiture garée sur une place ordinaire (placementEnCours renvoie quelque chose)
        self.voiture = SimpleNamespace(immatriculation="AB-123-CD", estDansParking=True,
                                       placementEnCours=lambda: "placement")
        self.client = FauxClient(journal, [self.voiture])
        # les faux ajoutent une ligne au journal ; append renvoie None, donc « or » donne la 2e valeur
        acces = SimpleNamespace(
            lancerProcedureSortie=lambda c, i: journal.append(f"sortie {i}"),
            regarerVoiture=lambda v, avait: journal.append(f"regarée, avait une place : {avait}"))
        self.voiturier = SimpleNamespace(
            livrerVoiture=lambda v, d, h: journal.append("voiturier") or "confirmation")
        self.controller = ParkingController(acces)

    def livrer(self, immatriculation="AB-123-CD"):                     # petit outil
        return self.controller.demander_livraison(
            self.client, immatriculation, "jour", 18, "5 rue Alsace-Lorraine", self.voiturier)

    # cas normal : maintenance = demande, sortie, maintenance, retour sur une place
    def test_maintenance_enchaine_les_etapes(self):
        message = self.controller.demander_maintenance(self.client, "AB-123-CD")
        self.assertEqual(self.journal, ["demande", "sortie AB-123-CD", "maintenance",
                                        "regarée, avait une place : True"])
        self.assertEqual(message, "rapport maintenance")

    # cas normal : l'entretien suit le même enchaînement
    def test_entretien_enchaine_les_etapes(self):
        message = self.controller.demander_entretien(self.client, "AB-123-CD")
        self.assertEqual(self.journal, ["demande", "sortie AB-123-CD", "entretien",
                                        "regarée, avait une place : True"])
        self.assertEqual(message, "rapport entretien")

    # cas normal : livraison = demande, sortie, voiturier, livraison, sans retour au parking
    def test_livraison_enchaine_les_etapes(self):
        message = self.livrer()
        self.assertEqual(self.journal, ["demande", "sortie AB-123-CD", "voiturier", "livraison effectuée"])
        self.assertEqual(message, "confirmation\nrapport livraison")

    # règle : la demande de livraison garde l'immatriculation et le voiturier
    def test_livraison_liee_a_la_voiture_et_au_voiturier(self):
        self.livrer()
        service = self.client.mesServices[0]
        self.assertEqual(service.immatriculation, "AB-123-CD")
        self.assertIs(service.voiturier, self.voiturier)

    # cas particulier : sans placement (super-abonné), le contrôleur le signale à l'accès
    def test_sans_placement_le_controleur_le_signale_a_l_acces(self):
        self.voiture.placementEnCours = lambda: None
        self.controller.demander_entretien(self.client, "AB-123-CD")
        self.assertEqual(self.journal, ["demande", "sortie AB-123-CD", "entretien",
                                        "regarée, avait une place : False"])

    # cas d'erreur : voiture qui n'est pas au client, rien ne se passe pour les trois services
    def test_service_refuse_voiture_d_un_autre(self):
        attendu = "Service refusé : cette voiture n'appartient pas au client"
        self.assertEqual(self.controller.demander_maintenance(self.client, "ZZ-999-ZZ"), attendu)
        self.assertEqual(self.controller.demander_entretien(self.client, "ZZ-999-ZZ"), attendu)
        self.assertEqual(self.livrer("ZZ-999-ZZ"), attendu)
        self.assertEqual(self.journal, [])

    # cas d'erreur : voiture hors du parking, rien ne se passe pour les trois services
    def test_service_refuse_voiture_dehors(self):
        self.voiture.estDansParking = False
        attendu = "Service refusé : la voiture n'est pas dans le parking"
        self.assertEqual(self.controller.demander_maintenance(self.client, "AB-123-CD"), attendu)
        self.assertEqual(self.controller.demander_entretien(self.client, "AB-123-CD"), attendu)
        self.assertEqual(self.livrer(), attendu)
        self.assertEqual(self.journal, [])

    # cas d'erreur : le client refuse la demande (non abonné), la voiture ne sort pas
    def test_service_refuse_par_le_client(self):
        self.client.refus = "refus"
        self.assertEqual(self.controller.demander_maintenance(self.client, "AB-123-CD"), "refus")
        self.assertEqual(self.controller.demander_entretien(self.client, "AB-123-CD"), "refus")
        self.assertEqual(self.livrer(), "refus")
        self.assertEqual(self.journal, [])

    # cas d'erreur : données de livraison impossibles, la voiture ne sort pas
    def test_livraison_impossible_la_voiture_ne_sort_pas(self):
        self.client.erreur = "heure fausse"
        self.assertEqual(self.livrer(), "Service refusé : heure fausse")
        self.assertEqual(self.journal, [])
