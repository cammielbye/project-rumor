// The start of the story: a small corner of the Greywater Reach, four places and five people. Claude's draft, built from
// what's on the World Sketch canvas (the Reach, Relics of the Past, Marrow's Curios, Dunstan, Milo and Vanessa) and from
// Cam's notes: a story that starts small and personal, a hidden gem in an out-of-the-way shop (FEEL-01), collectors who
// want the same card (CORE-01), everyone with something to say (WORLD-07), and a world that remembers (WORLD-08).
// Words stay neutral: nobody here is a villain, and nothing destroyed is mourned.
import { list, byName, card } from "./cards.js";

export const PLACES = {
  relics: { n: "Relics of the Past", kind: "Card shop, on the wet side of the lane", img: "img/relics.png", w: 360, h: 220, at: [23, 33.8], text: "Green paper, brown wood, one lamp. It smells of pipe smoke and old cardboard." },
  docks: { n: "Wick’s End", kind: "Fishing village, boats in", img: "img/docks.png", w: 360, h: 200, at: [17.6, 44], text: "Gulls, tar and salt. Somebody has turned a crate over and set out two seats." },
  tower: { n: "The Lantern Tower", kind: "Old lighthouse on the headland", img: "img/tower.png", w: 360, h: 200, at: [17.6, 12], text: "Nobody tends the light any more. The door has never been locked. There’s nothing to take but the stairs." },
  marrow: { n: "Marrow’s Curios", kind: "Down a lane that isn’t on the map", img: "img/marrow.png", w: 360, h: 200, at: [52, 60], text: "No bigger than a cupboard. Clocks that don’t run, jars of buttons, a cat asleep on the ledger." },
};
// Where to tap in each picture, in percent.
export const SPOTS = {
  relics: [{ k: "wendell", x: 69, y: 42, l: "Wendell" }, { k: "milo", x: 12.3, y: 71, l: "Milo" }, { k: "case", x: 40, y: 37, l: "The case" }, { k: "box", x: 8.5, y: 58, l: "The loose box", if: (g) => g.owned() < 15 }],
  docks: [{ k: "dunstan", x: 45, y: 80, l: "Dunstan" }],
  tower: [{ k: "stairs", x: 65, y: 52, l: "The stairs" }],
  marrow: [{ k: "marrow", x: 39, y: 48, l: "Old Marrow" }, { k: "vanessa", x: 87, y: 62, l: "Vanessa" }, { k: "cat", x: 58.5, y: 62, l: "The cat" }, { k: "underbox", x: 31, y: 79, l: "The box", if: (g) => !g.f.gem }],
};

export const PEOPLE = {
  wendell: { n: "Wendell Hollis", tag: "Keeps the shop. Keeps the pipe lit.", pic: "img/p-wendell.png" },
  marrow: { n: "Old Marrow", tag: "Won’t sell to anyone in a hurry.", pic: "img/p-marrow.png" },
  milo: { n: "Milo Finch", tag: "Twelve. A paper round, a satchel, and opinions.", pic: "img/p-milo.png", best: 1, style: { love: "fire", eager: true, noise: 16, thrift: 0.1, slip: 0.33 }, want: ["Smoking Hills", "Volcano", "Lava Flow"],
    binder: list("Dune, Barrens, Ashfield, Lava Flow, Lava Field, Fumarole, Flint, Steam Vent, Scrubland, Cinder Cone, Volcano, Lava Lake, Savanna, Hill, Ridge") },
  dunstan: { n: "Dunstan Rook", tag: "Sixties. Fishes, mostly. Talks, a bit.", pic: "img/p-dunstan.png", best: 3, style: { love: "water", noise: 7, thrift: 1.5, slip: 0.05 }, want: ["Cloud Sea", "Lagoon", "Tide Pool"],
    binder: list("Glacier, Snowfield, Shoal, Tide Pool, Ice Floe, Spire, Ridge, Ledge, Eyrie, Bluff, Sea Stack, Cloud Forest, Waterfall, Deep Lake, Twin Peaks, Misty Fjord, Patience") },
  vanessa: { n: "Vanessa Marlowe", tag: "A grey coat, and a ledger she never closes.", pic: "img/p-vanessa.png", best: 3, style: { noise: 9, thrift: 0.5, early: 4, slip: 0.36 }, want: ["Hidden Valley", "Spring", "Ice Sheet"],
    binder: list("Spring, Snowfield, Ice Sheet, Meadow, Grove, Barrens, Lava Field, Ridge, Eyrie, Canyon, Delta, Rainforest, Geyser Basin, Mountain Range, Eavesdrop, Raise") },
};

