"""Vue d'édition en texte des statistiques.

Auteur : Salim Hadji Houssam
"""


def editerTexte(resultats):
    """Met les statistiques en forme sous forme de texte.

    resultats : dictionnaire {titre : {nom : nombre}}.
    Renvoie le texte.
    """
    lignes = []
    for titre, donnees in resultats.items():
        lignes.append(titre)
        if not donnees:
            lignes.append("  (aucune donnée)")
        for nom, nombre in donnees.items():
            lignes.append(f"  {nom} : {nombre}")
        lignes.append("")
    return "\n".join(lignes)