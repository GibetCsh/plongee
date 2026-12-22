# Vérification du planificateur

`deco.js` est une copie du moteur Bühlmann ZH-L16C + GF intégré à `index.html` (à garder identique).

Comparaison avec DecoTengu 0.14.1 (planificateur Bühlmann GF open source, compartiment 1 remis en variante 1b),
mêmes paramètres : surface 1,01325 bar, 0,09985 bar/m, descente 20 m/min, remontée 10 m/min (une seule vitesse, `ascStops` non renseigné).

    python -m venv v && v/bin/pip install decotengu
    v/bin/python -O dt.py > dt3.json && v/bin/python -O dt.py 6 > dt6.json
    node cmp.js      # dernier palier 3 m : 10 cas sur 10 identiques
    node cmp.js 6    # dernier palier 6 m : 9 sur 10 (le 10e : un palier à 6 m au lieu de 3 m, plus prudent)

Plongées multi-niveaux : les tissus de DecoTengu sont chargés niveau par niveau (`dt_multi.py`), puis son propre calcul de
remontée donne les paliers. Un niveau situé au-dessus de son premier palier doit être refusé par Scylio.

    v/bin/python -O dt_multi.py > dtm.json
    node cmp_multi.js      # 10 cas sur 10 identiques (dont un refus)

Même comparaison sur 400 profils tirés au hasard (2 à 5 niveaux, air, nitrox, trimix, 0 à 2 gaz de déco) le 22/12/2026 :
399 identiques, dont 60 refus ; le dernier n'est pas calculable par DecoTengu. Fichiers non conservés
(`dt_multi.py cas.json`, `cmp_multi.js cas.json reference.json` pour refaire l'essai).

Contrôle supplémentaire contre le test de référence de Subsurface (79 m, 30 min, Tx 15/45, EAN36 + O2, GF 100/100,
dernier palier 6 m) : 111 min de durée totale ici contre 109 min attendues par Subsurface.

Toxicité de l'oxygène (fonction `oxTox` de `index.html`), contrôles :
- PPO2 1,4 bar pendant 30 min : CNS 20 % (limite NOAA 150 min), OTU 48,9 (1,63 OTU/min).
- PPO2 1,6 bar pendant 20 min : CNS 44,4 % (limite 45 min), OTU 38,5 (1,92 OTU/min).
- Rampe de 0,5 à 1,5 bar en 10 min : OTU 9,714 contre 9,719 avec la formule fermée de Baker.
