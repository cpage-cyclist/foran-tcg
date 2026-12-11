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
cards/legend/             make_legend.py renders the Robin Mould legend card
cards/inform/             how the inform cards are made
  make_informs.py         renders INF_*.webp in the Race Winner layout (needs Playwright + Pillow)
  make_black_map.py       turns map_red.jpg into map_black.jpg (black with faint red roads)
  dany.png, dom.png, …    rider cut-out photos
```

The 15 base cards are designed on the Claude design canvas "Foran CT Rider Card 2027" and exported into `site/img/`.

## Rules in the page

- Packs hold 5 cards. 1 in 5 packs has an inform in the 5th slot (`INF_RATE` in `index.html`), with the dark reveal.
- 1 in 20 packs has a legend instead (`legendRate`), with a black-and-white reveal.
- Collection is 15 base + 3 inform + 1 legend = 19. Unfound cards show as "?"; informs sit behind their rider's slot.
- Each phone keeps its own collection in the browser (localStorage key `foran27`).

## Interactions

- Hold and drag on a card to tilt it in 3D; a quick tap moves to the next card.
- In the collection, tap a found card to zoom in. Drag to tilt; flick left/right to swap between a rider's base and inform card; tap outside to close.

## Add an inform

1. Put the rider's cut-out PNG in `cards/inform/`.
2. Add an entry to the `R` list in `make_informs.py` (photo, head position, stats, boosts, race and date).
3. Run `python3 cards/inform/make_informs.py`. It writes `site/img/INF_<Name>.webp`.
4. In `site/js/cards.js`, add the rider to `informs`.
5. Push. Netlify redeploys.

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
