# Relais Cloudflare pour le carnet Subsurface

Le navigateur ne peut pas lire directement le cloud Subsurface (pas d'en-têtes CORS). `worker.js` est un relais
minimal, en lecture seule, que seule l'appli (https://gibetcsh.github.io) peut appeler et qui ne mène qu'au cloud
Subsurface. Les identifiants y transitent (HTTPS) sans être stockés ni journalisés par le code.

## Déploiement (une fois, ~5 min, gratuit)

1. Créer un compte sur https://dash.cloudflare.com (offre gratuite : 100 000 requêtes par jour).
2. Menu **Compute (Workers)** > **Workers & Pages** > **Create** > **Start with Hello World!** ; nommer le Worker
   `scylio-relais` puis **Deploy**.
3. **Edit code** : remplacer tout le contenu par celui de `worker.js`, puis **Deploy**.
4. Noter l'adresse affichée, du type `https://scylio-relais.<ton-sous-domaine>.workers.dev`.
5. Dans Scylio, écran Carnet > **Options** > coller cette adresse (ou la mettre dans la constante `RELAIS` de
   `index.html` pour qu'elle soit préremplie pour tout le monde).

Conseil : dans les réglages du Worker, laisser **Logs / Observability** désactivé.
