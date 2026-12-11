// Tweak the feel of the pack opening here. Times are in seconds.
const CFG = {
  packSize: 5,
  informRate: 0.2,            // chance a pack has an inform in the last slot (0.2 = 1 in 5)
  shinyRate: 0.02,            // super-rare shiny (old headshot) in the last slot (0.02 = 1 in 50)
  legendRate: 0.05,           // chance of a legend instead (0.05 = 1 in 20); checked before informs
  itemRate: 0.33,             // chance one of the first four cards is a sponsor kit-bag item
  t: {
    zoom: [1.0, 1.75],        // carousel intro ends / chosen pack finishes zooming in
    cutGate: 2.0,             // when the "swipe across the top" prompt appears
    firstCardDelay: 0.75,     // tear -> first card fully out of the pack
    cardStep: 1.3,            // time each standard card takes to arrive
    carouselAutoTurn: 3.2,    // carousel turns one pack every N seconds when idle
    informCharge: 1.25,       // inform card trembles face-down for this long
    informFlip: 0.65,         // the flip itself
    informTotal: 3.7          // whole inform sequence before you can tap on
  },
  fx: {
    confetti: 50,             // foil flakes when the pack tears (lower = lighter on older phones)
    tearGlints: 26,           // little light glints from the opening
    cardSparks: 22,
    informSparks: 110,
    shake: 1,                 // camera shake strength (0 = off)
    punch: 1                  // zoom-in "punch" strength (0 = off)
  }
};
