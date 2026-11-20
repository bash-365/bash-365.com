# Design tokens: where the site's design values live

> The site states its theme in the zer0-mistakes design kit's format: `zer0.design.json` names the skin and the modes, `design/bash.tokens.json` holds the values that are BASH's own, and the kit's CLI builds those into one stamped stylesheet the design layer reads. Change a color in the token file, never in a stylesheet.

This is the operator's page: the facts, the commands and the traps. `docs/` is excluded from the Jekyll build, so it is internal.

## The facts

| Item | Value |
| --- | --- |
| Theme the site renders | `bamr87/zer0-mistakes`, skin `aqua`, light and dark; the mode follows the visitor (`defaultMode: auto`, the theme's `color_mode_default`) |
| Config | `zer0.design.json` at the repository root, where the kit's `check` looks for it |
| Token source | `design/bash.tokens.json`, in the W3C Design Tokens format |
| Generated stylesheet | `assets/css/bash-tokens.css`: stamped, committed, never edited. It holds only what the site adds to the skin: 11 custom properties, 1.1 KB |
| Loaded by | The first rule of `assets/css/user-overrides.css`, `@import url("bash-tokens.css")`. The theme links that file on every page when `user_overrides: true` |
| Build and check | `zer0-design build` and `zer0-design check`, the kit's CLI, run through `scripts/generate_design_tokens.mjs` (with `--check`) |
| Before and after proof | `scripts/compare_design_tokens.mjs` |
| The kit | `packages/tokens` and `packages/cli` in `bamr87/zer0-mistakes`, version 0.1.0, from the commit that added `emit: "changes"`. It is not on npm: set `ZER0_DESIGN_CLI` to its `zer0-design.mjs` |

Neither `zer0.design.json` nor `design/` ships: both are in the `exclude` lists of `_config.yml` and `_config_dev.yml`. Only the generated stylesheet does.

## BASH's own tokens

They sit in one group, `bash`, and add to the skin. None overrides a theme token.

| Token | Custom property | Value | Read by |
| --- | --- | --- | --- |
| `bash.band.start`, `bash.band.mid`, `bash.band.end` | `--zer0-bash-band-start`, `-mid`, `-end` | `#10294a`, `#071628`, `#030811` | `--bash-band-dark` in `user-overrides.css`: the home hero, the mission quote, every marketing page header, and the dark stage of `_includes/constellation.html` |
| `bash.link`, `bash.link-hover` | `--zer0-bash-link`, `--zer0-bash-link-hover`, and an `-rgb` companion for each | The skin's `color.link` and `color.link-hover`: `#006d99` and `#005577` in light, `#67d7ec` and `#9ae8f5` in dark | The three dark bands |
| `bash.figure.backdrop` | `--zer0-bash-figure-backdrop` | `#eef2f6` | `.bash-prose img` |
| `bash.logo.red`, `bash.logo.yellow`, `bash.logo.teal` | `--zer0-bash-logo-red`, `-yellow`, `-teal` | `#a11111`, `#ffe900`, `#376986` | No stylesheet yet. They mirror the brand doc; the check keeps them equal to `_config.yml` `theme_color` and `assets/brand/color_scheme` |

`bash.link` exists because of how the theme scopes its tokens. The theme declares `--zer0-color-link` on `<html>` only, so a block marked `data-bs-theme="dark"` on a light page inherits the light value. The generated file declares `--zer0-bash-link` again on every `data-bs-theme="dark"` block, so a dark band reads the dark value in both modes. The band's markup has to carry that attribute: `_layouts/landing.html` and `_layouts/marketing.html` do.

The gradient's shape (`radial-gradient(120% 90% at 50% 0%, … 0%, … 45%, … 100%)`) stays in `user-overrides.css`. The kit has no gradient type, so only the three stops are tokens.

## Change a value

1. Edit `design/bash.tokens.json`. To change the skin or the modes, edit `zer0.design.json`.
2. Build: `ZER0_DESIGN_CLI=/path/to/zer0-mistakes/packages/cli/zer0-design.mjs node scripts/generate_design_tokens.mjs`
3. Check: the same command with `--check`.
4. Commit the token source and `assets/css/bash-tokens.css` together.

A new token is read as `var(--zer0-bash-<path>)`, with the dots of its path as dashes. A token that takes a different value in dark mode goes under `darkTokens` in `zer0.design.json`.

## What the config's keys are for

`zer0.design.json` is the shape the kit documents for a site that already uses the Jekyll theme. The last column says what leaving a key out does; the two counts were measured on 2026-11-20 with `scripts/compare_design_tokens.mjs` over the ten sampled pages.

| Key | Why | Without it |
| --- | --- | --- |
| `"emit": "changes"`, `"against": "aqua"` | The theme's stylesheet already declares the skin's tokens, so the file carries only what the site adds | The whole set, 113 custom properties at 5.8 KB, lands after the theme and replaces its values, among them the three `theme_color` roles in the table further down: 495 differences, on every page, in both modes |
| `"literal": true` | `bash.link` is an alias. Printed as a value, it is restated on every dark block | The alias is written as `var(--zer0-color-link)`, which the browser resolves on `<html>`, so links and eyebrows in a dark band take the light color: 147 differences, in light mode, on the eight pages with a band |
| `"layer": false` | Nothing else declares these names, so no layer is needed | A browser without `@layer` drops a layered file whole, and the band's background with it |
| `"colorScheme": false` | The theme owns the color mode | The file would set `color-scheme` on every block that scopes a mode |

## What the check covers

`node scripts/generate_design_tokens.mjs --check` exits 1 when any of these fails, 2 when `ZER0_DESIGN_CLI` is missing or names a kit too old to build a site's changes only:

1. `zer0-design build --check`: `assets/css/bash-tokens.css` is exactly what `zer0.design.json` builds today.
2. `zer0-design check assets/css --literals assets/css`: no stamped file was edited, the configured skin keeps its text contrast in both modes, and no stylesheet outside a token file holds a hex color. No file is on its `--allow` list.
3. The generated file declares only `--zer0-bash-*` names, as values. A theme token in it is an override, which repaints the site, or the whole set; a `var()` in it is the `literal` case above.
4. `assets/css/user-overrides.css` starts with the `@import` of the generated file. A rule placed above it would switch the import off without an error.
5. Every `--zer0-bash-*` name read in `assets/css/`, `_layouts/` or `_includes/` is one the generated file declares. A misspelled name would otherwise render as no color at all.
6. `bash.logo.*` equals `theme_color.red`, `yellow` and `teal` in `_config.yml`, and `assets/brand/color_scheme`.

The first two are the kit's. The other four are this site's, and live in the script. No workflow runs any of it yet, because the kit is not installable in CI. Run it by hand when `assets/css/` or `design/` changes.

## What the config does not state

`zer0.design.json` says `aqua`, and that is the palette the pages render, with one exception it does not carry. The theme's `_includes/core/tokens-inline.html` turns five keys of `theme_color` in `_config.yml` into theme tokens on every page:

| `theme_color` key | Theme token | Rendered | The kit's `aqua` |
| --- | --- | --- | --- |
| `secondary` | `--zer0-color-secondary` | `#6c757d` | `#6c757d` |
| `red` | `--zer0-color-danger` | `#a11111` | `#dc3545` |
| `yellow` | `--zer0-color-warning` | `#ffe900` | `#ffc107` |
| `green` | `--zer0-color-success` | `#28a745` | `#28a745` |
| `teal` | `--zer0-color-info` | `#376986` | `#17a2b8` |

They stay in `_config.yml`, their one source. Restating them as overrides here would put theme tokens in the generated file.

`theme_color.main`, `blue` and `purple` render nothing: the theme applies them only when no palette skin is active. The brand doc names `#007bff` as the UI primary while the `aqua` skin renders `#00b4d8`. Which one is right is the maintainer's decision, and it is open.

## Prove a change repainted nothing

`scripts/compare_design_tokens.mjs` loads the same pages of two builds in Chromium, in light and dark, and compares every element's computed colors, gradients, radii and shadows, and every custom property on `<html>` and on each `data-bs-theme` block.

```bash
# Build the tree before the change and the tree after it, then serve both.
python3 -m http.server 4601 --bind 127.0.0.1 --directory /path/to/site-before &
python3 -m http.server 4602 --bind 127.0.0.1 --directory /path/to/site-after &
node scripts/compare_design_tokens.mjs --before http://127.0.0.1:4601 --after http://127.0.0.1:4602
```

The run that moved the literals into tokens is recorded in [`test/evidence/design-tokens/`](../test/evidence/design-tokens/README.md): no difference across 404,136 computed values.

## Literals still outside the tokens

| Where | Value | Why it stayed |
| --- | --- | --- |
| `assets/css/user-overrides.css`, `.bash-page-banner` | `0 1.5rem 3rem rgba(0, 0, 0, 0.35)` | No theme shadow token has this value |
| `assets/css/user-overrides.css`, fallbacks inside `var()` | `rgba(128, 128, 128, 0.2)`, `0 0.5rem 1.25rem rgba(0, 0, 0, 0.18)`, `0.75rem` | They name the theme token they stand in for |
| `_includes/constellation.html` | The band gradient, as the fallback of `var(--bash-band-dark, …)` | The include is copied into other sites, where that variable does not exist |
| `_includes/constellation.html` | `#dee2e6`, the text color of the dark stage | The theme has this value only inside a dark scope, and the stage is not one |
| `pages/_about/organization/amr.md` | An inline style block built on `#007bff` | Outside the design layer, and it is the documented blue the brand decision above concerns |
