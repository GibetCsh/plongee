# Scylio

Appli web pour iPhone : ouvrir https://gibetcsh.github.io/plongee/ dans Safari, puis Partager > « Sur l'écran d'accueil ».

Outils du menu d'accueil :

- **Check lists** du matériel : plusieurs listes modifiables (groupes, éléments, duplication, réorganisation).
- **Planificateur déco** Bühlmann ZH-L16C avec gradient factors, nitrox ou trimix, jusqu'à deux gaz de déco. Aide à la planification seulement : ne remplace ni un ordinateur ni une formation.
- **Triangle de Dalton** : MOD, best mix (nitrox ou trimix selon l'END) et PPO2.
- **Calculateur de SAC** : consommation en surface à partir des pressions, du bloc, du temps et de la profondeur moyenne.
- **Carnet de plongée** : chacun relie son propre cloud Subsurface (e-mail + mot de passe, gardés sur le téléphone) et consulte ses plongées en lecture seule : liste filtrable, carte, stats, fiche détaillée avec profil.

Voir `verification/` pour la comparaison du moteur avec d'autres planificateurs.

## Carnet Subsurface

Le carnet du cloud Subsurface est un dépôt git : Scylio le clone dans le navigateur (`lib/scylio-git.min.js`,
isomorphic-git) au travers d'un petit relais Cloudflare (`relais/`), puis lit le format Subsurface en JavaScript.
Rien n'est publié sur ce dépôt. Déploiement du relais : voir `relais/README.md`.
