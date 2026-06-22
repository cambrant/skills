---
name: clone-website-design
description: Reverse-engineer a website's visual design system into a self-contained style-guide repository (design tokens, color tables, typography, component specs, layout patterns, downloaded fonts/images/logos, a live HTML preview, and a ready-to-use theme file) so an LLM can later build new apps with the same look & feel. Inspection is READ-ONLY — never clicks buttons or submits forms. Triggers on "clone the design of <site>", "extract a style guide from <site>", "build a design reference from this website", "capture the theme/design system of <url>".
---

# Clone Website Design

Produce a **design-reference repository** from any live website: a complete,
auditable style guide an LLM can later use to build new apps matching the site's
look & feel. This clones the **design system**, not the application — no app
logic, routing, or backend is reproduced.

Methodology follows the "extract real values, never guess" principle: every token
comes from a computed style or the site's own theme/CSS bundle, not estimation.

## Hard rules

1. **Read-only.** NEVER click buttons, links, or submit/interact with forms — a
   click may mutate server state. To change pages, find the next URL and
   `navigate` to it directly. Reading DOM, computed styles, network requests,
   console, and fetching same-origin static assets is allowed.
2. **No secrets, no PII.** Never write auth tokens, cookies, session IDs, API
   keys, or real user/customer records into committed files. Strip query strings
   from any URL you record. Use **synthetic** placeholder data in examples.
3. **No tenant/customer-specific values.** If the site is white-labeled or shows
   one customer's data/branding, capture the *base product* design, not the
   tenant skin. Ask the user if it's ambiguous which to keep.
4. **Respect IP.** Downloaded fonts/logos/illustrations are the site owner's
   assets — note this in the README and only include what's needed for faithful
   reproduction.

## Step 0 — Confirm scope & output location

Before extracting, confirm with the user (use AskUserQuestion if any is unclear):

- **Output directory** — default is the current working directory. Build the repo
  directly here unless told otherwise.
- **Asset location** — where downloaded fonts/images/logos go. Default
  `./assets/` (`assets/fonts/`, `assets/images/`). **If it is unclear where
  assets should live, ASK the user** rather than guessing.
- **Pages to inspect** — the entry URL plus any specific routes worth sampling
  (e.g. a list/table page, a form, an empty/error state). More page types →
  richer component coverage.
- **Auth** — if the site needs login, the user must already be authenticated in
  the browser session; do not attempt to log in.

## Step 1 — Browser recon

Use the browser automation tools (e.g. `claude-in-chrome`). Load the core tools
in one batch, then:

1. `tabs_context_mcp` → create a fresh tab → `navigate` to the entry URL.
2. Screenshot the page. Note overall layout (shell, sidebar, header, content).
3. Identify the **framework/UI kit** — it determines where the best tokens live:
   - Look for class prefixes: `Mui*` (Material UI), `ant-*` (Ant Design),
     `chakra-*`, `bp*` (Blueprint), Tailwind utility soup, Bootstrap `btn-*`.
   - Check `:root` CSS custom properties, `<link>` stylesheets, loaded fonts,
     and the JS bundle filenames (Vite/webpack hashed `assets/*.js`).

## Step 2 — Extract design tokens (the core)

Run JavaScript in the page to harvest **exact** values. Useful probes:

**a) CSS custom properties** on `:root` / `body`:
```js
const cs = getComputedStyle(document.documentElement);
const vars = {}; for (let i=0;i<cs.length;i++){const p=cs[i]; if(p.startsWith('--')) vars[p]=cs.getPropertyValue(p).trim();}
JSON.stringify(vars);
```

**b) Computed-style survey** — tally the most-used colors, backgrounds, font
sizes/weights, radii, shadows, borders, font families and line-heights across all
elements. This reveals the real palette and scale even without design tokens.

**c) Component-level samples** — pick representative elements (primary button,
links, headings, nav item + its selected state, table head/cell, chips/badges per
status, inputs/selects, cards, app bar) and dump computed `color`,
`backgroundColor`, `font*`, `padding`, `borderRadius`, `boxShadow`, `border`,
`height`. Capture **every state** that matters (default / hover / selected /
disabled) — navigate to or observe each rather than guessing.

