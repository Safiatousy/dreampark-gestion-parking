"""Écran d'accueil : logo, nombre de places disponibles et bouton Entrer.

Auteur : Safiatou Sy
"""
import tkinter as tk

from view.widgets import BoutonColore

FOND = "#0b1220"
CYAN = "#22d3ee"
CYAN_SURVOL = "#67e8f9"
TEXTE_CLAIR = "#ffffff"
TEXTE_DOUX = "#9db4d6"
ORANGE = "#ffa500"


class EcranAccueil(tk.Frame):
    """Premier écran de l'application."""

    def __init__(self, parent, controleur, actionEntrer):
        """Construit le logo, le panneau et le bouton Entrer."""
        super().__init__(parent, bg=FOND)
        self.controleur = controleur
        # tout le contenu est dans un cadre placé au centre de la fenêtre
        centre = tk.Frame(self, bg=FOND)
        centre.place(relx=0.5, rely=0.5, anchor="center")

        self._dessinerLogo(centre).pack()
        tk.Label(centre, text="DreamPark", bg=FOND, fg=TEXTE_CLAIR,
                 font=("Arial", 44, "bold")).pack(pady=(14, 0))
        tk.Label(centre, text="Bienvenue dans le parking", bg=FOND, fg=TEXTE_DOUX,
                 font=("Arial", 15)).pack(pady=(0, 22))

        # le panneau lumineux : cadre noir avec un fin liseré
        cadrePanneau = tk.Frame(centre, bg="#1f2937", padx=2, pady=2)
        cadrePanneau.pack(pady=(0, 26))
        self.panneau = tk.Label(cadrePanneau, bg="#000000", fg=ORANGE, padx=26, pady=10,
                                font=("Courier New", 16, "bold"))
        self.panneau.pack()

        BoutonColore(centre, "Entrer", actionEntrer, CYAN, "#0b1220", CYAN_SURVOL,
                     font=("Arial", 15, "bold"), padx=56, pady=12).pack()
        tk.Label(centre, text="Projet L3 MIASHS · Université Toulouse Jean-Jaurès · "
                              "Safiatou Sy et Salim Hadji Houssam",
                 bg=FOND, fg=TEXTE_DOUX, font=("Arial", 9)).pack(pady=(46, 0))
        self.rafraichir()

    def _dessinerLogo(self, parent):
        """Dessine le carré arrondi avec la lettre P."""
        toile = tk.Canvas(parent, width=80, height=80, bg=FOND, highlightthickness=0)
        # un polygone lissé (smooth) dont les coins sont doublés donne un carré aux coins arrondis
        a, b = 4, 76
        points = [a + 14, a, b - 14, a, b, a, b, a + 14, b, b - 14, b, b, b - 14, b,
                  a + 14, b, a, b, a, b - 14, a, a + 14, a, a]
        toile.create_polygon(points, smooth=True, fill=CYAN, outline=CYAN)
        toile.create_text(40, 40, text="P", fill=FOND, font=("Arial", 38, "bold"))
        return toile

    def rafraichir(self):
        """Met à jour le panneau avec l'état actuel du parking."""
        self.panneau.config(text=self.controleur.texte_panneau())