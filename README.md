# Taktikos

A static football scouting site: reports built on public data, a tool to build your own shortlist, and a game where you back players before the market does.

## Pages

| Path | Page | Status |
| --- | --- | --- |
| `/` | Home (Floodlights hero, how a report works, latest reports) | Done |
| `/reports/arsenal-winger/` | Report: Solving Arsenal's Winger Problem | Done, sample players |
| `/build/` | Build your own | Done, sample players |
| `/your-assets/` | Your Assets (three layouts to pick from) | Done, sample players |
| `/dossiers/` | Dossiers: one player, in five parts | Done, sample player |
| `/tactics/` | Tactics board: Pitch First, a working board | Done |
| `/method/` | Method: The Pipeline | Done |
| `/about/` | About: The Scout's Desk | Done |
| `/404.html` | Not found: Out of Play | Done |

Shared files live in `lib/`: GSAP, ScrollTrigger, Lenis, three.js r128, `site.js`, which links the nav on every page, and `pages.css` for the newer pages.

## Publish on GitHub Pages

1. Settings, then Pages.
2. Source: deploy from a branch. Branch: `main`, folder `/ (root)`.
3. Save. The site appears at `https://<username>.github.io/<repo>/` after a minute or two.

GitHub Pages is free for public repositories. A private repository needs a paid GitHub plan for Pages.

## Data

- Reports: FotMob 2025/26 league leaderboards (stats, xG, transfer values), read by hand. Each report names its read dates.
- Build Your Own: API-Football season stats, fetched by `scripts/fetch.py` and built into `lib/players-real.js`.
- Your Assets: sample players and numbers.
