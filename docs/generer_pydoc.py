"""Génère la documentation pydoc du projet dans un seul fichier : docs/documentation_pydoc.html.

À lancer depuis le dossier du projet : python3.14 docs/generer_pydoc.py

Auteur : Salim Hadji Houssam
"""
import html
import importlib
import os
import pydoc
import re
import sys
from importlib.resources import files

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "docs", "documentation_pydoc.html")
DOSSIERS = ("model", "controller", "view", "persistance")
TITRE = "DreamPark : documentation"


def lister_modules():
    """Rend les modules à documenter, classés par dossier : {dossier: [noms]}."""
    groupes = {"main": ["main"]}
    for dossier in DOSSIERS:
        fichiers = sorted(os.listdir(os.path.join(RACINE, dossier)))
        groupes[dossier] = [f"{dossier}.{f[:-3]}" for f in fichiers
                            if f.endswith(".py") and f != "__init__.py"]
    return groupes


def adapter_liens(page, nom, modules):
    """Adapte le HTML de pydoc d'un module à un fichier unique, sans chemin propre à ce poste."""
    # liens « index » et « fichier source » de l'en-tête : ils ne mènent nulle part ici
    page = re.sub(r'<a href="\.">index</a><br>', "", page)
    page = re.sub(r'<a href="file:[^"]*">([^<]*)</a>', r"\1", page)
    page = page.replace(RACINE + os.sep, "")
    # les ancres sont préfixées par le module, pour rester uniques dans le fichier
    page = re.sub(r'name="([^"]*)"', lambda m: f'id="{nom}--{m[1]}"', page)
    ancres = set(re.findall(r'id="([^"]*)"', page))

    def remplacer(lien):
        """Rend un lien interne, ou le seul texte si la cible n'est pas dans le fichier."""
        cible, texte = lien[1], lien[2]
        if cible.startswith("#"):
            ancre = f"{nom}--{cible[1:]}"
            if ancre not in ancres:    # certaines méthodes héritées n'ont pas d'ancre
                return texte
        else:
            module, _, fragment = cible.partition(".html")
            if module in DOSSIERS:
                return f'<a href="#dossier-{module}">{texte}</a>'
            if module not in modules:
                return texte
            ancre = f"{module}--{fragment[1:]}"
            # l'ancre d'un autre module n'est pas encore connue : on vise sa section
            if module != nom or ancre not in ancres:
                ancre = module
        return f'<a href="#{ancre}">{texte}</a>'

    return re.sub(r'<a href="([^"]*)"[^>]*>(.*?)</a>', remplacer, page, flags=re.DOTALL)


def assembler(groupes, pages):
    """Rend le document complet : titre, sommaire puis modules classés par dossier."""
    sommaire, corps = [], []
    for dossier, noms in groupes.items():
        liens = "".join(f'<li><a href="#{n}">{n}</a></li>' for n in noms if n in pages)
        sommaire.append(f'<li><a href="#dossier-{dossier}">{dossier}</a><ul>{liens}</ul></li>')
        corps.append(f'<h2 id="dossier-{dossier}">{dossier}</h2>')
        corps.extend(f'<section id="{n}">{pages[n]}</section>' for n in noms if n in pages)
    style = files("pydoc_data").joinpath("_pydoc.css").read_text(encoding="utf-8")
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{html.escape(TITRE)}</title>
<style>
{style}
section {{ margin-bottom: 3em; }}
</style>
</head>
<body>
<h1 id="haut">{html.escape(TITRE)}</h1>
<nav>
<h2>Sommaire</h2>
<ul>{"".join(sommaire)}</ul>
</nav>
{"".join(corps)}
<p><a href="#haut">Retour au sommaire</a></p>
</body>
</html>
"""


def main():
    """Importe les modules, génère leur documentation et écrit le fichier HTML."""
    sys.path.insert(0, RACINE)
    groupes = lister_modules()
    modules = [nom for noms in groupes.values() for nom in noms]
    pages, echecs = {}, []
    for nom in modules:
        try:
            module = importlib.import_module(nom)
        except Exception as erreur:    # on signale tous les échecs à la fin
            echecs.append(f"{nom} : {erreur!r}")
            continue
        pages[nom] = adapter_liens(pydoc.html.docmodule(module), nom, modules)
    if echecs:
        sys.exit("Import impossible, rien n'est écrit :\n" + "\n".join(echecs))
    with open(SORTIE, "w", encoding="utf-8") as fichier:
        fichier.write(assembler(groupes, pages))
    print(f"{len(pages)} modules dans {os.path.relpath(SORTIE, RACINE)} "
          f"({os.path.getsize(SORTIE)} octets)")


if __name__ == "__main__":
    main()
