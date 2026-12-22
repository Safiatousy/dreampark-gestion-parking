"""Classe Place : une place du parking.

Auteurs : Safiatou Sy
"""


class Place:
    """Une place du parking, identifiée par son numéro et son niveau (ex. « A1 »)."""

    def __init__(self, numero, niveau, longueur, hauteur):
        """Crée une place libre. Longueur et hauteur sont en mètres."""
        self.numero = numero        # numéro dans son niveau (1, 2, 3...)
        self.niveau = niveau        # lettre du niveau : 'A', 'B', 'C'...
        self.longueur = longueur    # comparée à celle de la voiture pour savoir si elle rentre
        self.hauteur = hauteur      # idem pour la hauteur
        self.estLibre = True        # une place neuve est libre
        self.mesPlacements = []     # historique des voitures garées ici

    # @property : on écrit place.idPlace sans parenthèses, et la valeur est recalculée à chaque lecture
    # à partir du niveau et du numéro (deux places de niveaux différents peuvent avoir le même numéro)
    @property
    def idPlace(self):
        """Identifiant de la place : le niveau puis le numéro, ex. « A1 »."""
        return f"{self.niveau}{self.numero}"

    def addPlacementP(self, p):
        """Ajoute le placement p à la place et la rend occupée.

        Renvoie True si c'est fait, False si la place était déjà occupée (rien n'est modifié).
        """
        if not self.estLibre:
            # on répond False au lieu de lever une erreur ; l'appelant lit le résultat
            return False
        self.mesPlacements.append(p)
        self.estLibre = False
        return True
