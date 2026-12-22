"""Vue d'édition en HTML des statistiques.

Auteur : Salim Hadji Houssam
"""
from html import escape


def editerHtml(resultats):
    """Met les statistiques en forme sous forme de page HTML.

    resultats : dictionnaire {titre : {nom : nombre}}.
    Renvoie le texte HTML.
    """
    lignes = [
        "<!DOCTYPE html>",
        '<html lang="fr">',
        '<head><meta charset="utf-8"><title>Statistiques du parking</title></head>',
        "<body>",
        "<h1>Statistiques du parking</h1>",
    ]
    for titre, donnees in resultats.items():
        lignes.append(f"<h2>{escape(titre)}</h2>")
        if not donnees:
            lignes.append("<p>(aucune donnée)</p>")
            continue
        lignes.append('<table border="1">')
        for nom, nombre in donnees.items():
            lignes.append(f"<tr><td>{escape(str(nom))}</td><td>{nombre}</td></tr>")
        lignes.append("</table>")
    lignes.append("</body>")
    lignes.append("</html>")
    return "\n".join(lignes)