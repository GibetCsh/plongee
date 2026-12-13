# Scylio

Appli web pour iPhone : ouvrir https://gibetcsh.github.io/plongee/ dans Safari, puis Partager > « Sur l'écran d'accueil ».

Outils du menu d'accueil :

- **Check lists** du matériel : plusieurs listes modifiables (groupes, éléments, duplication, réorganisation).
- **Planificateur déco** Bühlmann ZH-L16C avec gradient factors, nitrox ou trimix, jusqu'à deux gaz de déco. Aide à la planification seulement : ne remplace ni un ordinateur ni une formation.
- **Triangle de Dalton** : MOD, best mix (nitrox ou trimix selon l'END) et PPO2.
- **Calculateur de SAC** : consommation en surface à partir des pressions, du bloc, du temps et de la profondeur moyenne.

Voir `verification/` pour la comparaison du moteur avec d'autres planificateurs.
- **Carnet de plongée** : les plongées du cloud Subsurface, en lecture seule (liste, profil, détails, SAC d'une plongée).

## Synchro du carnet Subsurface

L'Action `.github/workflows/carnet.yml` récupère chaque nuit le carnet sur le cloud Subsurface, le convertit
(`.github/scripts/subsurface_carnet.py`) et publie `carnet/carnet.enc.json`, **chiffré** (AES-256-GCM, clé PBKDF2-SHA256) :
le dépôt est public, rien n'est publié en clair. Scylio le déchiffre sur le téléphone et garde le mot de passe en mémoire.

Mise en place (une fois) : Settings > Secrets and variables > Actions > New repository secret, créer
`SUBSURFACE_EMAIL`, `SUBSURFACE_PASSWORD` (compte cloud Subsurface) et `SCYLIO_CARNET_PASSWORD` (mot de passe choisi pour
ouvrir le carnet dans Scylio). Puis Actions > Synchro carnet Subsurface > Run workflow pour une première synchro.
