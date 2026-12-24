# Umbra site

Astro static site for [Umbra](https://github.com/watashi-00/umbra), a standalone Lua variant in development.

Published at https://umbra-site-5de.pages.dev via Cloudflare Pages connected to this repository. Deploys run on push: Pages builds with `npm run build` and serves `dist/`.

## Develop

```bash
npm install
npm run dev
npm run build
```

Layout lives in `src/layouts/`, reusable pieces in `src/components/`, page copy in `src/data/content.ts`, styles in `src/styles/global.css`, and documentation content in `src/content/docs/` (Astro content collection, ready for docs pages and localization).

## Documentation

Reference chapters in `src/content/docs/` are generated from the Lua
reference manual source (`manual/manual.of` in the Umbra repository),
copyright Lua.org, PUC-Rio, under the MIT license:

```bash
python3 scripts/import-lua-manual.py /path/to/umbra/manual/manual.of
```

Umbra currently ships stock Lua 5.5.1 semantics. Distribution-level
differences live in `src/content/docs/differences.md`, which is edited
by hand and not generated.
