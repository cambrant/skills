# clone-website-design

A [Claude Code](https://claude.com/claude-code) skill that reverse-engineers a live website's **visual design system** into a self-contained style-guide repository — design tokens, color tables, typography, component specs, layout patterns, downloaded fonts/images/logos, a live HTML preview, and a ready-to-use theme file. The output lets an LLM later build new apps matching the original look & feel.

It clones the *design system*, not the application — no app logic, routing, or backend is reproduced.

## What it produces

- `01-design-tokens.md` — color tables, type scale, radius, spacing, shadow, layout dims
- `02-components.md` — per-component specs + framework-free HTML/CSS recipes
- `03-layout-and-patterns.md` — app shell, page patterns, observed tech stack
- `tokens.css` — all tokens as CSS custom properties + `@font-face`
- `theme.<ext>` — native theme for a detected UI kit (MUI, Tailwind config, …)
- `styleguide.html` — self-contained live preview
- `assets/` — downloaded + reconstructed fonts, images, logos

## How it works

Extracts **exact** values via browser automation — computed styles, `:root` CSS custom properties, and the site's own theme/CSS bundle — never guesses. Tallies real usage to recover the palette and scale even when no design tokens exist.

## Hard rules

- **Read-only** — never clicks buttons or submits forms; navigates by URL only.
- **No secrets / PII** — strips tokens, cookies, query strings; uses synthetic example data.
- **No tenant-specific values** — captures the base product, not a customer skin.
- **Respects IP** — notes that downloaded assets belong to the site owner.

## Usage

Triggers on requests like "clone the design of `<site>`", "extract a style guide from `<site>`", or "capture the theme of `<url>`". Requires a browser automation tool (e.g. `claude-in-chrome`); if the site needs login, authenticate in the browser session first.
