// Branch E's card pool (Dec 21). Cam: "start a branch e where you finish the current state of the game using your best
// judgements knowing my preferences so far. Go far enough to add abilities to the card pool, new meta cards ..."
// Names, paintings and pips are Branch D's and unchanged (CARD-30; "I'm happy with how those function currently").
// EVERYTHING ELSE HERE IS CLAUDE'S DRAFT for Cam to change: which cards have rules, the levels that moved, the rumors,
// and all twelve meta cards.
//
// How the abilities were given out:
//   - Effects follow pips (Dec 18): fire destroys, water washes back, earth buries and holds, air moves.
//     scripts/test-branch-e.mjs checks every card against this. Exceptions are listed there (Sand Sea buries).
//   - Earth's hold is printed on single cards ("Can't be washed"), which also answers "fire burns a forest but not a
//     canyon, water carves a canyon but not a forest" without a new word on every card.
//   - pips -> power -> level -> rarity as a tendency (Dec 17). A place with an effect is usually one level above its pips.
//   - Three common single pips per element have no rules, and the fourth is the level 0 rare (Dec 16, Dec 18).
//   - Rules text is under 8 words (CARD-23). "Level 1 place" means level 1 or lower.
//   - The binder is called a book on the cards and in the story: Cam's lean (Dec 8, "I think i like book, greed island
//     nod"), not decided. The code still says binder.
//   - Cards without rules carry a rumor instead (Dec 10).
// lv: level. t: rules text. q: a rumor. fx: what the engine does.
//   fx.no: what can't be done to it. fx.op: what it does when it flips face up. max: highest level it reaches.
const W = "water", E = "earth", F = "fire", A = "air", ANY = "any";
const NOTHING = ["destroy", "wash", "bury", "move"];
const RAW = [
  // no, name, rarity, level, pips, art, rules text or null, fx or null, rumor or null
  [1, "Glacier", "C", 1, [W], "001-glacier", null, null, "It moved a foot last year. Nobody saw which foot."],
  [2, "Bedrock", "C", 2, [E], "002-bedrock", "Stays for the next round.", { keep: true }],
  [3, "Lava Field", "C", 2, [F], "003-lava-field", "Destroy a level 1 place.", { op: "destroy", max: 1 }],
  [4, "Spire", "C", 1, [A], "004-spire", null, null, "Climbed once. The flag up there is older."],
  [5, "Tide Pool", "C", 1, [W], "005-tide-pool", "Returns to your book after the round.", { tide: true }],
  [6, "Stone Field", "C", 1, [E], "006-stone-field", null, null, "Count the stones twice. You get two answers."],
  [7, "Ashfield", "C", 1, [F], "007-ashfield", null, null, "Something grew here the very next spring."],
  [8, "Summit", "C", 1, [A], "008-summit", "Move one of your places.", { op: "move", own: true }],
  [9, "Snowfield", "C", 1, [W], "009-snowfield", null, null, "Two sets of tracks go in. They sit down."],
  [10, "Grove", "C", 1, [E], "010-grove", "Can't be washed.", { no: ["wash"] }],
  [11, "Lava Flow", "C", 1, [F], "011-lava-flow", "Destroy this and a level 1 place.", { op: "destroy", max: 1, self: "destroy" }],
  [12, "Bluff", "C", 1, [A], "012-bluff", "You may return this when it flips.", { op: "bluff" }],
  [13, "Marsh", "C", 2, [`${W}|${E}`], "013-marsh", null, null, "The map says land. The boots say otherwise."],
  [14, "Steam Vent", "C", 2, [`${W}|${F}`], "014-steam-vent", null, null, "It breathes in, too. Wait for it."],
  [15, "Sea Stack", "C", 2, [`${W}|${A}`], "015-sea-stack", null, null, "It used to be the end of a road."],
  [16, "Flint", "C", 2, [`${E}|${F}`], "016-flint", null, null, "Every fire you have heard of started small."],
  [17, "Pass", "C", 2, [`${E}|${A}`], "017-pass", null, null, "Two old men argued here over who goes first."],
  [18, "Scrubland", "C", 2, [`${F}|${A}`], "018-scrubland", null, null, "Nobody owns it. Everybody has crossed it."],
  [19, "Wilderness", "C", 2, [ANY], "019-wilderness", null, null, "Ask four people what is out there."],
  [20, "Delta", "B", 2, [W, E], "020-delta", null, null, "The river tries every door before the sea."],
  [21, "Hot Spring", "B", 2, [W, F], "021-hot-spring", "Return a place from your void.", { op: "retrieve" }],
  [22, "Cloud Forest", "B", 2, [W, A], "022-cloud-forest", null, null, "The trees drink the sky. Listen at dawn."],
  [23, "Volcano", "B", 3, [E, F], "023-volcano", "Destroy a level 2 place.", { op: "destroy", max: 2 }],
  [24, "Sea Cliff", "B", 2, [E, A], "024-sea-cliff", null, null, "The house at the edge was once inland."],
  [25, "Desert", "B", 3, [F, A], "025-desert", "Move a level 2 place.", { op: "move", max: 2 }],
  [26, "Mangrove", "B", 2, [W, E], "026-mangrove", "Can't be washed.", { no: ["wash"] }],
  [27, "Mud Pots", "B", 2, [W, F], "027-mud-pots", null, null, "They say it is talking. They won't say what."],
  [28, "Waterfall", "B", 3, [W, A], "028-waterfall", "Wash a level 2 place.", { op: "wash", max: 2 }],
  [29, "Cinder Cone", "B", 2, [E, F], "029-cinder-cone", null, null, "Younger than the farm that was under it."],
  [30, "Canyon", "B", 2, [E, A], "030-canyon", "Can't be destroyed.", { no: ["destroy"] }],
  [31, "Savanna", "B", 2, [F, A], "031-savanna", null, null, "It burns every year, and it is never late."],
  [32, "Spring", "B", 2, [W, F], "032-spring", "Returns to your book after the round.", { tide: true }],
  [33, "Mountain Range", "B", 3, [E, A], "033-mountain-range", "Nothing can affect this.", { no: NOTHING }],
  [34, "Fumarole", "B", 2, [F, A], "034-fumarole", null, null, "The birds go around. So should you."],
  [35, "Sky Isle", "B", 3, [A, ANY], "035-sky-isle", null, null, "Three sailors drew it. The drawings match."],
  [36, "Tidal Flat", "B", 3, [W, ANY], "036-tidal-flat", "Returns to your book after the round.", { tide: true }],
  [37, "Old Growth", "B", 3, [E, ANY], "037-old-growth", "Can't be washed.", { no: ["wash"] }],
  [38, "Obsidian", "B", 3, [F, ANY], "038-obsidian", null, null, "Look long enough and it looks first."],
  [39, "Hidden Valley", "B", 3, [ANY, ANY], "039-hidden-valley", "Costs 1 with a 15-card book.", { small: true }],
  [40, "Deep Lake", "B", 3, [W, W], "040-deep-lake", null, null, "They ran out of rope before it ran out of lake."],
  [41, "Plateau", "B", 3, [E, E], "041-plateau", "Can't be destroyed.", { no: ["destroy"] }],
  [42, "Lava Lake", "B", 3, [F, F], "042-lava-lake", null, null, "It has a tide. Nobody can say what pulls it."],
  [43, "Twin Peaks", "B", 3, [A, A], "043-twin-peaks", null, null, "One is taller. They take turns."],
  [44, "Mirage", "B", 2, [], "044-mirage", "Copies the symbols beside it.", { copy: true }],
  [45, "Caldera Lake", "A", 4, [W, E, F], "045-caldera-lake", "Bury a place.", { op: "bury" }],
  [46, "Rainforest", "A", 3, [W, E, A], "046-rainforest", "Can't be destroyed.", { no: ["destroy"] }],
  [47, "Geyser Basin", "A", 4, [W, F, A], "047-geyser-basin", "Wash a place.", { op: "wash" }],
  [48, "Red Canyon", "A", 3, [E, F, A], "048-red-canyon", "Can't be destroyed.", { no: ["destroy"] }],
  // The next twelve hold two of one element and one of another, so with "exactly four" they can never sit in a balanced
  // world. Pips weren't Claude's to change, so they are the pool's strongest interaction instead.
  [49, "Archipelago", "A", 3, [W, W, E], "049-archipelago", "With eight water, win the round.", { win: { el: W, n: 8 } }],
  [50, "Boiling Lake", "A", 3, [W, W, F], "050-boiling-lake", "Wash a place and this.", { op: "wash", self: "wash" }],
  [51, "Misty Fjord", "A", 3, [W, W, A], "051-misty-fjord", "Wash two level 1 places.", { op: "wash", max: 1, count: 2 }],
  [52, "Floodplain", "A", 5, [W, E, E], "052-floodplain", "Wash a world.", { op: "washWorld" }],
  [53, "Smoking Hills", "A", 3, [E, E, F], "053-smoking-hills", "Destroy a place.", { op: "destroy" }],
  [54, "Highlands", "A", 3, [E, E, A], "054-highlands", "Bury two level 1 places.", { op: "bury", max: 1, count: 2 }],
  [55, "Lava Coast", "A", 3, [W, F, F], "055-lava-coast", "Destroy two level 1 places.", { op: "destroy", max: 1, count: 2 }],
  [56, "Lava Plain", "A", 4, [E, F, F], "056-lava-plain", "Destroy every level 1 place.", { op: "destroyAll", max: 1 }],
  [57, "Sand Sea", "A", 3, [F, F, A], "057-sand-sea", "Bury a place.", { op: "bury" }],
  [58, "Cloud Sea", "A", 3, [W, A, A], "058-cloud-sea", "Move a place across the table.", { op: "cross" }],
  [59, "Stone Towers", "A", 4, [E, A, A], "059-stone-towers", "Swap any two places.", { op: "swap" }],
  [60, "High Desert", "A", 3, [F, A, A], "060-high-desert", "Move two places.", { op: "move", count: 2 }],
  [61, "Lagoon", "A", 4, [W, W, W], "061-lagoon", "Returns to your book after the round.", { tide: true }],
  [62, "Moor", "A", 4, [E, E, E], "062-moor", "Can't be washed.", { no: ["wash"] }],
  [63, "Cinder Field", "A", 4, [F, F, F], "063-cinder-field", null, null, "Walk quickly. Do not ask how far."],
  [64, "Peak", "A", 4, [A, A, A], "064-peak", null, null, "From here, you can see it isn't the highest."],
  [65, "Ice Sheet", "A", 0, [W], "065-ice-sheet", null, null, "Nobody goes. Nobody needs to. It arrives."],
  [66, "Thicket", "A", 0, [E], "066-thicket", null, null, "It wasn't there when you went to bed."],
  [67, "Badlands", "A", 0, [F], "067-badlands", null, null, "No one was asked. It was simply so."],
  [68, "Wind Gap", "A", 0, [A], "068-wind-gap", null, null, "You will know it by who stops talking."],
  [83, "Ice Floe", "C", 2, [W], "083-ice-floe", "Wash a level 1 place.", { op: "wash", max: 1 }],
  [84, "Shoal", "C", 1, [W], "084-shoal", null, null, "Low water shows the old road. Briefly."],
  [85, "Fen", "B", 3, [W, E], "085-fen", "Bury a level 2 place.", { op: "bury", max: 2 }],
  [86, "Hill", "C", 1, [E], "086-hill", null, null, "Good for one sheep and a long think."],
  [87, "Meadow", "C", 1, [E], "087-meadow", null, null, "They set the table here. The first one."],
  [88, "Cavern", "C", 2, [E], "088-cavern", "Bury a level 1 place.", { op: "bury", max: 1 }],
  [89, "Dune", "C", 1, [F], "089-dune", null, null, "It has buried three signs saying Dune."],
  [90, "Barrens", "C", 1, [F], "090-barrens", null, null, "Empty, they say. They didn't stay the night."],
  [91, "Crater", "B", 2, [E, F], "091-crater", "Can't be destroyed.", { no: ["destroy"] }],
  [92, "Ledge", "C", 1, [A], "092-ledge", null, null, "Room for two, if neither one fidgets."],
  [93, "Ridge", "C", 1, [A], "093-ridge", null, null, "Two old men used to race clouds up here."],
  [94, "Eyrie", "C", 2, [A], "094-eyrie", "Move a level 1 place.", { op: "move", max: 1 }],
  [95, "Hanging Valley", "B", 3, [], "095-hanging-valley", "If balanced, its world scores one more.", { bonus: 1 }],
  [96, "Ocean", "S", 5, [W, W, W, W], "096-ocean", "Wash a place.", { op: "wash" }],
  [97, "Pangaea", "S", 5, [E, E, E, E], "097-pangaea", "Nothing can affect this.", { no: NOTHING }],
  [98, "Core", "S", 5, [F, F, F, F], "098-core", "Destroy a place.", { op: "destroy" }],
  [99, "Trade Winds", "S", 5, [A, A, A, A], "099-trade-winds", "Move two places.", { op: "move", count: 2 }],
  [100, "Origin", "S", 5, [W, E, F, A], "100-origin", null, null, "Nobody you know has seen it. Ask why."],
];
// Meta cards: "like outside the game, as if a third person is standing above the table and says something like, 'Ooh,
// what if you did that?'" (Dec 18). So they aren't placed. You say one: it's face up, it happens at once, it costs its
// level, and it goes to your void. They touch turns, levels, information and the stake, never a place.
// Art is cropped from the shop's own scenes. Two of the pool's hundred slots are left open.
const META = [
  [69, "Look", 1, "See their book this turn.", "look", "“Go on, show us what you've got.”"],
  [70, "Eavesdrop", 1, "See their face-down cards this turn.", "eaves", "“I'm not saying anything. I'm just saying.”"],
  [71, "Hush", 1, "They get one more card this turn.", "hush", "“Shh. Watch this bit.”"],
  [72, "Patience", 1, "Two more levels next turn.", "patience", "“No rush. Nobody's going anywhere in this.”"],
  [73, "Heckle", 1, "They have one less level next turn.", "heckle", "“Is that what you're going with?”"],
  [74, "Echo", 1, "Return a place from your void.", "echo", "“Didn't somebody already say that?”"],
  [75, "Raise", 1, "The winner takes one more card.", "raise", "“Make it interesting, then.”"],
  [76, "Tall Tale", 2, "Your next place costs 1.", "tall", "“And it was *this* big.”"],
  [77, "Call It", 4, "The round ends after this turn.", "call", "“Kettle's on. Last one.”"],
  [78, "Linger", 3, "This round has one more turn.", "linger", "“You can't stop there.”"],
  [79, "Rematch", 4, "Start this round over.", "rematch", "“Doesn't count. I wasn't looking.”"],
  [80, "All In", 4, "This round decides the contest.", "allin", "“Oh, now *that* I'll stay up for.”"],
];
export const CARDS = [
  ...RAW.map(([no, n, r, lv, p, img, t, fx, q]) => ({ no, n, r, lv, p, img, t, fx: fx || {}, q: q || null, kind: "place" })),
  ...META.map(([no, n, lv, t, say, q]) => ({ no, n, r: "M", lv, p: [], img: "m-" + say, t, fx: { say }, q, kind: "meta" })),
];
const BY = new Map(CARDS.map((c) => [c.no, c]));
export const card = (no) => BY.get(no);
export const byName = (n) => { const c = CARDS.find((x) => x.n === n); if (!c) throw new Error("no card called " + n); return c.no; };
export const list = (names) => names.trim().split(/\s*,\s*/).map(byName);
export const RWORD = { C: "common", B: "uncommon", A: "rare", S: "pinnacle", M: "meta" };

