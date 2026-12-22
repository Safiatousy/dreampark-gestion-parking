"""Écran « Statistiques » : affichage des statistiques et export en texte, HTML ou Excel.

Auteur : Safiatou Sy
"""
import tkinter as tk
from tkinter import filedialog

from view.widgets import BoutonColore

FOND_PAGE = "#f2f5f8"
BLANC = "#ffffff"
BORD = "#d5dce3"
TEXTE = "#1b2733"
TEXTE_DOUX = "#3d4a57"
VERT = "#0f766e"
VERT_SURVOL = "#115e59"
# format -> (nom du fichier proposé, extension, nom du type de fichier)
FORMATS = {
    "texte": ("statistiques.txt", ".txt", "Fichier texte"),
    "html": ("statistiques.html", ".html", "Page HTML"),
    "excel": ("statistiques.xlsx", ".xlsx", "Classeur Excel"),
}


class EcranStatistiques(tk.Frame):
    """Le seuil, un bouton Afficher, trois boutons d'export et une zone de texte pour le résultat."""

    def __init__(self, parent, controleur, afficherMessage):
        """Construit l'écran et ses zones."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.afficherMessage = afficherMessage

        carte = tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=14)
        carte.pack(fill="both", expand=True)

        barre = tk.Frame(carte, bg=BLANC)
        barre.pack(fill="x")
        tk.Label(barre, text="Seuil des clients réguliers", bg=BLANC, fg=TEXTE_DOUX,
                 font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w")
        self.seuil = tk.StringVar(value="3")
        tk.Entry(barre, textvariable=self.seuil, width=8, font=("Arial", 11), relief="flat",
                 highlightthickness=1, highlightbackground="#9aa7b4", highlightcolor=VERT).grid(
            row=1, column=0, sticky="w", padx=(0, 14), ipady=5)
        BoutonColore(barre, "Afficher", self.afficher, VERT, "#ffffff", VERT_SURVOL,
                     font=("Arial", 11, "bold"), padx=12, pady=6).grid(row=1, column=1, padx=(0, 8))
        for colonne, (format_edition, texte) in enumerate((("texte", "Exporter en texte"),
                                                           ("html", "Exporter en HTML"),
                                                           ("excel", "Exporter en Excel"))):
            # f=format_edition : chaque bouton garde SON format (sinon ils prendraient tous le dernier)
            BoutonColore(barre, texte, lambda f=format_edition: self.exporter(f), BLANC, TEXTE, "#e5ebf0",
                         font=("Arial", 11), padx=8, pady=6, highlightthickness=1,
                         highlightbackground="#9aa7b4").grid(
                row=2, column=colonne, sticky="w", padx=(0, 6), pady=(8, 0))    # sous le seuil : la largeur suffit

        # la zone de texte ne sert qu'à lire : on la bloque (state="disabled") sauf quand on la remplit
        cadre = tk.Frame(carte, bg=BLANC)
        cadre.pack(fill="both", expand=True, pady=(14, 0))
        defilement = tk.Scrollbar(cadre)
        defilement.pack(side="right", fill="y")
        self.resultat = tk.Text(cadre, width=40, height=5, font=("Courier New", 10), bg="#f8fafc", fg=TEXTE, relief="flat",
                                highlightthickness=1, highlightbackground=BORD, padx=10, pady=8,
                                state="disabled", yscrollcommand=defilement.set, wrap="word")
        self.resultat.pack(side="left", fill="both", expand=True)
        defilement.config(command=self.resultat.yview)
        self.rafraichir()

    def rafraichir(self):
        """Recalcule les statistiques avec le seuil saisi (appelé à chaque ouverture de l'écran)."""
        self.afficher()

    def _remplir(self, texte):
        """Remplace le contenu de la zone de texte."""
        self.resultat.config(state="normal")
        self.resultat.delete("1.0", "end")
        self.resultat.insert("1.0", texte)
        self.resultat.config(state="disabled")

    def afficher(self):
        """Montre les statistiques dans la zone de texte."""
        self._remplir(self.controleur.afficher_statistiques(self.seuil.get()))

    def exporter(self, format_edition):
        """Demande où enregistrer le fichier, puis laisse le contrôleur l'écrire."""
        nom, extension, description = FORMATS[format_edition]
        chemin = filedialog.asksaveasfilename(title="Enregistrer les statistiques", initialfile=nom,
                                              defaultextension=extension,
                                              filetypes=[(description, "*" + extension)])
        if not chemin:                      # la personne a annulé la boîte de dialogue
            return
        self.afficherMessage(self.controleur.exporter_statistiques(format_edition, chemin, self.seuil.get()))