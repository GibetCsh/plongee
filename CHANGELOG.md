# Historique des versions

Le numéro est affiché tout en bas de l'appli (constante `VERSION` dans `index.html`).
Règle de numérotation (depuis la 2.0.0) :
- **x.Y.0 (mineure)** : un nouvel outil ou une grosse fonctionnalité.
- **x.y.Z (correctif)** : retouches, réglages, valeurs par défaut, corrections. Plusieurs retouches peuvent partager le même numéro.
- **X.0.0 (majeure)** : refonte qui change la façon d'utiliser l'appli ou ses données enregistrées.
Pas un numéro par PR : on change `VERSION` et on ajoute une ligne ici seulement quand une de ces règles s'applique.

- **2.2.2** (20/12/2026) : planificateur : couple GF 60/80 retiré des raccourcis ; saisie libre de n'importe quel couple mise en avant (bouton « Autre… », couple en cours surligné).
- **2.2.1** (13/12/2026) : plein écran : la courbe « temps de palier » devient « paliers restants (total) » : durée totale des paliers qu'il reste à faire, d'après le TTS de l'ordinateur moins la remontée à 10 m/min (à défaut, le palier en cours). L'infobulle donne aussi ce total.
- **2.2.0** (13/12/2026) : fiche de plongée : mini-carte de la position (OpenStreetMap) et graphique en plein écran, toujours en paysage (tourné automatiquement si le téléphone est tenu droit). Courbes au choix sous le profil, chacune dans sa bande : température, SAC instantanée (calculée d'après la pression des blocs, quand elle est enregistrée), vitesse verticale, NDL / TTS, temps de palier donné par l'ordinateur ; plafond de déco et changements de gaz sur le profil. Par défaut, seule la profondeur s'affiche ; chaque info choisie apparaît à la fois en courbe et dans l'infobulle. Toucher ou glisser sur le graphique affiche les valeurs à cet instant. Les mesures complètes sont lues dans la copie locale du carnet (nouvelle synchro automatique une fois).
- **2.1.1** (13/12/2026) : carnet : e-mail mis en minuscules et nettoyé comme le fait Subsurface, identifiants envoyés dès la première requête, messages d'erreur plus précis (refus du cloud avec code HTTP, refus du relais). Connexion directe aux serveurs git du cloud (ssrf-cloud-eu, e2, us, u2, comme l'appli Subsurface) au lieu de cloud.subsurface-divelog.org, avec bascule automatique ; si le carnet est introuvable, l'appli dit si le compte est vide ou quelles branches il contient.
- **2.1.0** (13/12/2026) : nouvel outil Carnet de plongée : chacun relie son cloud Subsurface (e-mail et mot de passe gardés sur le téléphone) et consulte ses plongées en lecture seule. Trois onglets : liste (n°, date, lieu, durée, profondeur max, SAC ; recherche et tri par colonne), carte de toutes les plongées (OpenStreetMap), stats (nombre et temps cumulé, plongées par an et par mois, profondeur, durée et SAC moyennes et max, tranches de profondeur, avec ou sans paliers, température de l'eau, records, sites les plus plongés). Filtres communs : année, lieu, profondeur max, durée. Fiche de plongée avec profil, blocs, binôme, notes et bouton pour calculer la SAC. Lecture du dépôt git Subsurface dans le navigateur via un relais Cloudflare (`relais/`).
- **2.0.5** (13/12/2026) : sans bloc de déco, deux temps fond max (en comptant les paliers / sans les compter) ; avec bloc de déco, un seul (décollage au minimum gas). Détail des deux calculs dans l'encart formules. Facteur d'effort sur la SAC déco.
- **2.0.4** (13/12/2026) : temps fond max corrigé : le minimum gas doit rester dans le bloc fond jusqu'au bout de la remontée et des paliers faits au gaz fond (avant : seulement en quittant le fond). Alerte si les paliers entament le minimum gas.
- **2.0.3** (13/12/2026) : facteur minimum gas × 2 par défaut (au lieu de × 1,5), y compris pour un réglage resté à l'ancien défaut.
- **2.0.2** (12/12/2026) : à côté de la turn pressure, le moment où elle est atteinte selon la conso fond (ex. « 120 bar / 10' », temps depuis le début de la plongée).
- **2.0.1** (12/12/2026) : la turn pressure est une pression de demi-tour : plus d'alerte quand la pression en quittant le fond est sous la turn pressure (seul le minimum gas déclenche l'alerte).
- **2.0.0** (12/12/2026) : check lists multiples et modifiables. Plusieurs listes (Journée et Voyage reprennent l'ancienne liste et les cases déjà cochées), passage de l'une à l'autre en haut de l'écran ; groupes et éléments à renommer, ajouter, dupliquer, supprimer (avec annulation) et réordonner, y compris d'un groupe à l'autre ; listes à dupliquer, créer ou supprimer. Tout reste sur le téléphone.

- **1.9.0** (12/12/2026) : vraie icône iPhone (PNG, roussette vue de dessus) et favicon.
- **1.8.0** (12/12/2026) : l'appli s'appelle Scylio (en-tête, titre de page, nom sur l'écran d'accueil iPhone).
- **1.7.0** (12/12/2026) : facteur minimum gas (× 1,5 par défaut), formule détaillée du minimum gas et hypothèses dans un encart repliable en bas du planificateur ; temps fond max selon le gaz (déco et blocs du plan compris) ; blocs à 200 bar par défaut.
- **1.6.0** (12/12/2026) : numéro de version affiché en bas de l'appli.
- **1.5.0** (12/12/2026) : minimum gas indépendant du temps fond (remontée sans paliers jusqu'au 1er changement de gaz).
- **1.4.0** (12/12/2026) : roussette en filigrane vue de dessus, turn pressure masquée si tout le gaz est utilisable, air sans gaz de déco par défaut.
- **1.3.0** (12/12/2026) : sections repliables, turn pressure, minimum gas plancher 40 bar, palier de sécurité, CNS/OTU, calculateur de SAC, menu réordonné.
- **1.2.0** (12/12/2026) : Dalton avec un seul sélecteur de PPO2, nouveaux couples de GF, gestion du gaz, deux vitesses de remontée.
- **1.1.0** (12/12/2026) : menu d'accueil, planificateur déco ZH-L16C + GF, triangle de Dalton.
- **1.0.0** : check list du matériel.
