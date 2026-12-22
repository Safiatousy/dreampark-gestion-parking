"""Classe Teleporteur : déplace les voitures.

Auteur : Salim Hadji Houssam
"""

from model.placement import Placement  # le téléporteur crée le Placement qui relie la voiture et la place


class Teleporteur:
    """Téléporteur de l'accès : emmène la voiture à sa place ou la rapporte au client."""

    def teleporterVoiture(self, v, p):
        """3.9 - Gare la voiture v sur la place p et renvoie le placement créé.

        Renvoie None si la place est déjà occupée : rien n'est modifié.
        """
        placement = Placement(v, p)
        # chacun garde sa trace : la place (elle devient occupée) et la voiture (elle passe dans le parking)
        if not p.addPlacementP(placement):
            return None        # place refusée : la voiture ne reçoit pas ce placement
        v.addPlacementV(placement)
        return placement

    def teleporterVoitureSuperAbonne(self, v):
        """3.9 - Super-abonné : renvoie le message disant que la voiture va à sa place réservée."""
        # pas de Placement ici : la place du super-abonné est réservée d'avance, on n'en cherche pas
        return f"Voiture {v.immatriculation} dirigée vers sa place réservée"

    def teleporterVoitureSortie(self, v):
        """Rapporte la voiture au client et libère sa place."""
        placement = v.placementEnCours()      # None pour un super-abonné (pas de placement)
        if placement is not None:
            placement.partirPlace()           # date de fin, et la place redevient libre
        v.estDansParking = False
        return f"Voiture {v.immatriculation} rendue à son propriétaire"
