// Relais Scylio <-> cloud Subsurface (Cloudflare Worker).
//
// Le navigateur ne peut pas lire directement le dépôt git du cloud Subsurface (pas d'en-têtes CORS).
// Ce relais transmet les requêtes git (lecture seule) de Scylio vers le cloud Subsurface, et rien d'autre :
//  - seuls les hôtes du cloud Subsurface et les URL git en lecture (info/refs, git-upload-pack) passent ;
//  - seules les pages autorisées (ORIGINS) peuvent l'appeler ;
//  - les identifiants transitent (en-tête Authorization, HTTPS) mais ne sont ni stockés ni journalisés.
//
// Appel : https://<relais>/<hôte>/git/<e-mail>/info/refs?service=git-upload-pack  (format « corsProxy » d'isomorphic-git)

const HOSTS = [
  'cloud.subsurface-divelog.org',
  'ssrf-cloud-eu.subsurface-divelog.org',
  'ssrf-cloud-e2.subsurface-divelog.org',
  'ssrf-cloud-us.subsurface-divelog.org',
  'ssrf-cloud-u2.subsurface-divelog.org',
];
const ORIGINS = ['https://gibetcsh.github.io'];
// lecture seule : jamais git-receive-pack (écriture)
const PATH_OK = /^\/git\/[^/]+\/(info\/refs|git-upload-pack)$/;
const FORWARD = ['authorization', 'content-type', 'accept', 'git-protocol'];

function cors(origin) {
  return {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Authorization, Content-Type, Accept, Git-Protocol, X-Authorization',
    'Access-Control-Expose-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    'Vary': 'Origin',
  };
}

export async function handle(request, env = {}) {
  const origin = request.headers.get('Origin') || '';
  const allowed = ORIGINS.concat((env.EXTRA_ORIGINS || '').split(',').filter(Boolean));
  if (!allowed.includes(origin)) return new Response('Origine non autorisée', { status: 403 });
  const h = cors(origin);
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: h });
  if (request.method !== 'GET' && request.method !== 'POST') return new Response('Méthode refusée', { status: 405, headers: h });

  const url = new URL(request.url);
  const slash = url.pathname.indexOf('/', 1);
  const host = url.pathname.slice(1, slash);
  const path = url.pathname.slice(slash);
  if (slash < 0 || !HOSTS.includes(host) || !PATH_OK.test(path)) return new Response('Destination refusée', { status: 403, headers: h });
  if (url.pathname.endsWith('/info/refs') && url.searchParams.get('service') !== 'git-upload-pack')
    return new Response('Lecture seule', { status: 403, headers: h });

  const headers = new Headers({ 'User-Agent': 'Scylio-relais' });
  for (const k of FORWARD) if (request.headers.has(k)) headers.set(k, request.headers.get(k));
  const body = request.method === 'POST' ? await request.arrayBuffer() : undefined;

  // suit les redirections à la main pour garder l'authentification, uniquement entre hôtes Subsurface
  let target = (env.TEST_UPSTREAM || 'https://' + host) + path + url.search;
  let res;
  for (let i = 0; i < 5; i++) {
    res = await fetch(target, { method: request.method, headers, body, redirect: 'manual' });
    if (![301, 302, 303, 307, 308].includes(res.status)) break;
    const next = new URL(res.headers.get('Location'), target);
    if (!env.TEST_UPSTREAM && (next.protocol !== 'https:' || !HOSTS.includes(next.hostname)))
      return new Response('Redirection refusée', { status: 502, headers: h });
    target = next.href;
  }

  const out = new Headers(h);
  for (const k of ['content-type', 'cache-control']) if (res.headers.has(k)) out.set(k, res.headers.get(k));
  return new Response(res.body, { status: res.status, headers: out });
}

export default { fetch: handle };
