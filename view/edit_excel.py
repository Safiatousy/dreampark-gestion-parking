"""Vue d'édition en Excel des statistiques.

Auteur : Salim Hadji Houssam
"""
from openpyxl import Workbook


def nomFeuille(titre):
    """Nom de feuille valide : 31 caractères au plus, sans les caractères interdits."""
    for interdit in "[]:*?/\\":
        titre = titre.replace(interdit, " ")
    return titre[:31]


def editerExcel(resultats, chemin):
    """Écrit les statistiques dans un fichier Excel, une feuille par statistique.

    resultats : dictionnaire {titre : {nom : nombre}}.
    chemin : nom du fichier à créer, par exemple "statistiques.xlsx".
    """
    classeur = Workbook()
    classeur.remove(classeur.active)   # on enlève la feuille vide créée au départ
    for titre, donnees in resultats.items():
        feuille = classeur.create_sheet(nomFeuille(titre))
        feuille.append(["Nom", "Nombre"])
        if not donnees:
            feuille.append(["(aucune donnée)"])
        for nom, nombre in donnees.items():
            feuille.append([str(nom), nombre])
    if not classeur.sheetnames:
        classeur.create_sheet("Statistiques")   # un classeur sans feuille est refusé
    classeur.save(chemin)