"""Classe Placement : le passage d'une voiture sur une place.

Auteurs : Safiatou Sy
"""

from datetime import datetime


class Placement:
    """Le lien entre une voiture et la place qu'elle occupe, avec ses dates."""

    def __init__(self, voiture, place, dateDebut=None):
        """Crée un placement en cours. Sans dateDebut, on prend l'instant présent."""
        # ce constructeur ne relie rien : c'est le Teleporteur qui appelle addPlacementP et addPlacementV
        self.voiture = voiture
        self.place = place
        # le cas normal : la voiture vient d'arriver, donc le placement commence maintenant
        self.dateDebut = dateDebut if dateDebut is not None else datetime.now()
        self.dateFin = None      # reste vide tant que la voiture est garée
        self.retourService = False   # vrai pour le retour après une maintenance ou un entretien

    @property
    def estEnCours(self):
        """Vrai tant que le placement n'a pas de date de fin."""
        return self.dateFin is None

    def partirPlace(self):
        """Termine le placement : la voiture quitte sa place et la place redevient libre.

        Renvoie True si c'est fait, False si le placement était déjà terminé (rien n'est modifié).
        """
        # un placement déjà terminé ne doit plus rien changer : sinon on écraserait sa date de fin
        # et on pourrait déclarer "dehors" une voiture garée ailleurs entre-temps
        if not self.estEnCours:
            return False
        self.dateFin = datetime.now()      # on note l'instant du départ
        self.place.estLibre = True         # la place peut accueillir une autre voiture
        self.voiture.estDansParking = False  # la voiture est dehors (addPlacementV avait mis True)
        return True                        # même convention que addPlacementP : True = fait
