# DreamPark – système de gestion de parking

Application Python de gestion d'un parking : entrée et sortie des voitures, placement automatique, abonnements, services (voiturier, maintenance, livraison) et statistiques. Interface graphique Tkinter de 6 écrans et sauvegarde dans une base SQLite.

Projet universitaire de L3 MIASHS, Université Toulouse Jean-Jaurès, réalisé en binôme (2026 – 2027).

Démarche : spécification fonctionnelle et des tests (partie 0, dans `docs/`), puis développement en 4 livraisons avec Git.

**Compétences mobilisées :** analyse des besoins, spécification fonctionnelle, conception orientée objet, architecture MVC, tests unitaires et d'intégration, Git.

---

## État du projet
- **Fait** : Partie 0 (spécifications du projet et des tests, dans `docs/`).
- **Fait, avec des [limites](#limites-connues)** : Partie 1 « Se garer », Partie 2 « Reprendre la voiture » et services, Partie 3 « Statistiques » (texte, HTML et Excel), Partie 4 (interface graphique et persistance).

Le projet compte 403 tests.

## Lancer le projet
### Prérequis
- Python 3.14, la version utilisée pour le projet et ses vérifications.
- Tkinter, inclus avec Python. Sur macOS, installez Python depuis [python.org](https://www.python.org/downloads/), qui le fournit.
- Les paquets de `requirements.txt` :
  - obligatoire pour lancer l'application : aucun ;
  - facultatif : `openpyxl`, pour l'export des statistiques en Excel.

```
python3.14 -m pip install -r requirements.txt      # une seule fois, facultatif
```

### Interface graphique
Depuis la racine du projet (le dossier `projet_parking`) :
```
python3.14 main.py
```
Une fenêtre Tkinter « DreamPark : gestion du parking » s'ouvre sur l'accueil ; le bouton « Entrer » mène au tableau de bord.

Le menu de gauche donne six écrans :
- **Tableau de bord** : il montre les places libres, les voitures présentes, les passages, les clients et le plan du parking.
- **Clients** : il liste les clients, permet d'en ajouter un et de changer son statut.
- **Se garer** : il fait entrer la voiture d'un client, avec le paiement et l'abonnement proposés à la borne.
- **Reprendre la voiture** : il fait sortir une voiture du parking.
- **Services** : il permet de demander une maintenance, un entretien ou une livraison.
- **Statistiques** : il affiche les statistiques et les exporte en texte, HTML ou Excel.

Deux boutons sont en bas du menu :
- **Enregistrer** : il écrit les données dans la base.
- **Charger** : il relit la base, après confirmation.

### Sauvegarde
Le fichier `parking.db` est créé à la racine du projet, à côté de `main.py`, et rechargé au démarrage. Pour repartir d'une base vide, fermez l'application puis supprimez ce fichier. Une base créée avec les anciennes offres les conserve : elles restent proposées tant que le fichier n'est pas supprimé.

À la fermeture, une boîte demande s'il faut enregistrer, avec les boutons Yes / No / Cancel (boîte système de macOS).

### Tests
Depuis la racine du projet :
```
python3.14 -m unittest discover -s tests -t .
```
Cette commande lance les 403 tests.

## Structure
```
projet_parking/
├── main.py                      # Point d'entrée : assemble les objets, charge les données, ouvre la fenêtre
├── requirements.txt             # Bibliothèque pour l'édition Excel (openpyxl)
├── docs/
│   ├── SY-SALIM-HADJI-Partie0.pdf   # Spécifications du projet et des tests
│   ├── Modifications_apportees_aux_diagrammes_partie_par_partie.pdf
│   ├── generer_pydoc.py             # Génère la documentation pydoc en un seul fichier
│   └── documentation_pydoc.html     # Documentation pydoc du projet (hors tests)
├── model/                       # Les classes métier
│   ├── abonnement.py
│   ├── acces.py
│   ├── borne_ticket.py
│   ├── camera.py
│   ├── client.py
│   ├── contrat.py
│   ├── panneau_affichage.py
│   ├── parking.py
│   ├── place.py
│   ├── placement.py
│   ├── service.py
│   ├── statistiques.py          # Calcul des statistiques (Partie 3)
│   ├── teleporteur.py
│   ├── voiture.py
│   └── voiturier.py
├── controller/
│   └── parking_controller.py    # Logique qui relie le modèle et la vue
├── persistance/
│   └── sqlite_depot.py          # Enregistrement et chargement dans SQLite
├── view/
│   ├── main_window.py           # Fenêtre principale et menu
│   ├── widgets.py               # Bouton coloré réutilisable
│   ├── ecran_accueil.py
│   ├── ecran_tableau_bord.py
│   ├── ecran_clients.py
│   ├── ecran_garer.py
│   ├── ecran_reprendre.py
│   ├── ecran_services.py
│   ├── ecran_statistiques.py
│   ├── edit_texte.py            # Édition des statistiques en texte
│   ├── edit_html.py             # Édition des statistiques en HTML
│   └── edit_excel.py            # Édition des statistiques en Excel
└── tests/                       # Tests unitaires et d'intégration, dont test_controller_*.py,
                                 # test_ecran_garer.py et test_persistance.py
```

## Documentation générée (pydoc)
`docs/documentation_pydoc.html` réunit en un seul fichier la documentation pydoc de `main.py` et des modules de `model/`, `controller/`, `view/` et `persistance/` (pas les tests). Il commence par un sommaire cliquable, et les modules sont classés par dossier.

Pour la lire, ouvrez ce fichier dans un navigateur. Pour la régénérer, depuis la racine du projet :
```
python3.14 docs/generer_pydoc.py
```

## Comment ça marche
### Se garer (`se_garer`)
1. La caméra repère la voiture, mesure sa hauteur et sa longueur, et lit son immatriculation.
2. La borne reconnaît le client : classique, abonné ou super-abonné. Un super-abonné va à sa place réservée.
3. Pour les autres, le parking cherche une place assez grande. S'il est plein ou les places trop petites : « Aucune place disponible pour votre véhicule », sans ticket.
4. La borne propose les services (abonné), ou le paiement par carte ou en espèces et les abonnements (classique).
5. Elle donne le ticket et le téléporteur gare la voiture.
6. Après chaque entrée, tous les panneaux sont mis à jour.

### Reprendre la voiture (`reprendre_voiture`)
1. Si le client n'a aucune voiture dans le parking : « Aucune voiture à récupérer ».
2. L'immatriculation désigne la voiture voulue.
3. Si elle ne correspond à aucune de ses voitures garées : « Ticket invalide », et rien ne sort.
4. Sinon, le téléporteur de sortie rend la voiture et la place se libère.
5. Tous les panneaux sont mis à jour.

### Services (`demander_maintenance`, `demander_entretien`, `demander_livraison`)
1. Le contrôleur vérifie la voiture, puis le client enregistre sa demande pour elle.
2. La voiture sort du parking.
3. Maintenance ou entretien : le service est fait, puis la voiture revient, sans nouveau ticket.
4. Elle prend la première place assez grande. Un super-abonné retrouve sa place réservée.
5. Livraison : le voiturier prend la voiture et elle est livrée. Elle ne revient pas.

### Statistiques (`consulter_statistiques`, `editer_statistiques`)
1. `Statistiques(parking, clients)` calcule cinq statistiques à partir des passages et des services : passages par voiture, par client et par niveau, activité par service, clients réguliers. Les chiffres sont recalculés à chaque demande, rien n'est stocké.
2. Chaque statistique est un dictionnaire `{nom : nombre}`, vide s'il n'y a rien à compter.
3. `consulter_statistiques()` renvoie le tout en texte. S'il n'y a aucune donnée dans les cinq statistiques : « Aucune donnée disponible ».
4. `editer_statistiques(format, chemin)` écrit le résultat dans un fichier : `"texte"`, `"html"` ou `"excel"` (une feuille par statistique). Un autre format est refusé : « Format inconnu : ... ».
5. Dans une édition, une statistique sans donnée affiche « (aucune donnée) ».
6. Un contrôleur créé sans objet `Statistiques` répond « Statistiques indisponibles : aucun objet Statistiques n'a été fourni » aux deux méthodes.

Exemple, avec un contrôleur construit avec ses statistiques :
```python
controller = ParkingController(acces, Statistiques(parking, clients))
print(controller.consulter_statistiques())
controller.editer_statistiques("excel", "statistiques.xlsx")
```

## Interface graphique (Partie 4)
### Navigation
L'application s'ouvre sur l'accueil. Le bouton « Entrer » mène au tableau de bord. Un menu à gauche donne accès aux écrans et aux boutons « Charger » et « Enregistrer ». En haut, le panneau indique les places disponibles ; en bas, un bandeau affiche la dernière réponse, ses lignes séparées par « • », en rouge (refus), orange (précaution) ou vert (réussite).

| Fichier de `view/` | Rôle |
|---|---|
| `main_window.py` | Fenêtre principale (`FenetrePrincipale`) : menu, écrans, messages, boutons de sauvegarde et fermeture. |
| `widgets.py` | `BoutonColore`, le bouton utilisé par les écrans. |
| `ecran_accueil.py` | Accueil : nombre de places et bouton « Entrer ». |
| `ecran_tableau_bord.py` | Places libres, voitures présentes, passages, clients et plan du parking. |
| `ecran_clients.py` | Liste des clients, ajout d'un client et changement de statut. |
| `ecran_garer.py` | Entrée d'une voiture, avec le paiement et l'abonnement à la borne. |
| `ecran_reprendre.py` | Sortie d'une voiture. |
| `ecran_services.py` | Maintenance, entretien et livraison. |
| `ecran_statistiques.py` | Affichage et export des statistiques, avec le seuil des clients réguliers. |

### Principe modèle, vue, contrôleur
La vue lit la saisie, appelle le contrôleur et affiche sa réponse. Elle ne contient pas de règle de gestion et n'importe pas le modèle : `main.py` assemble le modèle, le contrôleur, le dépôt et la vue.

### Sauvegarde
- Au lancement, les données de `parking.db` sont chargées, et le résultat s'affiche dans la zone de messages.
- « Enregistrer » écrit les données ; « Charger » les relit, après confirmation.
- À la fermeture, l'application propose d'enregistrer : « Yes » enregistre puis ferme, « No » ferme, « Cancel » reste. Si l'enregistrement échoue, la fenêtre reste ouverte.
- Après un chargement raté, l'enregistrement est refusé pour ne pas écraser la base avec un état incomplet.

## Règles de gestion retenues
### Clients et contrats
- Il y a trois types de client, fixés par l'abonnement :

| Type | Abonnement | Prix |
|---|---|---|
| Classique | aucun | — |
| Abonné | offre « Abonné » | 30 € |
| Super-abonné | offre « Super-abonné (Pack Garantie) » | 60 € |

Les montants sont des prix choisis par l'équipe : le sujet n'en donne pas.

- Le type d'un abonné s'affiche « Abonné », sans le nom de l'offre.
- Un contrat n'a pas de durée : il reste en cours jusqu'au désabonnement, qui le rompt et note la date de fin.
- Un client n'a qu'un abonnement : en reprendre un rompt l'ancien contrat et en crée un nouveau.
- Le parking ne garde qu'un abonnement par nom d'offre.
- Un passage = un Placement qui n'est pas un retour de service, ou une entrée de super-abonné.
- La fréquentation d'un client est la somme des passages de ses voitures.

### Parking et places
- Notre choix de tailles (longueur × hauteur) : niveau A 4,5 × 1,8 m, niveau B 5,0 × 2,0 m, niveau C 5,5 × 2,5 m.
- Par défaut, le parking a 3 niveaux de 10 places et un prix de 2.0.
- Une voiture reçoit la première place libre, assez longue et assez haute.
- Une place n'accueille qu'une voiture à la fois.
- Quand une voiture change de place, l'ancienne se libère et la date de départ est notée.
- Le panneau affiche « N places disponibles », « 1 place disponible » ou « Parking complet ».

### Entrée et sortie
- Un client fait entrer ses voitures une par une.
- Une voiture déjà garée ne peut pas entrer une seconde fois.
- S'il n'y a aucune voiture à faire entrer : « Aucune voiture à faire entrer ».
- **Super-abonné (choix à confirmer avec l'enseignante ; il concerne le comptage des passages en Partie 3)** : ni recherche de place, ni ticket, ni Placement. Sa voiture est notée dans le parking et la date de son entrée est gardée à part ; le nombre de places libres ne change pas.
- À la sortie, sans immatriculation, le parking rend la première voiture garée du client.

### Clients et borne (interface)
- Le nom, l'adresse et l'immatriculation sont obligatoires.
- Le nom ne contient que des lettres (accents compris), qui peuvent être séparées par une espace, un tiret ou une apostrophe. Les espaces en trop sont retirées.
- Un même nom avec la même adresse désigne la même personne (majuscules et espaces en trop ignorés) : aucun second client n'est créé, la voiture est ajoutée à son compte. L'offre saisie est alors ignorée et son abonnement ne change pas.
- Dans la liste des clients, on peut changer le statut du client sélectionné (Classique, Abonné ou Super-abonné) avec « Appliquer ce statut ».
- La hauteur et la longueur sont des nombres positifs et finis (la virgule est acceptée).
- L'immatriculation est mise en majuscules et doit être unique parmi les clients.
- Le numéro du client est automatique : le plus grand numéro existant plus 1.
- L'abonnement choisi à la borne s'applique **après** l'entrée, et seulement si la voiture est entrée. Avec le Pack Garantie, le client occupe donc la place qu'il vient de recevoir.
- La liste des offres de la borne revient à « Aucun abonnement » après chaque entrée et à chaque changement de client.

### Services
- Ils sont réservés aux abonnés et super-abonnés : « Service refusé : il est réservé aux clients abonnés ».
- La voiture doit appartenir au client : « Service refusé : cette voiture n'appartient pas au client ».
- La voiture doit être garée : « Service refusé : la voiture n'est pas dans le parking ».
- Une demande refusée n'est pas enregistrée.
- Le service est fait tout de suite, et la demande est datée du jour.
- Après une maintenance ou un entretien, la voiture revient dans le parking : ce retour n'est pas un nouveau passage (son Placement est marqué `retourService`).
- La voiture ne sort pas si la livraison est impossible : voiturier ou adresse manquant, date passée ou qui n'est pas une simple date, heure autre qu'un nombre entier de 0 à 23.

### Statistiques
- Les passages sont comptés avec la règle ci-dessus (`Voiture.nbPassages`) : les retours de service ne comptent pas, les entrées de super-abonné comptent.
- Les passages par niveau n'incluent pas les super-abonnés, qui n'ont pas de place : le total par niveau peut donc être plus petit que le total par voiture.
- Un client est désigné par `"Nom (n°id)"`, car deux clients peuvent avoir le même nom. Une immatriculation présente chez deux clients voit ses passages additionnés.
- Les clients réguliers sont les clients **non abonnés** qui ont au moins 3 passages (seuil modifiable) : ce sont ceux à qui proposer un abonnement.
- Seules les valeurs d'au moins 1 sont gardées : une statistique sans donnée est un dictionnaire vide.
- Le parking ne garde pas la liste de ses clients : elle est donnée à `Statistiques` à sa création.
- L'activité par service compte les demandes enregistrées ; une demande refusée n'est pas enregistrée, donc pas comptée.

## Écarts au diagramme et justifications
Le détail des modifications apportées aux diagrammes, partie par partie, est dans docs/Modifications_apportees_aux_diagrammes_partie_par_partie.pdf.

| Écart | Pourquoi |
|---|---|
| `Parking.__new__` ajouté | Il garantit un parking unique, comme le demande le diagramme. |
| `Parking.reset` ajouté | Chaque test part d'un parking neuf. |
| `Parking.ajouterPlace` ajouté | Les tests construisent un parking à la main. |
| `PanneauAffichage.__init__` ajouté | Il prépare le texte du panneau, vide au départ. |
| `ParkingController.se_garer` ajouté | C'est l'entrée du contrôleur, demandée par l'organisation modèle, vue, contrôleur. |
| Méthodes d'aide ajoutées : `_creerPlaces`, `_estCompatible`, `_garer`, `_trouver_voiture`, `_refus_voiture`, `_resultats`, `_ecrire`, `_nomClient` | Elles découpent le code et évitent les répétitions. |
| `Client.idClient` ajouté | Il distingue deux clients. |
| `Client.mesVoitures` au lieu de `maVoiture` | Un client peut avoir plusieurs voitures. |
| `Parking.DIMENSIONS_PAR_NIVEAU` ajouté | Il regroupe les tailles de chaque niveau. |
| `PanneauAffichage.texte` ajouté | Il garde le dernier texte affiché. |
| `Voiture.placementEnCours` ajouté | Il faut connaître la place actuelle pour sortir ou déplacer la voiture. |
| `Placement.retourService` ajouté | Il distingue le retour après une maintenance ou un entretien d'un vrai passage. |
| `Voiture.mesPassagesSuperAbonne` ajouté | Un super-abonné n'a pas de Placement : on garde à part la date de chacune de ses entrées. |
| `Voiture.addPassageSuperAbonne` ajoutée | Elle note la date d'une entrée de super-abonné, comme `Placement` note sa `dateDebut`. |
| `Voiture.nbPassages` ajouté | Il applique l'unique règle de comptage ; `Client.nbFrequentations` l'utilise. |
| **Classe `Statistiques` ajoutée** (`model/statistiques.py`) | Le diagramme de classes n'a pas de classe pour les statistiques : il garde seulement la trace de chaque stationnement (`Placement`) et `Client.nbFrequentations`. Il faut pourtant un endroit pour calculer et regrouper les chiffres, et `Parking` ne doit pas tout porter. `Statistiques` s'appuie sur les `Placement` (via `Voiture.nbPassages` et `Place.mesPlacements`). |
| Vues d'édition `view/edit_texte.py`, `edit_html.py`, `edit_excel.py` ajoutées (fonctions, pas des classes) | Le sujet demande que l'édition passe par des vues produisant des documents de plusieurs types. Une fonction par format suffit, car elles ne gardent aucun état. |
| `ParkingController.consulter_statistiques` et `editer_statistiques` ajoutées | Elles transmettent la demande du gestionnaire à `Statistiques` puis aux vues. |
| `ParkingController.__init__` reçoit aussi un objet `Statistiques` (facultatif) | Le contrôleur n'a besoin des statistiques que pour cette fonctionnalité. Elles sont facultatives : les anciens tests créent encore le contrôleur sans elles. On peut aussi y mettre un faux dans les tests. |
| `Acces.lancerProcedureSortie` ajouté | Le diagramme ne montre que l'entrée, mais il faut aussi sortir. |
| `Teleporteur.teleporterVoitureSortie` ajouté | Le téléporteur de sortie doit pouvoir rendre la voiture. |
| `Acces.actualiserPanneaux` ajouté | Il met à jour tous les panneaux quand le nombre de places change. |
| `Acces.regarerVoiture` ajouté | Il remet la voiture après une maintenance ou un entretien. |
| `ParkingController.reprendre_voiture` ajouté | Il transmet la demande de sortie à l'accès. |
| `ParkingController.demander_maintenance` ajouté | Il enchaîne la sortie, la maintenance et le retour. |
| `ParkingController.demander_entretien` ajouté | Il enchaîne la sortie, l'entretien et le retour. |
| `ParkingController.demander_livraison` ajouté | Il enchaîne la sortie, le voiturier et la livraison. |
| `Client.monContrat` ajouté | Il retrouve le contrat en cours pour le rompre. |
| `Parking.mesAcces` ajouté (accès1 et accès2 du diagramme) | Il permet de mettre à jour tous les panneaux. |
| `Acces.voitureCapturee` ajouté | Il garde les mesures de la caméra pour chercher la place. |
| `Client.MESSAGE_SERVICE_REFUSE` ajouté | Un seul texte de refus sert aux trois services. |
| `Service.immatriculation` ajouté | Elle relie la demande à une voiture précise. |
| `Livraison.dateLiv`, `heure`, `adresseLiv` ajoutés | Ils gardent les informations de `demanderLivraison` (diagramme), comme le prévoit la Partie 0 (p. 13). |
| `Livraison.voiturier` ajouté, vide à la création | Le voiturier est désigné au moment de la livraison. |
| `monParking`, `telEntree`, `telSortie` (diagramme : `MonParking`, `TelEntree`, `TelSortie`) | L'usage est de commencer un attribut par une minuscule, comme `maCamera` et `monPanneau` dans le diagramme. |
| `Parking.prix` : nombre à virgule propre au parking (diagramme : entier de classe) | Le parking est unique : son prix se choisit à sa création. Le prix peut avoir des centimes (par exemple 9,99 €). |
| Lien `Client` – `Acces` non conservé | Le client n'a besoin de l'accès que pendant l'entrée : il le reçoit à ce moment (`entrerParking`). |
| `idPlace` rangé dans `Place` (diagramme : sur le lien avec `Parking`) | Il se calcule avec le niveau et le numéro. Les parties 1 et 2 ne cherchent aucune place par cet identifiant. |
| `Voiture.mesPlacements`, `Place.mesPlacements`, `Abonnement.mesContrats`, `Placement.voiture`, `Placement.place` ajoutés | Le diagramme ne nomme pas ces liens : il faut un attribut, nommé comme `mesPlaces` ou `mesServices`. |
| Les attributs privés du diagramme sont publics | Les attributs sont publics : c'est notre choix, pour garder le code et les tests simples. |
| `nouvelleVoiture` rend la voiture créée | On peut l'utiliser sans la chercher dans `mesVoitures`. |
| `livrerVoiture` répond par un texte | C'est la confirmation de prise en charge, que le contrôleur transmet. |
| `addPlacementV` et `addContrat` signalent une erreur si on ne leur donne rien | Cela évite de ranger du vide dans une liste et d'avoir une erreur plus tard. |
| Le diagramme prévoit 2 accès ; `Parking.mesAcces` n'a pas de limite | Le modèle ne limite pas le nombre d'accès et des tests vérifient un second accès ; `main.py` n'en crée toutefois qu'un (voir les limites). |
| Certaines méthodes ont un autre nom que dans la Partie 0 (document non modifié) | Le code suit le diagramme de classes : `sAbonner`, `addPlacementV`, `NbPlacesLibresParNiveau`, `capturerImmatr`. |
| `ParkingController.ajouter_client` et `_trouver_offre` ajoutées | L'interface doit créer des clients avec leur voiture et retrouver une offre par son nom. |
| `ParkingController.ajouter_voiture` ajoutée | Elle ajoute une voiture à un client existant. Elle est prévue et testée, mais pas encore reliée à un écran. |
| `ParkingController._lire_voiture` ajoutée | Elle vérifie la saisie d'une voiture, de la même façon pour les deux méthodes précédentes. |
| `ParkingController._client_enregistre` ajoutée | Elle retrouve une personne déjà enregistrée, pour ne pas créer deux fiches. |
| Une offre « Abonné » à la place des offres classique, jour et nuit de la Partie 0 | Les offres « Abonné classique », « Passager Jour » et « Passager Nuit » ont été regroupées pour simplifier l'interface. |
| `ParkingController.abonner_client` et `desabonner_client` ajoutées | Cas d'utilisation « S'abonner », « Se désabonner » et pack garantie du sujet. |
| `ParkingController.se_garer_avec_choix`, `proposer_borne` et `_nb_garees` ajoutées | Le sujet demande de poser des questions à la borne (abonnement, mode de paiement) aux clients non abonnés. |
| `ParkingController.demander_service` ajoutée | Elle traduit les textes saisis puis demande la maintenance, l'entretien ou la livraison. |
| `ParkingController.lire_seuil`, `afficher_statistiques` et `exporter_statistiques` ajoutées | L'écran Statistiques donne le seuil sous forme de texte, à vérifier. |
| `ParkingController.texte_panneau` ajoutée | La fenêtre affiche le texte des panneaux demandés par le sujet. |
| `ParkingController.niveau_message` ajoutée | Elle choisit la couleur du bandeau, pour que la vue ne contienne pas cette règle. |
| `ParkingController.resume_parking` ajoutée | Elle rassemble les chiffres et le plan du tableau de bord. |
| `ParkingController.noms_offres`, `type_client`, `description_clients`, `trouver_client`, `libelle_client`, `etat_voitures` et `voitures_garees` ajoutées | Elles préparent les données des écrans, pour que la vue ne lise pas le modèle. |
| `ParkingController.enregistrer`, `charger` et `fermer` ajoutées ; `__init__` reçoit un `depot` facultatif | Le sujet demande la persistance. La vue passe par le contrôleur, et les tests utilisent un faux dépôt. |
| Classe `SqliteDepot` ajoutée (`persistance/sqlite_depot.py`) | Le diagramme n'a pas de classe pour la persistance. La placer à part évite de mettre du SQL dans le modèle. |
| `FenetrePrincipale` ajoutée | Le sujet demande une interface graphique : c'est la fenêtre qui réunit les écrans. |
| `EcranAccueil` ajouté | Nécessaire à l'interface : point d'entrée, avec le nombre de places. |
| `EcranTableauBord` ajouté | Nécessaire à l'interface : vue d'ensemble du parking (non demandée par le sujet). |
| `EcranClients` ajouté | Les clients et leurs abonnements doivent pouvoir être saisis. |
| `EcranGarer` ajouté | Cas d'utilisation « Se garer ». |
| `EcranReprendre` ajouté | Cas d'utilisation « Reprendre la voiture ». |
| `EcranServices` ajouté | Cas d'utilisation de maintenance, d'entretien et de livraison. |
| `EcranStatistiques` ajouté | Cas d'utilisation de consultation et d'édition des statistiques. |
| `BoutonColore` ajouté | `tk.Button` ignore les couleurs sur macOS. |

Depuis la Partie 3, le seul fichier de `model/` modifié est `abonnement.py` : un commentaire et une docstring (plus le saut de ligne final), sans effet sur la logique.

## Persistance (Partie 4)
### Choix
Le stockage était libre : nous avons retenu SQLite, avec le module `sqlite3` de la bibliothèque standard (rien à installer). La base est le fichier `parking.db` par défaut, créé à la première construction d'un `SqliteDepot`. L'application le place dans le dossier du projet, quel que soit le dossier d'où on la lance. Avec `":memory:"` (utilisé par les tests), rien n'est écrit sur le disque. `parking.db` n'est pas versionné : il est dans `.gitignore`.

### Où est le code
`persistance/sqlite_depot.py`, classe `SqliteDepot`. Il est en dehors de `model/` pour que les classes du modèle ne connaissent pas SQL.

| Méthode | Rôle |
|---|---|
| `enregistrer(parking, clients)` | Écrit dans la base les offres du parking, les clients et ce qui leur est rattaché. |
| `charger(parking, clients)` | Relit la base dans la liste de clients et le parking donnés. |
| `fermer()` | Ferme la connexion à la base. |

### Ce qui est enregistré
On enregistre les données de base. Ce qui se calcule (`estAbonne`, `estSuperAbonne`, `nbFrequentations`, les statistiques) n'est pas stocké. `estLibre` d'une place ne l'est pas non plus : `charger` le retrouve à partir des placements en cours.

| Table | Colonnes principales | Vient de |
|---|---|---|
| `client` | `idClient`, `nom`, `adresse` | `Client` |
| `voiture` | `idVoiture`, `immatriculation`, `hauteur`, `longueur`, `estDansParking`, `idClient` | `Voiture` (`Client.mesVoitures`) |
| `abonnement` | `libelle`, `prix`, `estPackGar` | `Abonnement` (`Parking.mesAbonnements`) |
| `contrat` | `idClient`, `libelleOffre`, `dateDebut`, `dateFin` | `Contrat` (`Client.monContrat`) |
| `passage_super_abonne` | `idPassage`, `idVoiture`, `dateEntree` | `Voiture.mesPassagesSuperAbonne` |
| `placement` | `idPlacement`, `idVoiture`, `niveau`, `numero`, `dateDebut`, `dateFin`, `retourService` | `Placement` (`Voiture.mesPlacements`) |
| `service` | `idService`, `idClient`, `genre`, `dateDemande`, `dateService`, `rapport`, `immatriculation`, `dateLiv`, `heure`, `adresseLiv`, `numVoiturier` | `Maintenance`, `Entretien`, `Livraison` (`Client.mesServices`) |

Les places n'ont pas de table : le `Parking` les crée lui-même.

### Comment ça marche
- `enregistrer` vide les tables puis réécrit tout, avec un seul `commit` à la fin (une seule transaction). En cas d'erreur, il fait un `rollback` puis relève l'erreur : la base garde son ancien état.
- `charger` vide puis remplit la liste de clients reçue, et complète le parking reçu. Les clients, leurs voitures, placements, contrats et services sont recréés.
- `charger` est « tout ou rien » : il lit d'abord toute la base, et ne modifie la liste, les places et les offres qu'à la fin. En cas d'erreur, elles restent comme avant.
- Les places sont retrouvées par leur niveau et leur numéro. Elles sont remises à zéro, puis occupées par les placements en cours.
- Les contrats et les placements sont reliés directement, sans passer par `sAbonner` ni par le `Teleporteur`, pour garder les vraies dates.

### Limites de la persistance
Les autres limites de la sauvegarde sont dans les [limites connues](#limites-connues).

- Le voiturier est recréé à partir de son numéro.
- Après un rechargement, l'historique `place.mesPlacements` est classé par client puis par voiture, et non par date.
- `charger` lève une `ValueError` si une place enregistrée n'existe pas dans le parking (parking de taille différente).
- `charger` remplace les offres de même nom, mais ne supprime pas les autres offres du parking.

### Tests
`tests/test_persistance.py` contient 9 tests, sur une base en mémoire : création des tables `client` et `voiture`, aller-retour des clients et des voitures, remplacement de la liste, abonnement et contrat, passages de super-abonné, placements et places, services, chargement et enregistrement qui échouent. `tests/test_controller_depot.py` vérifie le contrôleur avec un faux dépôt.

## Limites connues
- Un seul accès : `main.py` n'en crée qu'un, alors que le sujet en prévoit deux.
- Le sujet ne définit ni tarif de stationnement ni durée d'abonnement : l'application affiche le mode de paiement choisi (non enregistré) et les prix des offres (choisis par l'équipe), sans calculer de montant à payer. `Parking.prix` (2.0) existe dans le modèle mais n'est pas utilisé.
- À la borne, les services proposés à un abonné sont seulement affichés : la demande se fait dans l'écran Services.
- Aucun bouton n'ajoute une voiture à un client choisi : il faut ressaisir le même nom et la même adresse dans « Nouveau client ».
- Les contrats rompus ne sont pas conservés d'un lancement à l'autre : dans le modèle, ils ne sont plus reliés à un client.
- Le chargement est « tout ou rien » : si une donnée ne peut pas être relue, rien n'est chargé et l'enregistrement est refusé.
- Les réglages du parking (nombre de niveaux, places par niveau, prix) ne sont pas sauvegardés : ce sont les valeurs par défaut de Parking (3 niveaux, 10 places par niveau, prix 2.0).
- Si `parking.db` est illisible, l'application démarre sans sauvegarde et ne touche pas au fichier.
- `parking.db` n'est pas versionné : chaque poste a ses propres données.
- Les boîtes de dialogue (fermeture, confirmation de chargement) ont des boutons en anglais (Yes / No / Cancel) : ce sont les boîtes système de macOS.
- Pack garanti : aucune place n'est vraiment réservée, et la prise en charge dans un autre parking n'existe pas.
- Un super-abonné n'a pas de Placement : il n'apparaît donc pas dans les statistiques par niveau.
- Un super-abonné qui change d'abonnement ou se désabonne une fois garé reste dans le parking sans occuper de place. Avec un abonnement ordinaire, un entretien ou une maintenance remet quand même sa voiture à la place réservée.
- La caméra prend toujours la première voiture du client restée dehors, même livrée : si elle ne rentre nulle part, les suivantes sont bloquées.
- Les options d'un service déjà demandé ne peuvent pas être modifiées.
- Statistiques : l'édition produit du texte, du HTML et de l'Excel, mais pas d'image ni de vidéo (le sujet les cite comme exemples). Le cas « données insuffisantes » de la Partie 0 n'est pas distingué de « aucune donnée » : une statistique sans donnée affiche « (aucune donnée) ». Les statistiques ne sont pas stockées : elles sont recalculées à partir des données rechargées.
- L'édition Excel demande la bibliothèque `openpyxl` ; sans elle, le contrôleur répond « Édition Excel impossible : openpyxl n'est pas installé » et le reste du projet fonctionne.
- Cas rares, hors usage normal : identifiants clients ou immatriculations en double acceptés par les appels directs aux classes, mais pas par l'écran Clients (les services peuvent alors se tromper de voiture) ; appels directs aux classes (état incohérent, réponse trompeuse, demande sans voiture, désabonnement incomplet) ; contrat rompu deux fois (sans effet) ; deux messages de `borne_ticket.py` jamais affichés ; `Acces._garer` ne contrôle pas le refus du téléporteur (impossible aujourd'hui).

## Lancer les tests
La commande pour tous les tests est dans [Lancer le projet](#tests). Depuis la racine du projet :
```
python3.14 -m unittest discover -s tests -t . -v   # tous les tests, avec le détail
python3.14 -m unittest tests.test_camera -v        # un seul fichier
```
Sans `openpyxl`, les tests de l'édition Excel sont ignorés (skipped) au lieu d'échouer. De même, `test_ecran_garer` est ignoré si Tk ne peut pas ouvrir de fenêtre.

## Dépôt et auteurs
```
git clone https://mi-git.univ-tlse2.fr/safiatou.sy/projet_parking.git
```
Chaque fichier indique son auteur dans son commentaire de tête (`Auteur : ...`).
