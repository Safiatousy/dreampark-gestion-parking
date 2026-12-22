"""Éléments d'interface réutilisables par les écrans.

Auteur : Safiatou Sy
"""
import tkinter as tk


class BoutonColore(tk.Label):
    """Bouton coloré. On part d'un Label parce que tk.Button ignore les couleurs sur macOS."""

    def __init__(self, parent, texte, commande, fond, couleurTexte, fondSurvol, **options):
        """Crée le bouton et relie le clic et le survol de la souris."""
        super().__init__(parent, text=texte, bg=fond, fg=couleurTexte, cursor="hand2", **options)
        self._fond = fond
        self._fondSurvol = fondSurvol
        self._commande = commande
        self.bind("<Button-1>", lambda evenement: self._commande())
        self.bind("<Enter>", lambda evenement: self.config(bg=self._fondSurvol))
        self.bind("<Leave>", lambda evenement: self.config(bg=self._fond))

    def definirFond(self, fond, fondSurvol=None):
        """Change la couleur du bouton (sert à montrer quel écran est ouvert dans le menu)."""
        self._fond = fond
        if fondSurvol is not None:
            self._fondSurvol = fondSurvol
        self.config(bg=fond)