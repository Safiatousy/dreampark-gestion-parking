"""Tests de la création des clients par le contrôleur (écran Clients).

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.parking import Parking


class FauxAcces:
    """Un accès réduit à ce que le contrôleur lit : le parking."""

    def __init__(self, parking):
        """Garde le parking."""
        self.monParking = parking


class TestControllerClients(unittest.TestCase):
    """Création et description des clients."""
    def setUp(self):
        """Un parking avec deux offres et une liste de clients vide."""
        Parking.reset()
        self.parking = Parking()
        self.parking.addAbonnement(Abonnement("Abonnement standard", 20.0))
        self.parking.addAbonnement(Abonnement("Pack Garantie", 60.0, estPackGar=True))
        self.controleur = ParkingController(FauxAcces(self.parking))
        self.clients = []

    def tearDown(self):
        """Oublie le parking."""
        Parking.reset()

    def ajouter(self, nom="Awa Diallo", adresse="12 rue des Lilas", offre=None,
                immatriculation="AB-123-CD", hauteur="1.5", longueur="4.2"):
        """Ajoute un client avec des valeurs correctes par défaut."""
        return self.controleur.ajouter_client(self.clients, nom, adresse, offre,
                                              immatriculation, hauteur, longueur)

    # les cas acceptés
    def test_client_classique(self):
        """Sans offre, le client est classique."""
        client, message = self.ajouter()
        self.assertIsNotNone(client)
        self.assertFalse(client.estAbonne)
        self.assertEqual(self.clients, [client])
        self.assertEqual(len(client.mesVoitures), 1)
        self.assertIn("Classique", message)

    def test_client_abonne(self):
        """Avec une offre, le client est abonné."""
        client, message = self.ajouter(offre="Abonnement standard")
        self.assertTrue(client.estAbonne)
        self.assertFalse(client.estSuperAbonne)
        self.assertIn("Abonné", message)

    def test_client_super_abonne_avec_le_pack_garantie(self):
        """Le Pack Garantie fait un super-abonné."""
        client, message = self.ajouter(offre="Pack Garantie")
        self.assertTrue(client.estSuperAbonne)
        self.assertIn("Super-abonné", message)

    def test_la_voiture_porte_les_donnees_saisies(self):
        """La voiture reprend la saisie, nettoyée."""
        client, _ = self.ajouter(immatriculation="  ab-123-cd ", hauteur="1,45", longueur="4,05")
        voiture = client.mesVoitures[0]
        self.assertEqual(voiture.immatriculation, "AB-123-CD")     # espaces retirés, majuscules
        self.assertEqual(voiture.hauteur, 1.45)                     # virgule acceptée
        self.assertEqual(voiture.longueur, 4.05)

    def test_les_numeros_se_suivent(self):
        """Chaque nouveau client reçoit le numéro suivant."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        deuxieme, _ = self.ajouter(nom="Karim", immatriculation="BB-222-BB")
        self.assertEqual((premier.idClient, deuxieme.idClient), (1, 2))

    # les refus : rien n'est ajouté
    def assertRefus(self, resultat):
        """Vérifie que le client est refusé et que rien n'est ajouté."""
        client, message = resultat
        self.assertIsNone(client)
        self.assertTrue(message.startswith("Client refusé"))
        self.assertEqual(self.clients, [])

    def test_nom_vide(self):
        """Le nom est obligatoire."""
        self.assertRefus(self.ajouter(nom="   "))

    def test_nom_avec_des_lettres_accents_tirets_apostrophes(self):
        """Les noms de personnes usuels sont acceptés."""
        for i, nom in enumerate(("Awa Diallo", "Jean-Pierre", "Zoé Léa", "Dell'Aqua", "Ñuñez")):
            client, _ = self.ajouter(nom=nom, immatriculation=f"ZZ-{i}00-ZZ")
            self.assertIsNotNone(client, nom)

    def test_nom_avec_chiffres_ou_symboles_refuse(self):
        """Un nom qui contient autre chose que des lettres est refusé avec un message."""
        for nom in ("Awa2", "1234", "Awa_D", "Awa@", "- ", "-Awa", "Awa-"):
            client, message = self.ajouter(nom=nom)
            self.assertIsNone(client, nom)
            self.assertEqual(message, "Client refusé : le nom ne doit contenir que des lettres")
        self.assertEqual(self.clients, [])

    def test_adresse_vide(self):
        """L'adresse est obligatoire."""
        self.assertRefus(self.ajouter(adresse=""))

    def test_immatriculation_vide(self):
        """L'immatriculation est obligatoire."""
        self.assertRefus(self.ajouter(immatriculation=" "))

    def test_hauteur_pas_un_nombre(self):
        """Une hauteur écrite en lettres est refusée."""
        self.assertRefus(self.ajouter(hauteur="grande"))

    def test_longueur_negative_ou_nulle(self):
        """Les dimensions doivent être positives."""
        self.assertRefus(self.ajouter(longueur="-4"))
        self.assertRefus(self.ajouter(hauteur="0"))

    def test_dimensions_non_finies(self):
        """nan, inf et -inf sont refusés pour la hauteur comme pour la longueur."""
        for texte in ("nan", "inf", "-inf"):
            for resultat in (self.ajouter(hauteur=texte), self.ajouter(longueur=texte)):
                self.assertRefus(resultat)
                self.assertIn("nombres finis", resultat[1])

    def test_trouver_client(self):
        """On retrouve un client par son numéro, et None si le numéro n'existe pas."""
        client, _ = self.ajouter()
        self.assertIs(self.controleur.trouver_client(self.clients, 1), client)
        self.assertIsNone(self.controleur.trouver_client(self.clients, 99))
        self.assertIsNone(self.controleur.trouver_client(self.clients, None))

    def test_offre_inconnue(self):
        """Une offre inconnue fait refuser le client."""
        self.assertRefus(self.ajouter(offre="Offre fantôme"))

    def test_immatriculation_deja_connue(self):
        """Deux voitures ne peuvent pas avoir la même immatriculation."""
        self.ajouter()
        client, message = self.ajouter(nom="Autre", immatriculation="ab-123-cd")
        self.assertIsNone(client)
        self.assertIn("existe déjà", message)
        self.assertEqual(len(self.clients), 1)

    # un client déjà enregistré n'est pas créé deux fois
    def test_meme_personne_pas_de_deuxieme_client(self):
        """Même nom et même adresse : la voiture est ajoutée au client existant."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        deuxieme, message = self.ajouter(immatriculation="BB-222-BB")
        self.assertIs(deuxieme, premier)
        self.assertEqual(len(self.clients), 1)
        self.assertEqual([v.immatriculation for v in premier.mesVoitures], ["AA-111-AA", "BB-222-BB"])
        self.assertIn("déjà enregistré (n°1)", message)

    def test_meme_personne_majuscules_et_espaces_ignores(self):
        """« awa   DIALLO » (espaces en trop) et « Awa Diallo » sont la même personne."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        deuxieme, _ = self.ajouter(nom="  awa   DIALLO ", adresse="12  RUE des lilas", immatriculation="BB-222-BB")
        self.assertIs(deuxieme, premier)

    def test_meme_nom_autre_adresse_est_un_autre_client(self):
        """Deux personnes peuvent porter le même nom : l'adresse les distingue."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        autre, _ = self.ajouter(adresse="3 avenue Foch", immatriculation="BB-222-BB")
        self.assertIsNot(autre, premier)
        self.assertEqual((premier.idClient, autre.idClient), (1, 2))

    def test_client_existant_garde_son_abonnement(self):
        """L'offre saisie n'est pas appliquée à un client déjà enregistré."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        _, message = self.ajouter(offre="Pack Garantie", immatriculation="BB-222-BB")
        self.assertFalse(premier.estAbonne)
        self.assertIn("son abonnement n'est pas modifié", message)

    def test_client_existant_voiture_refusee(self):
        """Une plaque déjà connue est refusée, même pour un client existant."""
        premier, _ = self.ajouter(immatriculation="AA-111-AA")
        client, message = self.ajouter(immatriculation="AA-111-AA")
        self.assertIsNone(client)
        self.assertIn("existe déjà", message)
        self.assertEqual(len(premier.mesVoitures), 1)

    def test_ajouter_voiture(self):
        """On ajoute une voiture à un client choisi."""
        client, _ = self.ajouter()
        voiture, message = self.controleur.ajouter_voiture(self.clients, client, " cc-333-cc ", "1,6", "4,3")
        self.assertIs(client.mesVoitures[-1], voiture)
        self.assertEqual(voiture.immatriculation, "CC-333-CC")
        self.assertIn("ajoutée au compte de Awa Diallo", message)

    def test_ajouter_voiture_refusee(self):
        """Plaque vide, plaque connue ou dimensions fausses : refus, rien n'est ajouté."""
        client, _ = self.ajouter()
        for plaque, hauteur in ((" ", "1.5"), ("AB-123-CD", "1.5"), ("DD-444-DD", "grande"), ("DD-444-DD", "-1")):
            voiture, message = self.controleur.ajouter_voiture(self.clients, client, plaque, hauteur, "4.2")
            self.assertIsNone(voiture)
            self.assertTrue(message.startswith("Voiture refusée"))
        self.assertEqual(len(client.mesVoitures), 1)

    # l'affichage
    def test_noms_offres(self):
        """Les offres sont données dans l'ordre du parking."""
        self.assertEqual(self.controleur.noms_offres(), ["Abonnement standard", "Pack Garantie"])

    def test_description_des_clients(self):
        """Une ligne par client, avec son type."""
        self.ajouter(offre="Pack Garantie")
        self.ajouter(nom="Karim", immatriculation="EF-456-GH")
        lignes = self.controleur.description_clients(self.clients)
        self.assertEqual(lignes[0], (1, "Awa Diallo", "Super-abonné", "AB-123-CD", 0))
        self.assertEqual(lignes[1][2], "Classique")

    def test_description_sans_client(self):
        """Sans client, aucune ligne."""
        self.assertEqual(self.controleur.description_clients([]), [])


if __name__ == "__main__":
    unittest.main()