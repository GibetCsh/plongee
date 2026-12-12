# Vérification du planificateur

`deco.js` est une copie du moteur Bühlmann ZH-L16C + GF intégré à `index.html` (à garder identique).

Comparaison avec DecoTengu 0.14.1 (planificateur Bühlmann GF open source, compartiment 1 remis en variante 1b),
mêmes paramètres : surface 1,01325 bar, 0,09985 bar/m, descente 20 m/min, remontée 10 m/min (une seule vitesse, `ascStops` non renseigné).

    python -m venv v && v/bin/pip install decotengu
    v/bin/python -O dt.py > dt3.json && v/bin/python -O dt.py 6 > dt6.json
    node cmp.js      # dernier palier 3 m : 10 cas sur 10 identiques
    node cmp.js 6    # dernier palier 6 m : 9 sur 10 (le 10e : un palier à 6 m au lieu de 3 m, plus prudent)

Contrôle supplémentaire contre le test de référence de Subsurface (79 m, 30 min, Tx 15/45, EAN36 + O2, GF 100/100,
dernier palier 6 m) : 111 min de durée totale ici contre 109 min attendues par Subsurface.
