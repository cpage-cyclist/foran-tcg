# Foran TCG

Foran CT's 2027 rider trading cards and the "open a pack" web page riders use on their phones.

## What's here

```
site/                     ← what Netlify publishes (netlify.toml: publish = "site")
  index.html              page skeleton
  css/pack.css            styles
  js/config.js            ← tweak here: inform rate, timings, particle counts, shake strength
  js/cards.js             the card list (base riders + informs)
  js/pack.js              timeline, animation and input
  _headers                caching (card images cached on phones for a week)
  img/                    card fronts (Firstname_Lastname.webp), informs (INF_*.webp),
                          Back.webp, pack.webp, foran.webp

The 15 base cards are designed on the Claude design canvas "Foran CT Rider Card 2027" and exported into `site/img/`.

## Rules in the page

- Packs hold 5 cards. 1 in 5 packs has an inform in the 5th slot (`INF_RATE` in `index.html`), with the dark reveal.
- 1 in 20 packs has a legend instead (`legendRate`), with a black-and-white reveal.
- Collection is 15 base + 3 inform + 1 legend = 19, plus a Kit bag tab of 9 sponsor items.
- 1 in 3 packs swaps one of the first four cards for a kit-bag item (`itemRate`). Unfound cards show as "?"; informs sit behind their rider's slot.
- Each phone keeps its own collection in the browser (localStorage key `foran27`).

## Interactions

- Hold and drag on a card to tilt it in 3D; a quick tap moves to the next card.
- In the collection, tap a found card to zoom in. Drag to tilt; flick left/right to swap between a rider's base and inform card; tap outside to close.

## Card factory

**Quickest way in:** the *Foran card builder* page on Claude (https://claude.ai/artifact/61oWGH61BaoVT8r86NhPbA). Pick the card type
(inform, upgrade, shiny, legend), the rider, upload the cut-out, fill in only what that type needs: base-card details
come from `cards/squad.json`. Requests queue up there; ask Claude to "build the new cards" and they become data files,
get rendered and checked, and arrive as one pull request.

Every card except the 15 base cards is built from data by `tools/make_cards.py`:

```
cards/data/informs/INF_<Rider>.json + .png     inform (Race Winner layout, black map, red rim)
cards/data/upgrades/UPG_<Rider>.json + .png    mid-season upgrade (silver rim, UPGRADE tag)
cards/data/legends/LEG_<Rider>.json + .png     legend (black and white, white-gold rim)
cards/data/shinies/SHN_<Rider>.json + .png     shiny (base-card layout, rider's OLD headshot, prismatic rim)
cards/squad.json                               every rider's base-card details (auto-filled into special cards)
cards/data/items/ITM_<Name>.json               sponsor kit-bag item (illustration, effect, sponsor logo)
cards/assets/                                  maps, logos and wordmark the templates use
```

1. Add or edit a `.json` file (copy an existing one), plus a transparent cut-out `.png` for rider cards.
2. Run `python3 tools/make_cards.py` (or `--check` to validate only). It checks the 280-point budget and required fields, renders the cards to `site/img/`, regenerates `site/js/cards.js` and writes a contact sheet to `tools/shots/cards_sheet.jpg`.
3. `--print` also writes large PNGs to `cards/build/` for the printer.
4. Open a pull request; merging it puts the cards in the packs.

## Tools

- `python3 tools/perf.py` plays a base pack and an inform pack at iPhone size with the CPU slowed 4×, and prints fps and janky-frame % per step. Run it before and after any animation change.
- `python3 tools/playthrough.py [--inform]` screenshots every step of a pack into `tools/shots/sheet.jpg`.
- `python3 tools/optimize_images.py` compresses `site/img/` (WebP q80, max 760px wide). Run it after adding new card images. It skips images that are already optimised.

Both need `pip install playwright pillow` and `playwright install chromium`.

## Going live

Netlify only builds commits it can verify as the repo owner's. So:

1. Changes are pushed to a branch and opened as a pull request.
2. The owner merges it on GitHub (**Merge pull request** → *Create a merge commit*). That makes a verified commit.
3. Netlify builds `main` and the site updates at foran-tcg.netlify.app.
