"""Classe Voiture : un véhicule et ses placements.

Auteurs : Safiatou Sy
"""

from datetime import datetime


class Voiture:
    """Un véhicule qui se présente au parking. Elle garde l'historique de ses placements."""

    def __init__(self, immatriculation, hauteur, longueur):
        """Crée une voiture à partir de son immatriculation et de ses dimensions en mètres."""
        self.immatriculation = immatriculation  # identifiant de la voiture, ex. "AB-123-CD"
        # la hauteur et la longueur servent à chercher une place assez grande (voir Parking._estCompatible)
        self.hauteur = hauteur
        self.longueur = longueur
        self.estDansParking = False   # une voiture neuve est dehors
        self.mesPlacements = []       # tout l'historique, pas seulement le placement actuel
        self.proprietaire = None      # le Client propriétaire, renseigné par Client.nouvelleVoiture
        self.mesPassagesSuperAbonne = []   # les dates d'entrée en super-abonné (il n'a pas de Placement)
    def placementEnCours(self):
        """Renvoie le placement actuel de la voiture, ou None si elle n'en a pas."""
        for placement in self.mesPlacements:
            if placement.estEnCours:
                return placement
        return None

    def addPlacementV(self, p):
        """Ajoute le placement p à l'historique et marque la voiture comme garée.

        Lève une ValueError si p vaut None. L'ancien placement en cours est fermé.
        """
        if p is None:
            # on refuse None tout de suite pour ne pas le ranger dans l'historique
            raise ValueError("Le placement ne peut pas être None.")
        # une voiture n'a qu'un seul placement en cours : on ferme l'ancien avant d'ajouter le nouveau
        ancien = self.placementEnCours()
        if ancien is not None:
            # partirPlace date la fin de l'ancien placement et libère l'ancienne place
            ancien.partirPlace()
        self.mesPlacements.append(p)
        # à faire en dernier : partirPlace vient de mettre estDansParking à False
        self.estDansParking = True

    @property
    def nbPassages(self):
        """Nombre de passages : les placements qui ne sont pas un retour de service, plus les entrées de super-abonné."""
        nb = 0
        for placement in self.mesPlacements:
            if not placement.retourService:
                nb += 1
        return nb + len(self.mesPassagesSuperAbonne)

    def addPassageSuperAbonne(self, dateEntree=None):
        """Note l'entrée d'un super-abonné. Sans dateEntree, on prend l'instant présent."""
        self.mesPassagesSuperAbonne.append(dateEntree if dateEntree is not None else datetime.now())