**d) Mine the theme/CSS bundle (highest value).** SPAs (MUI, Tailwind config,
etc.) ship a theme. Find it via `performance.getEntriesByType('resource')`
filtered to `.js`/`.css`, look for names like `theme*`, `tokens*`, `design*`,
`pathnames*`. `fetch()` it (same-origin, authenticated) and regex out the palette
(hex ramps `lighter/light/main/dark/darker`), the typography scale
(`h1..h6/body/button/caption` sizes & weights), `borderRadius`, font families,
and the shadow scale. This gives canonical tokens, not approximations.

**e) Assets inventory** — enumerate `document.fonts`, `@font-face` src URLs,
`document.images`, inline `<svg>` logos, favicons, and background images. Record
sanitized (query-stripped) URLs.

## Step 3 — Work around output filters

The browser tool may block results that look like secrets. If a JS result comes
back `[BLOCKED: Cookie/query string data]` or `[BLOCKED: Base64…]`:

- **Strip URLs** before returning: remove `https?://…`, `xmlns="http://…"`, and
  query strings. Return only the data you need (hex codes, sizes, path `d`
  attributes), not raw blobs.
- **Avoid returning base64** of assets — it gets blocked. Instead download via
  the shell (`curl`) using the sanitized asset URL.
- **Reconstruct inline SVG logos** from structured parts: extract `viewBox`,
  fill colors, and each `<path>`'s `d` coordinate string (coordinates pass the
  filter), then assemble the SVG file yourself.
- Output large data in small chunks / compact JSON to avoid truncation.

## Step 4 — Download assets

Use `curl` to save fonts, illustrations, favicons, and logos to the agreed asset
directory (default `assets/fonts/`, `assets/images/`). Verify with `file`.
For inline-SVG logos that can't be fetched, write the reconstructed SVG yourself.
Note: editor/sandbox screenshots often aren't retrievable to local disk — prefer
a generated `styleguide.html` as the visual reference over committing screenshots
(and screenshots of authenticated pages may contain real data — avoid them).

## Step 5 — Write the repository

Create a self-contained repo in the output directory. Suggested structure
(adapt names; keep it flat and readable):

```
README.md                  overview, framework, how-to-use, file index, token cheat-sheet
01-design-tokens.md        color tables (with swatches), typography scale, radius, spacing, shadow, layout dims
02-components.md           per-component specs + framework-free HTML/CSS recipes
03-layout-and-patterns.md  app shell, common page patterns, routes, observed tech stack
tokens.css                 all tokens as CSS custom properties + @font-face
theme.<ext>                native theme object for the detected kit (e.g. MUI createTheme options, Tailwind config) — omit if no kit
styleguide.html            self-contained live preview consuming tokens.css
snippets/                  runnable example pages (synthetic data)
assets/fonts/  assets/images/   downloaded + reconstructed assets
```

Content guidance:
- **Color tables**: one row per token (name, hex, swatch, usage). Inline swatch
  trick for markdown: `![](https://singlecolorimage.com/get/<HEX>/20x20)`.
- **Typography table**: variant, px, rem, weight, font.
- **Component specs**: a property table of exact values, then a copy-paste
  HTML/CSS recipe that references the `--*` custom properties. Document every
  captured state.
- **tokens.css**: group by colors / text / surface / action / typography / shape
  / spacing / shadow / layout. Include `@font-face` pointing at downloaded fonts.
- **theme file**: only if a known UI kit was detected; make it a real drop-in.
- **styleguide.html**: render swatches, type ramp, buttons, chips, nav, card,
  table — so the user can open one file and see the system.
- **README**: state the detected framework/template, capture date, how to consume
  (kit theme vs CSS vars vs preview), a file index, a token cheat-sheet, and a
  scope/notes section (light vs dark captured, synthetic data, asset IP).

## Step 6 — Verify

- Re-grep the repo for anything that must not ship: tokens, cookies, real
  customer names/IDs, tenant-specific values, raw query strings.
- Sanity-check that `tokens.css` / `theme` values match the captured data and that
  asset paths resolve.
- Report: pages inspected, framework detected, counts (tokens, components, assets),
  and any gaps (states not captured, values inferred vs extracted, dark mode).

## Adapt to the site

Not every site is a token-driven SPA. For a static/marketing site, lean on the
computed-style survey and stylesheet parsing. For Tailwind, recover the config
(colors, spacing, fontFamily) and emit a `tailwind.config` instead of a kit
theme. Scale effort to the request: a quick palette+type extract vs a full
component-by-component guide. Always prefer extracted values over guesses, and
say so when a value had to be inferred.
