---
applyTo: "_includes/**,_layouts/**,_sass/**,_data/**,_plugins/**,_config*.yml,Gemfile,Gemfile.azure"
description: "Local override conventions for the jekyll-theme-zer0 remote theme — what to override, what to leave alone"
date: 2026-05-18T12:00:00.000Z
lastmod: 2026-11-20T12:00:00.000Z
---

# Jekyll Theme Override Instructions

The site uses `jekyll-theme-zer0` as a **remote theme** (declared in `_config.yml`). Local files in `_includes/`, `_layouts/`, `_sass/`, `_data/`, and `_plugins/` **override** the corresponding theme files at build time.

## Override rules

1. **Match the theme's file path exactly** to override a single file (e.g. override `_includes/header.html` by creating one with the same name locally).
2. **Don't fork the whole theme locally.** Only commit files you've actually changed. Empty/identical overrides cause drift.
3. **Don't modify the theme version** in `Gemfile` without testing a full Docker build.
4. **Custom plugins** in `_plugins/` (e.g. `obsidian_links.rb`) are loaded after theme plugins; document any side effects at the top of the file.

## Config layering

The site builds with **two configs merged**:

```bash
docker-compose exec jekyll bundle exec jekyll build --config '_config.yml,_config_dev.yml'
```

- `_config.yml` — production defaults (used by GitHub Pages)
- `_config_dev.yml` — local-dev overrides only (e.g. `url`, `baseurl`, draft toggles)
- `_config.azure.yml` — Azure Static Web Apps deployment (paired with `Gemfile.azure`)

**Never** put dev-only values in `_config.yml`.

## Data files (`_data/`)

- `_data/navigation/` — site nav structure. Keep top-level items ≤ 6.
- `_data/entity/` — business entity / contact info. Single source of truth for contact details rendered across the site.
- Use YAML, not JSON, for consistency with the theme.

## Includes (`_includes/`)

- Our own includes (no theme counterpart): `contact.html`, `contact-methods.html`, `structured-data.html`, `bash-mark.html`, `constellation.html`. Includes that shadow a theme file are listed in `.theme-overrides.yml`. Add new includes here only when the theme's version is genuinely insufficient.
- Always test rendered output in the Jekyll dev server before commit.

## Layouts (`_layouts/`)

- `landing.html` — the home page. A declared fork of the theme's layout (see `.theme-overrides.yml`).
- `marketing.html` — every other page a buyer reads before hiring us: the services pages, the case studies, `/about/`, `/contact/`, `/ai-operations/`, `/privacy/`. Our own file (the theme has no layout by that name), so it needs no row in `.theme-overrides.yml`. It reads `title`, `sub-title`, `description`, `preview`, `lastmod`, and for case studies `industry` and `outcome`; `contact_panel: true` swaps the "On this page" rail for the contact details, and `toc: false` drops the rail.
- Toolkit docs and posts stay on the theme's `default` and `article` layouts. Do not move them to `marketing`: the docs sidebar and article metadata belong there.

## Sass / CSS

- The theme ships its own Bootstrap 5 build — do not load a second Bootstrap.
- Project-specific styles live in **`assets/css/user-overrides.css`**, the site's design layer. The theme loads it last when `user_overrides: true` is set in `_config.yml` (its supported hook), together with `assets/js/user-overrides.js`; both files must exist while the flag is on. Our classes are prefixed `bash-`.
- Take colors from Bootstrap and theme custom properties (`--bs-*`, `--zer0-*`) so light and dark mode both work. For accent text use `--bash-accent` (the skin's link color), which reaches 4.5:1 in both modes; the raw primary does not on white.
- A color the theme has no token for is one of BASH's own design tokens, never a hex literal in a stylesheet. Add it to `design/bash.tokens.json`, run `node scripts/generate_design_tokens.mjs`, and read it as `var(--zer0-bash-…)`. `assets/css/bash-tokens.css` is generated and stamped: never edit it, and keep its `@import` the first rule of `user-overrides.css`. The contract is in [`docs/design-tokens.md`](../../docs/design-tokens.md).
- Do not shadow a theme partial under `_sass/` to restyle the site: that is a fork, and it has to be declared in `.theme-overrides.yml`. Never edit compiled CSS output.

## Before commit

- [ ] `docker-compose exec jekyll bundle exec jekyll build --config '_config.yml,_config_dev.yml'` succeeds
- [ ] No stray override files identical to the theme version
- [ ] Dev-only config kept in `_config_dev.yml`
- [ ] No second Bootstrap pulled in
- [ ] `node scripts/generate_design_tokens.mjs --check` passes when `assets/css/` or `design/` changed (it needs `ZER0_DESIGN_CLI`; see `docs/design-tokens.md`)
