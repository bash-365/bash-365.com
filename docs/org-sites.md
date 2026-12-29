# Org sites: every public site of the organization on www

Several org repositories publish a site of their own on GitHub Pages. Each deploy of this repository copies those sites, as published, into www.bash-365.com, and [`/sites/`](https://www.bash-365.com/sites/) lists them all. Why it works this way: [ADR 0004](adr/0004-copy-org-sites-at-deploy.md).

| Published by its repository | Copied to |
| --- | --- |
| <https://bash-365.github.io/arch/> | `/arch/` |
| <https://bash-365.github.io/bashos/> | `/bashos/` |
| <https://apps.bash-365.com/csv-vscode/> | `/csv-vscode/` |
| <https://bash-365.github.io/label-studio/> | `/label-studio/` |

## The parts

| File | What it is |
| --- | --- |
| [`_data/org/sites.yml`](../_data/org/sites.yml) | The list you edit: source, path, title, summary, and `skip` |
| [`scripts/sites/sites.py`](../scripts/sites/sites.py) | Finds, copies and checks the sites. Standard library only; its docstring explains how a copy is made |
| `_data/org/published.yml` | Generated: the pages and repositories as last read. `/sites/`, `robots.txt` and `search.json` render from it |
| [`pages/sites.md`](../pages/sites.md) | The directory page |
| `.github/workflows/azure-swa.yml` | Job `org-sites` copies, job `build` adds the copies to `_site` |

## How it stays current

- **A push to `main` here** copies every site again and deploys.
- **Four times a day** the same workflow copies the sites and compares them with `/sites/manifest.json` on www. It builds and deploys only when something changed. Switch this off with the repository variable `ORG_SITES_REFRESH_ENABLED=false`.
- **A new site appears by itself.** When a public org repository switches on GitHub Pages, the next run copies it to `/<repository>/` and lists it under its GitHub description. Add a row to `sites.yml` to give it better words or another path, or name it under `skip` to keep it off www.

To publish a change at once, run the *Azure Static Web Apps* workflow by hand.

## What happens when something is wrong

| Problem | Result |
| --- | --- |
| GitHub Pages does not answer | The files www serves now are used again, each checked against its hash in the manifest |
| There is no copy on www either | The site is left out, and `/sites/` links to its original address |
| The copies would pass 80 MB together | The site that does not fit is left out and linked. Azure's Free plan takes 250 MB for one environment and 500 MB for all of them, previews included |
| A copied site has the same path as one of our pages | Our page stays, and the run warns |

Every case is a warning in the workflow run; none stops a deploy of the main site.

## Keeping the site under 250 MB

The `build` job writes the size of the site, by folder, into its run summary. It warns above 225 MiB and stops above 250, where Azure refuses the site anyway. The first build with the copies, on 2026-12-28, was 207 MiB. With the 39 PNG banners saved as JPEG and 13 unused images removed it is 122: 70 of our own and 52 of copies.

What would still save the most, measured on copies of the images that day:

| Change | Saves |
| --- | --- |
| The nine large photos and pictures that pages use, some over 7,000 pixels wide, as JPEG at 1,920 pixels and quality 85 | 16 MiB |
| Post and page banners as WebP instead of JPEG. Not every social network shows WebP in a link preview | about 6 MiB |
| One Mermaid script for all of arch instead of one in each site inside it (a change in bamr87/arch) | 5 MiB |

New banners stay small by themselves: the generator writes JPEG, and `scripts/content_lint.py` warns about one over 500 KB ([preview images](preview-images.md)).

## Changing it

```bash
python3 scripts/sites/sites.py plan                                        # what is published, and where it goes
python3 scripts/sites/sites.py mirror --out .sites/mirror --write-data     # copy, and refresh published.yml
python3 scripts/sites/test_sites.py                                        # offline tests
python3 scripts/sites/sites.py check                                       # the CI gate
```

`mirror` needs an empty folder; delete `.sites/` first when you run it again.

Two things to know:

- `path` has to equal the path of `source`. The Astro sites link to their own files from the root (`/label-studio/_astro/…`), so another folder would break them.
- The original addresses keep working and still call themselves the canonical ones. To point search engines at www only, set the site's own address to www in its repository (`SITE_URL` in the `docs` workflows, `url` for arch, `site_url` for bashOS).
