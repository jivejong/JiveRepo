const VERSION = 'v1';
const CACHE = `retro-notepad-${VERSION}`;

const FILES = [
  './',
  './index.html',
  './manifest.webmanifest',
  './css/base.css',
  './css/print.css',
  './js/boot.js',
  './js/caret.js',
  './js/cursor.js',
  './js/dialogs.js',
  './js/document.js',
  './js/editor.js',
  './js/files.js',
  './js/find.js',
  './js/main.js',
  './js/menu.js',
  './js/skins.js',
  './js/sound.js',
  './js/storage.js',
  './js/text.js',
  './js/commands/edit.js',
  './js/commands/file.js',
  './js/commands/search.js',
  './js/commands/view.js',
  './skins/registry.js',
  './skins/adam/skin.css',
  './skins/adam/skin.js',
  './skins/amiga/boot.svg',
  './skins/amiga/skin.css',
  './skins/amiga/skin.js',
  './skins/apple2e/skin.css',
  './skins/apple2e/skin.js',
  './skins/atari400/skin.css',
  './skins/atari400/skin.js',
  './skins/bbcmicro/skin.css',
  './skins/bbcmicro/skin.js',
  './skins/c64/skin.css',
  './skins/c64/skin.js',
  './skins/ibm5150/skin.css',
  './skins/ibm5150/skin.js',
  './skins/mac1984/boot.svg',
  './skins/mac1984/skin.css',
  './skins/mac1984/skin.js',
  './skins/trs80coco/skin.css',
  './skins/trs80coco/skin.js',
  './skins/vic20/skin.css',
  './skins/vic20/skin.js',
  './skins/zx81/skin.css',
  './skins/zx81/skin.js',
  './fonts/amiga-topaz/LICENSE.txt',
  './fonts/amiga-topaz/Topaz_a500_v1.0.ttf',
  './fonts/atari-classic/EightBit Atari-Standard.ttf',
  './fonts/atari-classic/README.md',
  './fonts/bedstead/bedstead.otf',
  './fonts/bedstead/LICENSE.txt',
  './fonts/chikarego2/ChiKareGo.ttf',
  './fonts/chikarego2/LICENSE.txt',
  './fonts/petme2x/FreeLicense.txt',
  './fonts/petme2x/PetMe2X.ttf',
  './fonts/petme64/FreeLicense.txt',
  './fonts/petme64/PetMe64.ttf',
  './fonts/printchar21/FreeLicense.txt',
  './fonts/printchar21/PrintChar21.ttf',
  './fonts/pxplus-ibm-bios/LICENSE.TXT',
  './fonts/pxplus-ibm-bios/PxPlus_IBM_BIOS.ttf',
  './fonts/pxplus-ibm-mda/LICENSE.TXT',
  './fonts/pxplus-ibm-mda/PxPlus_IBM_MDA.ttf',
  './icons/apple-touch-icon.png',
  './icons/icon-192.png',
  './icons/icon-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) =>
      Promise.all(FILES.map((path) =>
        fetch(path, { cache: 'reload' }).then((res) => cache.put(path, res))
      ))
    )
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key.startsWith('retro-notepad-') && key !== CACHE)
          .map((key) => caches.delete(key))
      )
    )
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) {
    return;
  }
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req))
  );
});
