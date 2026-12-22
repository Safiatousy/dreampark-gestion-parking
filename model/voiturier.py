"""Classe Voiturier : livre les voitures.

Auteur : Safiatou Sy
"""


class Voiturier:
    """Un voiturier : il prend en charge une voiture pour la livrer au client."""

    def __init__(self, numVoiturier):
        """Crée un voiturier à partir de son numéro (c'est son identifiant)."""
        self.numVoiturier = numVoiturier

    def livrerVoiture(self, v, date, heure):
        """Prend en charge la voiture v pour la livrer à la date et à l'heure demandées.

        Renvoie un texte de confirmation. Lève une ValueError si la voiture ou la date
        manque, ou si l'heure n'est pas comprise entre 0 et 23.
        """
        # on refuse les données impossibles tout de suite, comme addPlacementV refuse None
        if v is None:
            raise ValueError("La voiture ne peut pas être None.")
        if date is None:
            raise ValueError("La date de livraison ne peut pas être None.")
        if not 0 <= heure <= 23:           # une heure de la journée : de 0h à 23h
            raise ValueError("L'heure doit être comprise entre 0 et 23.")
        # le voiturier confirme sa prise en charge, avec les infos qu'on lui a données
        # (comme Acces, il renvoie un texte ; strftime écrit la date en jour/mois/année)
        return (f"Le voiturier n°{self.numVoiturier} livre la voiture "
                f"{v.immatriculation} le {date.strftime('%d/%m/%Y')} à {heure}h")
