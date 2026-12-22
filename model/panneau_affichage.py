"""Classe PanneauAffichage : le panneau d'un accès.

Auteur : Salim Hadji Houssam
"""


class PanneauAffichage:
    """Panneau situé à chaque accès : indique le nombre de places disponibles."""

    def __init__(self):
        """Crée un panneau qui n'a encore rien affiché."""
        self.texte = None        # le dernier texte affiché, None tant que rien n'a été affiché

    def afficherNbPlacesDisponibles(self, p):
        """3.10 - Affiche et renvoie le texte pour le parking p (« Parking complet » s'il n'y a plus de place)."""
        nb = p.nbPlacesLibres
        # le cas 0 a son propre message, plus clair que « 0 places disponibles »
        if nb == 0:
            self.texte = "Parking complet"
        elif nb == 1:
            self.texte = "1 place disponible"      # au singulier
        else:
            self.texte = f"{nb} places disponibles"
        return self.texte