const nm = (no) => card(no).n;
const lastLost = (g, k) => g.npc[k].got.at(-1), lastWon = (g, k) => g.npc[k].gave.at(-1);
const has = (g, name) => g.col.some((c) => c === byName(name));

// A line is a string, or [who, string]. A choice is [label, what happens], where what happens is a function of the game.
// Each function below returns { say: [...], ask: [...] }.
export const TALK = {
  // ---- Relics ----
  arrive: (g) => ({ who: "wendell", say: ["Door sticks. Most people decide it’s locked and go home.", "You’re dripping on the good rug. Drip on the other one.", "What do I call you?"], name: true }),
  book: (g) => ({ who: "wendell", say: [`${g.name}. Well, ${g.name}, the next ferry’s when the tide feels like it, and there’s been something on this shelf for forty years.`,
    "A man left it. Said to give it to the next one who came in out of the rain and didn’t ask the price of anything. You haven’t asked.",
    "It’s a book. Cards, not reading. Fifteen of them, and a sixteenth pocket with nothing in it. He’d written on that one. Go on, look."],
    ask: [["Look in the sixteenth pocket", (g) => g.show("label")]] }),
  book2: (g) => ({ who: "wendell", say: ["No, I don’t know either. I’ve had forty years and I’ve come up with a sandwich.", "That’s Milo at the table. He’s twelve and he has never once passed a turn. Have a game with him. One round. He needs to lose to somebody new."], end: (g) => { g.f.met = true; g.hear("label"); g.save(); } }),
  wendell: (g) => {
    const s = !g.npc.milo.played ? "Milo’s waiting. He’s bad at it. Waiting, I mean. He’s all right at cards." : g.f.gem ? "Well? What was it? No, don’t tell me. I’ve got rather attached to not knowing." : g.f.tower && !g.f.marrow ? "A shop down there? There’s never been a shop down there. I’d know. I’d be furious." : g.npc.dunstan.played ? "The tower? Nobody’s lit that in years. Mind the ninth stair." : "Dunstan knew the man better than I did. He’s down at the boats. He’s always down at the boats.";
    return { who: "wendell", say: [s], ask: [["Was it always your shop?", (g) => g.talk("wendellFirst")], ["Is there one you’re after?", (g) => g.talk("wendellFav")], ["What’s in the case?", (g) => g.shop()], ...(g.owned() < 15 ? [["I’ve run short of cards", (g) => g.looseBox()]] : []), ["Goodnight, Wendell", null]] };
  },
  wendellFirst: () => ({ who: "wendell", say: ["My father’s, first. He lost the upstairs at cards, to a man with better earth. We’ve rented it back ever since."], ask: [["Something else", (g) => g.talk("wendell")], ["Goodnight, Wendell", null]] }),
  wendellFav: () => ({ who: "wendell", say: ["The one I haven’t seen yet. Everybody says that. I’ve got a list."], ask: [["How long is the list?", (g) => g.talk("wendellList")], ["Something else", (g) => g.talk("wendell")]] }),
  wendellList: () => ({ who: "wendell", say: ["That’s the trouble. Every time I cross one off, somebody comes in with another."], ask: [["Something else", (g) => g.talk("wendell")], ["Goodnight, Wendell", null]] }),
  milo: (g) => {
    const p = g.npc.milo, L = lastLost(g, "milo"), W = lastWon(g, "milo");
    const s = !p.played ? "Are you any good? Dunstan’s good but he’s slow. You look fast." : W && p.last === "lost" ? `You’ve still got my ${nm(W)}. I think about it in maths.` : L && p.last === "won" ? `I’ve still got your ${nm(L)}. It’s in the front pocket so I see it first.` : has(g, "Smoking Hills") ? "Is that a real Smoking Hills? Can I hold it? I’ll wash my hands. I’ll wash them twice." : "Again? Say again.";
    return { who: "milo", say: [s], ask: [[p.played ? "Again" : "Let’s find out", (g) => g.play("milo")], ["Whose cards are those?", (g) => g.talk("miloFirst")], ["What’s the best card there is?", (g) => g.talk("miloFav")], ["Not now", null]] };
  },
  miloFirst: () => ({ who: "milo", say: ["My sister’s, at first, while she was at work. She said I’d ruin them. I’ve only ruined two."], ask: [["Something else", (g) => g.talk("milo")], ["Not now", null]] }),
  miloFav: () => ({ who: "milo", say: ["Smoking Hills. I’ve never seen one. Wendell told me what it does and I had to sit down."], ask: [["Something else", (g) => g.talk("milo")], ["Not now", null]] }),
  miloAfter: (g) => { const p = g.npc.milo, first = p.played === 1; return { who: "milo", say: [p.last === "lost" ? "Again. Best of five. Best of however many it takes." : p.last === "won" ? "I’m telling everyone. I’m going to be so loud about it." : "A draw? Who wins a draw?", ...(first ? ["Dunstan was asking about your book, you know. He said, “Is that the one with the empty pocket?” He’s down at the boats."] : [])], end: (g) => { if (first) g.news("Dunstan’s at Wick’s End, back down by the ferry. It’s on your map."); } }; },
  // ---- the boats ----
  dunstan: (g) => {
    const p = g.npc.dunstan, L = lastLost(g, "dunstan"), W = lastWon(g, "dunstan");
    const s = !p.played ? "You’ve a book on you. Sit down, then. Tide’s not for hours." : has(g, "Cloud Sea") ? "You’ve got it. You’ve actually got it. What would you want for it? Don’t answer quick." : W && p.last === "lost" ? `Keep the ${nm(W)}. It’s been wet before.` : L && p.last === "won" ? `Your ${nm(L)}’s dry, if you’re worried. Driest thing on the boat.` : "Back again. The fish said you would be.";
    return { who: "dunstan", say: [s], ask: [[p.played ? "Another?" : "Sit down and play", (g) => g.play("dunstan")], ...(!g.f.tower ? [["Do you know this book?", (g) => g.talk("dunstanBook")]] : []), ["Why are your cards warped?", (g) => g.talk("dunstanFirst")], ["Which one got away?", (g) => g.talk("dunstanFav")], ["Mind the tide", null]] };
  },
  dunstanBook: (g) => ({ who: "dunstan", say: ["I might. I’ll tell you over a game. I don’t talk to people I haven’t played. You learn nothing about them."], ask: [["Then let’s play", (g) => g.play("dunstan")], ["Something else", (g) => g.talk("dunstan")]] }),
  dunstanFirst: () => ({ who: "dunstan", say: ["Fogbound three days off the Teeth, with a deckhand’s book that had been in the bilge. The cards never dried properly. Neither did I."], ask: [["Something else", (g) => g.talk("dunstan")], ["Mind the tide", null]] }),
  dunstanFav: () => ({ who: "dunstan", say: ["Cloud Sea. Never owned one. I’ve been in one. The *Margery* went down in it, and my brother with her. I came home on a hatch cover.", "Poor trade. I’ve been trying to improve on it ever since."], ask: [["Something else", (g) => g.talk("dunstan")], ["Mind the tide", null]] }),
  dunstanAfter: (g) => { const p = g.npc.dunstan, first = p.played === 1; return { who: "dunstan", say: [p.last === "lost" ? "Fair. The sea’s beaten me worse, and I still go out." : p.last === "won" ? "Don’t look so drowned. Nobody died. This time." : "Even. I’ve had marriages end worse.", ...(first ? ["That book. The man who had it sat where you’re sitting. We’d play, and then he’d walk up to the Lantern Tower and count lights.", "Every night, the same count. One more light in the hills than there were houses to put it in. Then one morning he took the ferry, and he hadn’t got the book."] : [])], end: (g) => { if (first) g.news("The Lantern Tower is on your map."); } }; },
  // ---- the tower ----
  stairs: (g) => ({ who: null, say: [g.f.marrow ? "The ninth stair gives, the way it did before. From the top you can still see it, down the lane." : "The ninth stair gives a little. At the top there’s wind, a rail, and the whole Reach laid out in the dark."], ask: [["Count the lights", (g) => g.show("lights")], ["Go back down", null]] }),
  counted: (g) => ({ who: null, img: "img/lights.png", say: ["Wick’s End: a cluster, all where they should be. Crossroads: nine. Wendell’s lamp, by itself. You follow each road along with your finger.", "And one more. Down a lane that isn’t drawn on anything.", "Under your hand, the rail is notched. Someone cut a line for every night they stood here. After the last notch there’s a coin purse, tied on with string, and a scrap of paper: *for the walk.*"], end: (g) => { if (!g.f.marrow) { g.f.marrow = true; g.gold += 15; g.hear("marrow"); g.save(); g.news("You found 15 gold. There’s a new mark on your map."); } } }),
  // ---- Marrow's ----
  marrow: (g) => ({ who: "marrow", say: [g.f.gem ? "Hello again. The clock’s still not running, if that’s what you came about." : g.f.wonBox ? "It’s yours to open. I’ve cleared the counter." : g.npc.vanessa.played ? "The box isn’t going anywhere. Neither is she. I’ve made a second pot." : "You’re the second one tonight. I went eleven years without a second one."], ask: [...(g.f.wonBox && !g.f.gem ? [["Open the box", (g) => g.show("gem")]] : !g.f.gem ? [["What’s in the box?", (g) => g.talk("marrowBox")]] : [["Who was he?", (g) => g.talk("marrowWho")]]), ["How long have you been here?", (g) => g.talk("marrowFirst")], ["Do you ever play?", (g) => g.talk("marrowFav")], ["I’ll look around", null]] }),
  marrowBox: (g) => ({ who: "marrow", say: ["A man left it here to be minded. He said someone would come for it with a book.", "The young lady has a book. You have a book. I only have the one box.", ["vanessa", "I got here first."], ["marrow", "By four minutes. Settle it on the counter. Best of three. I’ll put the kettle on."]], ask: [["Play her for it", (g) => g.play("vanessa")], ["Not yet", null]] }),
  underbox: (g) => g.f.wonBox ? { who: "marrow", say: ["Go on, then. It sticks."], ask: [["Open the box", (g) => g.show("gem")], ["In a minute", null]] } : ({ who: "marrow", say: ["Not until it’s settled whose it is. It’s only cloth and cedar from the outside, if that helps."], ask: [["How do we settle it?", (g) => g.talk("marrowBox")], ["Leave it", null]] }),
  marrowFirst: () => ({ who: "marrow", say: ["Since before the clocks stopped. I couldn’t tell you when, for the obvious reason."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  marrowFav: () => ({ who: "marrow", say: ["I don’t play for cards. I play for stories. You can’t lose a story to somebody. You just both have it."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  marrowWho: () => ({ who: "marrow", say: ["One of two. They used to come in together and argue about who went first. I never got either name. I did ask."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  cat: (g) => ({ who: null, say: [g.f.catted ? "Still asleep. Still on the ledger. One ear is listening." : "It’s asleep across every sale Marrow has ever made. When it stretches, you can read one line: *Bought: nothing. Sold: nothing. Raining.* The date is worn away."], end: (g) => { g.f.catted = true; g.save(); } }),
  vanessa: (g) => {
    const p = g.npc.vanessa, L = lastLost(g, "vanessa"), W = lastWon(g, "vanessa");
    const s = !p.played ? "Mind if I see your book? I won’t take anything. I’ll just write it down." : W && p.last === "lost" ? `${nm(W)}. Page forty, crossed out. I’ve left room to write it back in.` : L && p.last === "won" ? `I’ve got your ${nm(L)} down as “borrowed.” It’s a long word for a short game.` : "I’ve written you down. It’s not obsessive if it’s organised.";
    return { who: "vanessa", say: [s], ask: [[g.f.gem || g.f.wonBox ? "Play again" : "Play her for the box", (g) => g.play("vanessa")], ["Who taught you to play?", (g) => g.talk("vanessaFirst")], ["Which one would you never trade?", (g) => g.talk("vanessaFav")], ...(g.f.gem ? [["What are you looking for?", (g) => g.talk("vanessaHint")]] : []), ["Later", null]] };
  },
  vanessaFirst: () => ({ who: "vanessa", say: ["My gran, in a blackout, by candle. She cheated. I’ve never forgiven her, and I’ve never lost that way twice."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]] }),
  vanessaFav: () => ({ who: "vanessa", say: ["Spring. I won it off her that night. The only thing she left me that wasn’t a debt."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]] }),
  vanessaHint: () => ({ who: "vanessa", say: ["There are people who collect only one element. They’ve got a hall, and dues, and a great many opinions.", "If you get good, they’ll find you. If you get very good, they’ll say they weren’t looking."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]], end: (g) => { g.hear("guilds"); g.save(); } }),
  vanessaAfter: (g) => {
    const p = g.npc.vanessa;
    if (g.f.wonBox && !g.f.gem) return { who: "vanessa", say: ["Write that down. Actually, don’t. I’ll remember.", ["marrow", "That’s settled, then. Come round this side. It sticks."]], ask: [["Open the box", (g) => g.show("gem")]] };
    return { who: "vanessa", say: [p.last === "lost" ? "Write that down. Actually, don’t. I’ll remember." : p.last === "won" ? "Chin up. I only take the ones worth taking." : "Even. I hate even. There’s no column for it.", ...(!g.f.gem ? [["marrow", "She’s not opened it, you know. I think she’d rather somebody made her earn it. Sit down when you’re ready."]] : [])] };
  },
};

// The back page of the book: what you've heard. Cam (Dec 8): "the back last page of th binder can be for side quest
// notes and reminders."
export const HEARD = {
  label: { t: "The sixteenth pocket is empty. The label says: You’ll hear about it.", done: (g) => g.f.gem },
  dunstan: { t: "Dunstan, down at the boats, knows this book.", done: (g) => g.npc.dunstan.played > 0 },
  tower: { t: "From the Lantern Tower there’s one more light in the hills than there are houses.", done: (g) => g.f.marrow },
  marrow: { t: "There’s a shop down a lane that isn’t on the map.", done: (g) => g.f.gem },
  two: { t: "There were two of them. They argued about who went first.", done: () => false },
  guilds: { t: "Some people collect only one element. They have a hall, and they’ll find you.", done: () => false },
};

// Wendell's advice during the first contest. Each shows once.
export function coach(s, x, screen) {
  const W = (key, text, book) => ({ key, text, pic: "img/p-wendell.png", book }); if (s.over) return null;
  const me = s.P[x], placed = me.worlds.flat().filter(Boolean).length, mine = s.phase === "play" && s.toMove === x && !s.drafts.length;
  if (s.phase === "between") return null;
  if (mine && s.turn === 1 && !me.spent) return W("start", "Turn 1, so you’ve one level to spend. Pick a card from your book with one stone under its name, put it down, then lock it in. It goes face down. He can’t see it.");
  if (mine && s.turn === 1 && me.spent) return W("pass", "He’s played, so it’s back to you, and you’ve nothing left to spend. End the turn, and everything turns over.");
  if (mine && s.turn === 2 && !me.spent) return W("world", "See the marks at the foot of your card? You want exactly four in a world. Four the same, or one of each. Not five. Five’s a mess.");
  if (mine && s.turn === 3 && !me.spent) return W("levels", "Three levels now. Three small places, or one big one. Put down as many as you like before you lock in. If you hold some back, you only get another go if he plays after you.");
  if (s.phase === "choose" && s.ask.x === x) return W("choose", "That one does something. The places it can reach are lit. You can always leave it.");
  if (mine && s.turn === 4 && !me.spent) return W("rules", "Some cards do something when they turn over. The small ones have a white bar at the foot; tap one to read it. Fire destroys, water sends things home, earth buries, air moves them about.");
  if (mine && s.turn === 5 && !me.spent) return W("last", "Last turn. Most balanced worlds wins it. And remember, if you lose he picks something you played. If you win, you do.");
  void placed; void screen; return null;
}
