# pynenc.org

Source for the [pynenc.org](https://pynenc.org) landing page — built with [Jekyll](https://jekyllrb.com) on the [Beautiful Jekyll](https://beautifuljekyll.com) theme, with layouts and styles of its own, deployed automatically to GitHub Pages on every push to `main`.

## Prerequisites

- Ruby ≥ 3.2 (`brew install ruby` on macOS, or use `rbenv`/`asdf`)
- Bundler (`gem install bundler`)

## Quick start

```sh
make install   # bundle install
make serve     # jekyll serve --livereload → opens http://localhost:4000
```

## Makefile targets

| Target              | Description                                        |
| ------------------- | -------------------------------------------------- |
| `make install`      | Install Ruby dependencies                          |
| `make serve`        | Serve locally with live-reload (opens browser)     |
| `make serve-drafts` | Serve including unpublished draft posts            |
| `make build`        | Production build into `_site/`                     |
| `make clean`        | Remove `_site/` and Jekyll caches                  |
| `make update`       | Update all gems to latest compatible versions      |
| `make check`        | Run `jekyll doctor` to diagnose config issues      |
| `make examples`     | Run every example on the site, on published packages |
| `make open`         | Open `http://localhost:4000` in your browser       |

## Project layout

```
_config.yml          # Site-wide settings (theme, nav, colours, social links)
index.html           # Home page: Rustvello first, then the other projects and the blog
rustvello.html       # /rustvello/
pynenc.html          # /pynenc/
piceli.html          # /piceli/
cistell.html         # /cistell/
_layouts/                    # base, landing (those five pages), page and post
_includes/nav.html, footer.html   # Header and footer of every page
_data/projects.yml           # The four projects, with their docs and repositories, for the header
assets/css/site.css          # The one stylesheet. Fonts and colours are at the top
assets/fonts/                # Inter, Bricolage Grotesque and Geist Mono, with their licences (OFL)
assets/img/family/           # The logos, one SVG each, on a transparent background
assets/js/site.js            # Every page: copy buttons, pictures that open large
assets/js/landing.js         # Tabs, the side menu and the three demos of the project pages
_includes/shot.html          # A capture: sizes, caption, opens large
_includes/examples/          # Every example shown, with its recorded output
_includes/demos/             # The three demos
_data/                       # Also the recorded answers of Cistell and Piceli for the demos
scripts/                     # Run the examples and record the demo data
page2.html           # Old address, sends readers to /blog/
about.markdown       # About page
_posts/              # Blog posts (YYYY-MM-DD-title.markdown)
assets/img/          # Images (logo, avatar)
.github/workflows/   # GitHub Actions CI/CD
Makefile             # Local development shortcuts
Gemfile              # Ruby dependencies (github-pages gem)
```

## Making changes

- **Home page** — edit [`index.html`](index.html)
- **Project pages** — edit `rustvello.html`, `pynenc.html`, `piceli.html` or `cistell.html`. The list `depths` at the top, where a page has one, is the menu on the left of wide screens: each entry is the `id` of a section and its name
- **Examples** — edit the file in `_includes/examples/`, then run `uv run --script scripts/check_examples.py --update`. The page shows the file and the output it printed. Never type output by hand
- **Demo data** — `uv run --script scripts/cistell_sources.py` and `uv run --script scripts/record_piceli.py` record it again
- **Site settings** (title, social links) — edit [`_config.yml`](_config.yml)
- **Fonts and colours** — the top of [`assets/css/site.css`](assets/css/site.css)
- **Logos** — `assets/img/family/`. All are built from the same mushroom; keep its shapes and colours the same in each. `pynenc-small.svg` has fewer lines, for 24 px and less
- **Rust examples** — `*.rs.txt` files are not run by the script: compile them by hand before a change goes out
- **Captures** — put the large one in `assets/img/`, with smaller copies named `name-640.webp`, and show it with `_includes/shot.html`
- **About page** — edit [`about.markdown`](about.markdown)
- **Blog posts** — add `_posts/YYYY-MM-DD-your-title.markdown`

## Deployment

Every push to `main` triggers the [GitHub Actions workflow](.github/workflows/jekyll.yml), which builds and deploys to GitHub Pages automatically.

Test a production build locally before pushing:

```sh
make build
```

## Updating dependencies

```sh
make update   # bundle update — upgrades github-pages and all gems
```

After updating, run `make build` to confirm nothing is broken, then commit the updated `Gemfile.lock`.

## License

BSD 3-Clause — see [LICENSE](LICENSE).
