// Rumor, Branch D table: works without signal once it has been opened once (Dec 16, for the holidays).
// Pages and code: the network first, so updates arrive; the saved copy when there's no signal.
// Pictures and fonts: the saved copy first. Bump VERSION with every change to the table.
const VERSION = "rumor-d-2026-12-17d";
const FILES = [
"./",
"index.html",
"pool.html",
"manifest.webmanifest",
"css/d.css",
"js/app-d.js",
"js/state-d.js",
"js/cards-d.js",
"js/face-d.js",
"js/net-d.js",
"vendor/peerjs.min.js",
"img/back.png",
"img/icon-180.png",
"img/icon-192.png",
"img/icon-512.png",
"../img/table-wood.jpg",
"../img/binder-leather.jpg",
"../img/binder-paper.jpg",
"../img/binder-leather-worn.jpg",
"css/cinzel-400.woff",
"../img/landscapes/001-glacier_1x.png",
"../img/landscapes/002-bedrock_1x.png",
"../img/landscapes/003-lava-field_1x.png",
"../img/landscapes/004-spire_1x.png",
"../img/landscapes/005-tide-pool_1x.png",
"../img/landscapes/006-stone-field_1x.png",
"../img/landscapes/007-ashfield_1x.png",
"../img/landscapes/008-summit_1x.png",
"../img/landscapes/009-snowfield_1x.png",
"../img/landscapes/010-grove_1x.png",
"../img/landscapes/011-lava-flow_1x.png",
"../img/landscapes/012-bluff_1x.png",
"../img/landscapes/013-marsh_1x.png",
"../img/landscapes/014-steam-vent_1x.png",
"../img/landscapes/015-sea-stack_1x.png",
"../img/landscapes/016-flint_1x.png",
"../img/landscapes/017-pass_1x.png",
"../img/landscapes/018-scrubland_1x.png",
"../img/landscapes/019-wilderness_1x.png",
"../img/landscapes/020-delta_1x.png",
"../img/landscapes/021-hot-spring_1x.png",
"../img/landscapes/022-cloud-forest_1x.png",
"../img/landscapes/023-volcano_1x.png",
"../img/landscapes/024-sea-cliff_1x.png",
"../img/landscapes/025-desert_1x.png",
"../img/landscapes/026-mangrove_1x.png",
"../img/landscapes/027-mud-pots_1x.png",
"../img/landscapes/028-waterfall_1x.png",
"../img/landscapes/029-cinder-cone_1x.png",
"../img/landscapes/030-canyon_1x.png",
"../img/landscapes/031-savanna_1x.png",
"../img/landscapes/032-spring_1x.png",
"../img/landscapes/033-mountain-range_1x.png",
"../img/landscapes/034-fumarole_1x.png",
"../img/landscapes/035-sky-isle_1x.png",
"../img/landscapes/036-tidal-flat_1x.png",
"../img/landscapes/037-old-growth_1x.png",
"../img/landscapes/038-obsidian_1x.png",
"../img/landscapes/039-hidden-valley_1x.png",
"../img/landscapes/040-deep-lake_1x.png",
"../img/landscapes/041-plateau_1x.png",
"../img/landscapes/042-lava-lake_1x.png",
"../img/landscapes/043-twin-peaks_1x.png",
"../img/landscapes/044-mirage_1x.png",
"../img/landscapes/045-caldera-lake_1x.png",
"../img/landscapes/046-rainforest_1x.png",
"../img/landscapes/047-geyser-basin_1x.png",
"../img/landscapes/048-red-canyon_1x.png",
"../img/landscapes/049-archipelago_1x.png",
"../img/landscapes/050-boiling-lake_1x.png",
"../img/landscapes/051-misty-fjord_1x.png",
"../img/landscapes/052-floodplain_1x.png",
"../img/landscapes/053-smoking-hills_1x.png",
"../img/landscapes/054-highlands_1x.png",
"../img/landscapes/055-lava-coast_1x.png",
"../img/landscapes/056-lava-plain_1x.png",
"../img/landscapes/057-sand-sea_1x.png",
"../img/landscapes/058-cloud-sea_1x.png",
"../img/landscapes/059-stone-towers_1x.png",
"../img/landscapes/060-high-desert_1x.png",
"../img/landscapes/061-lagoon_1x.png",
"../img/landscapes/062-moor_1x.png",
"../img/landscapes/063-cinder-field_1x.png",
"../img/landscapes/064-peak_1x.png",
"../img/landscapes/065-ice-sheet_1x.png",
"../img/landscapes/066-thicket_1x.png",
"../img/landscapes/067-badlands_1x.png",
"../img/landscapes/068-wind-gap_1x.png",
"../img/landscapes/083-ice-floe_1x.png",
"../img/landscapes/084-shoal_1x.png",
"../img/landscapes/085-fen_1x.png",
"../img/landscapes/086-hill_1x.png",
"../img/landscapes/087-meadow_1x.png",
"../img/landscapes/088-cavern_1x.png",
"../img/landscapes/089-dune_1x.png",
"../img/landscapes/090-barrens_1x.png",
"../img/landscapes/091-crater_1x.png",
"../img/landscapes/092-ledge_1x.png",
"../img/landscapes/093-ridge_1x.png",
"../img/landscapes/094-eyrie_1x.png",
"../img/landscapes/095-hanging-valley_1x.png",
"../img/landscapes/096-ocean_1x.png",
"../img/landscapes/097-pangaea_1x.png",
"../img/landscapes/098-core_1x.png",
"../img/landscapes/099-trade-winds_1x.png",
"../img/landscapes/100-origin_1x.png"
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => Promise.all(FILES.map((f) => c.add(new Request(f, { cache: "reload" })).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith("rumor-d-") && k !== VERSION).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const picture = /\.(png|jpg|woff2?)$/.test(url.pathname) || url.host.includes("fonts.g");
  if (picture) {
    e.respondWith(caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok || res.type === "opaque") { const copy = res.clone(); caches.open(VERSION).then((c) => c.put(req, copy)); }
      return res;
    })));
    return;
  }
  if (url.origin !== location.origin) return; // the connection broker for two-phone play: always live
  e.respondWith(fetch(req, { cache: "no-cache" }).then((res) => {
    if (res.ok) { const copy = res.clone(); caches.open(VERSION).then((c) => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match("index.html"))));
});
