# Scylio

Boîte à outils de plongée, en français, pour iPhone, Android et ordinateur. Appli web : ouvrir https://gibetcsh.github.io/scylio/
dans Safari, puis Partager > « Sur l'écran d'accueil » (sur Android : Chrome, menu ⋮ > « Ajouter à l'écran d'accueil »). Version affichée en bas de l'appli, historique dans
[CHANGELOG.md](CHANGELOG.md).

## Affichage

- Téléphone : une colonne, barre du haut fine qui reprend le titre au défilement ; zones de l'encoche et de la Dynamic
  Island respectées (la roussette de l'accueil reste en dessous). À partir de 900 px de large : menu des outils en haut et contenu sur plusieurs colonnes ; tablette
  (600 à 899 px) : check lists sur deux colonnes.
- Tuiles de l'accueil : profil du dernier plan, nombre de plongées du carnet, dernier lieu, avancement de la check list.
- Couleurs et tailles : variables CSS en tête d'`index.html` (`:root`). Graphiques dessinés en SVG à la largeur réelle.
- Une couleur fixe par gaz du planificateur (fond, déco 1, déco 2 : constante `GCOL`), lisible par les daltoniens.

## Outils du menu d'accueil

- **Planificateur déco** : Bühlmann ZH-L16C avec gradient factors (70/85 par défaut, n'importe quel couple saisi
  librement ou raccourcis 70/80, 70/85, 80/80, 85/85), nitrox ou trimix, jusqu'à deux gaz
  de déco, plongée simple ou multi-niveaux, profil de la plongée (une couleur par gaz, valeurs au toucher), gestion du gaz (turn pressure, minimum gas, temps fond max), CNS et OTU. Aide à la planification seulement :
  ne remplace ni un ordinateur ni une formation.
  - **Multi niveaux** (interrupteur dans la section Plongée) : jusqu'à 8 niveaux (profondeur + durée). Durée du
    niveau 1 descente incluse ; pour les suivants, le trajet est calculé et ajouté. Paliers, gaz, CNS et OTU sont
    calculés sur tout le profil, au mélange fond jusqu'à la remontée finale. Un niveau au-dessus du plafond de déco (GF
    bas) est refusé et le plan s'arrête au niveau précédent ; un niveau incomplet est ignoré. C'est signalé en tête des résultats. PPO2, END et densité au niveau le plus profond. Minimum gas donné au niveau le
    plus profond et pour chaque niveau (tableau reste / minimum gas / marge dans Gaz). La durée max selon le gaz et la limite
    sans palier portent sur le dernier niveau.
