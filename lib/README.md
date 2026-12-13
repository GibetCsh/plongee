# Bibliothèques embarquées

`scylio-git.min.js` regroupe, pour lire le carnet du cloud Subsurface (dépôt git) depuis le navigateur :
isomorphic-git 1.45.11 (MIT), @isomorphic-git/lightning-fs 4.10.5 (MIT) et buffer 6.0.3 (MIT). Licences dans ce dossier.

Reconstruction :

    npm i isomorphic-git@1.45.11 @isomorphic-git/lightning-fs@4.10.5 buffer@6.0.3 esbuild
    # entry.js :
    #   import {Buffer} from 'buffer'; globalThis.Buffer = globalThis.Buffer || Buffer;
    #   import * as git from 'isomorphic-git'; import http from 'isomorphic-git/http/web';
    #   import LightningFS from '@isomorphic-git/lightning-fs';
    #   globalThis.ScylioGit = {git, http, LightningFS};
    npx esbuild entry.js --bundle --minify --format=iife --target=safari15 --legal-comments=eof --outfile=scylio-git.min.js

`leaflet/` : Leaflet 1.9.4 (BSD-2-Clause), carte du carnet, chargée à la demande. Fonds de carte © OpenStreetMap.
