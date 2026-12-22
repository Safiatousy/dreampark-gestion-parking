"""Point d'entrée de DreamPark : on assemble le modèle, le contrôleur et la vue, puis on lance la fenêtre.

Auteur : Safiatou Sy
"""
import os
import sqlite3

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.parking import Parking
from model.statistiques import Statistiques
from persistance.sqlite_depot import SqliteDepot
from view.main_window import FenetrePrincipale

# la base est rangée dans le dossier du projet, quel que soit le dossier d'où on lance l'application
CHEMIN_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parking.db")


def creerOffres(parking):
    """Déclare les offres d'abonnement proposées par le parking (prix choisis par l'équipe)."""
    parking.addAbonnement(Abonnement("Abonné", 30.0))
    parking.addAbonnement(Abonnement("Super-abonné (Pack Garantie)", 60.0, estPackGar=True))   # donne le statut de super-abonné


def main():
    """Assemble l'application, recharge les données puis ouvre la fenêtre."""
    parking = Parking()
    creerOffres(parking)
    acces = Acces(parking)
    clients = []                                    # la liste des clients, partagée avec les statistiques
    statistiques = Statistiques(parking, clients)
    try:
        depot = SqliteDepot(CHEMIN_BASE)
    except sqlite3.Error:          # fichier illisible : on démarre sans sauvegarde, sans y toucher
        depot = None
    controleur = ParkingController(acces, statistiques, depot)
    message = controleur.charger(clients)           # après les offres : les prix enregistrés passent devant
    fenetre = FenetrePrincipale(controleur, clients)
    fenetre.afficherMessage(message)
    fenetre.mainloop()


if __name__ == "__main__":
    main()