- **Triangle de Dalton** : MOD, best mix (nitrox ou trimix selon l'END) et PPO2.
- **Calculateur de SAC** : consommation en surface à partir des pressions, du bloc, du temps et de la profondeur
  moyenne ; le résultat peut alimenter le planificateur.
- **Carnet de plongée** : chacun relie son propre cloud Subsurface et consulte ses plongées en lecture seule.
  - **Liste** : n°, date, lieu, durée, profondeur max, SAC ; recherche et tri par colonne.
  - **Carte** : toutes les plongées géolocalisées, regroupées par site.
  - **Stats** : nombre de plongées et temps cumulé, plongées par an et par mois, profondeur, durée et SAC (moyenne et
    max), tranches de profondeur (0-20, 20-30, 30-40, 40-60 m), avec ou sans paliers, température de l'eau, records,
    sites les plus plongés.
  - **Filtres** communs aux trois onglets : année, lieu, profondeur max, durée.
  - **Fiche de plongée** : profil, mini-carte de la position, blocs et gaz, SAC, binôme, notes, lien vers Plans,
    calcul de SAC en un geste.
  - **Graphique plein écran**, en paysage (tourné automatiquement si le téléphone est tenu droit) : profil avec plafond
    de déco et changements de gaz ; courbes au choix, chacune dans sa bande sous le profil (température, SAC
    instantanée, vitesse verticale, NDL / TTS, paliers restants au total), aucune par défaut ; toucher ou glisser affiche la
    profondeur et les infos choisies à ce moment de la plongée.
- **Organisation de plongée** : prévisions sur 7 jours pour un lieu au choix : port (recherche par nom), point au
  large (touché sur la carte), site du carnet (ceux qui ont des coordonnées) ou lieu récent.
  - Hauteur des vagues par modèle, au choix : ECMWF WAM, GFS Wave (NOAA), Météo-France MFWAM, DWD EWAM et GWAM.
  - Vent moyen et rafales par modèle : ECMWF IFS, GFS, Météo-France (Arome/Arpege), ICON (DWD).
  - Marée : hauteur d'eau prévue (modèle global, approchée près des côtes) et heures des pleines et basses mers,
    avec lien vers les horaires officiels du SHOM (maree.shom.fr, pas d'API gratuite).
  - Tableau toutes les 3 heures : vagues, houle, vent, air, pluie, température de l'eau.
  - Source : API Open-Meteo (marine, forecast, geocoding), gratuite pour un usage non commercial, sans clé, données
    CC BY 4.0. Lieu, lieux récents et modèles choisis restent sur le téléphone (`scylio-sortie-v1`).
- **Check lists** du matériel : plusieurs listes modifiables (groupes, éléments, duplication, réorganisation).

Les réglages, listes et le carnet restent enregistrés sur le téléphone (localStorage) ; l'appli marche hors ligne une
fois chargée (sauf synchro du carnet, fonds de carte et prévisions).

**Sauvegarde** (en bas de l'accueil) : exporte dans un fichier JSON les check lists (cases cochées comprises), les
réglages des outils, les lieux et l'e-mail du carnet, et les réimporte. Le mot de passe Subsurface, les plongées et une
adresse de relais personnalisée n'y sont pas : le carnet est à relier après un import. L'import remplace les listes et
réglages du téléphone, mais garde un carnet déjà relié.

## Carnet Subsurface : fonctionnement

- Le carnet du cloud Subsurface est un dépôt git (`https://ssrf-cloud-eu.subsurface-divelog.org/git/<e-mail>`,
  branche = e-mail en minuscules ; serveurs de secours e2, us, u2, comme l'appli Subsurface). Scylio le clone dans le navigateur avec isomorphic-git (`lib/scylio-git.min.js`) et lit le format
  Subsurface en JavaScript (fonction `ssDives` d'`index.html`).
- Le cloud Subsurface n'autorise pas les appels directs depuis une page web (CORS) : les requêtes passent par un relais
  Cloudflare Worker (`relais/worker.js`), en lecture seule, limité aux hôtes Subsurface et à l'origine
  https://gibetcsh.github.io. Les identifiants y transitent en HTTPS sans y être stockés. Déploiement : voir
  [relais/README.md](relais/README.md). Adresse par défaut : constante `RELAIS` d'`index.html`.
- E-mail et mot de passe Subsurface restent sur le téléphone ; rien n'est publié sur ce dépôt. Mise à jour automatique
  à l'ouverture si la dernière date de plus de 6 h, ou bouton « Mettre à jour ».
- Liste, carte et stats utilisent un résumé de chaque plongée (localStorage). Le graphique plein écran relit les mesures
  complètes de l'ordinateur dans la copie git locale (IndexedDB, via lightning-fs) ; Subsurface n'écrivant une valeur
  que quand elle change, chaque mesure est reportée d'un échantillon à l'autre. PPO2 en circuit ouvert : gaz courant
  (bloc 1 puis changements de gaz) × pression absolue, ou consigne / capteur si l'ordinateur les enregistre.
  SAC instantanée : baisse de pression de chaque bloc équipé d'un capteur × son volume, sur une fenêtre de 2 min, divisée
  par la pression absolue moyenne. Vitesse verticale : variation de profondeur sur 20 s (positive = remontée).
  Paliers restants (total) : TTS de l'ordinateur moins la remontée à 10 m/min, ou à défaut le palier en cours.
- SAC d'une plongée : gaz consommé dans les blocs dont Subsurface connaît volume et pressions, divisé par durée ×
  (1 + profondeur moyenne / 10). Paliers : d'après le passage en déco enregistré par l'ordinateur.

## Dépannage du carnet

- « Le cloud Subsurface refuse cet e-mail ou ce mot de passe (401) » : les identifiants sont faux. Les vérifier dans
  Subsurface (Préférences > Cloud) ; l'e-mail est toujours utilisé en minuscules.
- « Le compte existe mais le cloud ne contient encore aucune plongée » : enregistrer le carnet dans le cloud depuis
  Subsurface, puis réessayer.
- « Le relais a refusé la requête (403…) » : l'adresse du relais ou son code est en cause (voir `relais/README.md`).
- Journaux du relais : tableau de bord Cloudflare > Workers & Pages > `scylio-relais` > **Logs** (activer, puis suivre
  en direct). Chaque requête y apparaît avec son code de réponse ; le mot de passe n'y figure pas.

## Organisation du dépôt

| Chemin | Contenu |
|---|---|
| `index.html` | toute l'appli (HTML, CSS, JS), constante `VERSION` |
| `CHANGELOG.md` | historique des versions et règle de numérotation |
| `manifest.webmanifest` | nom, icônes et affichage de l'appli installée (Android) ; chemins relatifs, indépendants du nom du dépôt |
| `icons/` | icônes iPhone et Android (`icon-maskable-512.png` : roussette réduite pour les masques ronds d'Android), favicon |
| `lib/` | bibliothèques embarquées (isomorphic-git, Leaflet), licences et reconstruction dans `lib/README.md` |
| `relais/` | relais Cloudflare du carnet et son guide de déploiement |
| `verification/` | comparaison du moteur de déco avec DecoTengu (plongée simple et multi-niveaux) et Subsurface |