// Ready-made binders for test matches. The first is the book the story starts with; the rest hold 24.
export const BINDERS = {
  starter: { n: "The Lost Book", d: "15 cards. What the story starts you with.", c: list("Glacier, Shoal, Tide Pool, Marsh, Stone Field, Hill, Grove, Cavern, Dune, Ashfield, Lava Flow, Scrubland, Spire, Ledge, Summit") },
  compass: { n: "Compass", d: "24 cards. One of each, any way you can.", c: list("Glacier, Tide Pool, Ice Sheet, Stone Field, Bedrock, Thicket, Dune, Lava Flow, Badlands, Spire, Bluff, Wind Gap, Delta, Canyon, Savanna, Spring, Mountain Range, Volcano, Waterfall, Rainforest, Geyser Basin, Hidden Valley, Origin, Patience") },
  tides: { n: "Tides", d: "24 cards. Water: patient, and it all comes back.", c: list("Glacier, Snowfield, Shoal, Tide Pool, Ice Sheet, Ice Floe, Marsh, Steam Vent, Sea Stack, Wilderness, Deep Lake, Tidal Flat, Lagoon, Ocean, Archipelago, Boiling Lake, Misty Fjord, Waterfall, Hot Spring, Mirage, Fen, Echo, Patience, Linger") },
  roots: { n: "Roots", d: "24 cards. Earth: build it, bury the rest.", c: list("Stone Field, Hill, Meadow, Grove, Thicket, Bedrock, Cavern, Marsh, Flint, Pass, Wilderness, Plateau, Old Growth, Moor, Pangaea, Fen, Highlands, Mountain Range, Smoking Hills, Mirage, Hanging Valley, Caldera Lake, Hush, Heckle") },
  embers: { n: "Embers", d: "24 cards. Fire: quick, and nothing is safe.", c: list("Dune, Barrens, Ashfield, Lava Flow, Badlands, Lava Field, Steam Vent, Flint, Scrubland, Wilderness, Lava Lake, Obsidian, Cinder Field, Core, Volcano, Smoking Hills, Lava Coast, Lava Plain, Sand Sea, Mirage, Desert, Call It, Raise, All In") },
  gales: { n: "Gales", d: "24 cards. Air: nothing stays where you put it.", c: list("Spire, Ledge, Ridge, Summit, Wind Gap, Bluff, Eyrie, Sea Stack, Pass, Scrubland, Wilderness, Twin Peaks, Sky Isle, Peak, Trade Winds, Cloud Sea, Stone Towers, High Desert, Desert, Waterfall, Mirage, Look, Eavesdrop, Tall Tale") },
};
