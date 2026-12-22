"""Classe Camera : la caméra d'un accès.

Auteur : Salim Hadji Houssam
"""


class Camera:
    """Caméra de l'accès : lit les caractéristiques d'une voiture (hauteur, longueur, immatriculation)."""

    # la caméra ne fait que lire la voiture : elle ne la modifie jamais
    def capturerHauteur(self, v):
        """3.7 - Renvoie la hauteur de la voiture v."""
        return v.hauteur

    def capturerLongueur(self, v):
        """3.7 - Renvoie la longueur de la voiture v."""
        return v.longueur

    def capturerImmatr(self, v):
        """3.7 - Renvoie l'immatriculation de la voiture v."""
        return v.immatriculation

