// The start of the story: a small corner of the Greywater Reach, four places and five people. Claude's draft, built from
// what's on the World Sketch canvas (the Reach, Relics of the Past, Marrow's Curios, Dunstan, Milo and Vanessa) and from
// Cam's notes: a story that starts small and personal, a hidden gem in an out-of-the-way shop (FEEL-01), collectors who
// want the same card (CORE-01), everyone with something to say (WORLD-07), and a world that remembers (WORLD-08).
// Words stay neutral: nobody here is a villain, and nothing destroyed is mourned.
//
// How people talk (rewritten Dec 25; Cam: "the wording feels off and not natural... add eccentricities depending on npcs
// personality"). Things to keep out, because they make everyone sound like one writer: a punchline on the end of every
// line; saying a thing twice for effect; "X, not Y"; lists of three; wise sayings; answering exactly what was asked.
//   Wendell: kind and impatient. Short. Always in the middle of something else, and gives orders that are really favours.
//   Milo: twelve. Runs on, asks and doesn't wait, makes excuses, tells you things that aren't the point.
//   Dunstan: slow. Loses his place, puts in the wrong detail, apologises.
//   Marrow: hard of hearing, very polite, always making tea, never quite on the subject.
//   Vanessa: exact. Times, page numbers, questions. Doesn't notice when she's being odd.
import { list, byName, card } from "./cards.js";

export const PLACES = {
  relics: { n: "Relics of the Past", kind: "Card shop, on the wet side of the lane", img: "img/relics.png", w: 360, h: 220, at: [23, 33.8], text: "Green wallpaper, one good lamp, and a smell of pipe smoke and old cardboard." },
  docks: { n: "Wick’s End", kind: "Fishing village, boats in", img: "img/docks.png", w: 360, h: 200, at: [17.6, 44], text: "The tide’s out and the gulls are fighting over something. Somebody’s turned a crate over to use as a table." },
  tower: { n: "The Lantern Tower", kind: "Old lighthouse on the headland", img: "img/tower.png", w: 360, h: 200, at: [17.6, 12], text: "Nobody looks after the light any more. Nobody’s bothered to lock the door either." },
  marrow: { n: "Marrow’s Curios", kind: "Down a lane that isn’t on the map", img: "img/marrow.png", w: 360, h: 200, at: [52, 60], text: "It’s about the size of a cupboard. There are a lot of clocks and they all say something different. The cat’s asleep on the ledger." },
};
// Where to tap in each picture, in percent.
export const SPOTS = {
  relics: [{ k: "wendell", x: 69, y: 42, l: "Wendell" }, { k: "milo", x: 12.3, y: 71, l: "Milo" }, { k: "case", x: 40, y: 37, l: "The case" }, { k: "box", x: 8.5, y: 58, l: "The loose box", if: (g) => g.owned() < 15 }],
  docks: [{ k: "dunstan", x: 45, y: 80, l: "Dunstan" }],
  tower: [{ k: "stairs", x: 65, y: 52, l: "The stairs" }],
  marrow: [{ k: "marrow", x: 39, y: 48, l: "Old Marrow" }, { k: "vanessa", x: 87, y: 62, l: "Vanessa" }, { k: "cat", x: 58.5, y: 62, l: "The cat" }, { k: "underbox", x: 31, y: 79, l: "The box", if: (g) => !g.f.gem }],
};

export const PEOPLE = {
  wendell: { n: "Wendell Hollis", tag: "Runs the shop, and would like to finish his tea.", pic: "img/p-wendell.png" },
  marrow: { n: "Old Marrow", tag: "Runs the curio shop. Speak up on his left side.", pic: "img/p-marrow.png" },
  milo: { n: "Milo Finch", tag: "Twelve. Comes in every night after his paper round.", pic: "img/p-milo.png", best: 1, style: { love: "fire", eager: true, noise: 16, thrift: 0.1, slip: 0.33 }, want: ["Smoking Hills", "Volcano", "Lava Flow"],
    binder: list("Dune, Barrens, Ashfield, Lava Flow, Lava Field, Fumarole, Flint, Steam Vent, Scrubland, Cinder Cone, Volcano, Lava Lake, Savanna, Hill, Ridge") },
  dunstan: { n: "Dunstan Rook", tag: "Has a boat at Wick’s End, and a bad knee.", pic: "img/p-dunstan.png", best: 3, style: { love: "water", noise: 7, thrift: 1.5, slip: 0.05 }, want: ["Cloud Sea", "Lagoon", "Tide Pool"],
    binder: list("Glacier, Snowfield, Shoal, Tide Pool, Ice Floe, Spire, Ridge, Ledge, Eyrie, Bluff, Sea Stack, Cloud Forest, Waterfall, Deep Lake, Twin Peaks, Misty Fjord, Patience") },
  vanessa: { n: "Vanessa Marlowe", tag: "Collects cards, and writes everything down.", pic: "img/p-vanessa.png", best: 3, style: { noise: 9, thrift: 0.5, early: 4, slip: 0.36 }, want: ["Hidden Valley", "Spring", "Ice Sheet"],
    binder: list("Spring, Snowfield, Ice Sheet, Meadow, Grove, Barrens, Lava Field, Ridge, Eyrie, Canyon, Delta, Rainforest, Geyser Basin, Mountain Range, Eavesdrop, Raise") },
};

const nm = (no) => card(no).n;
const lastLost = (g, k) => g.npc[k].got.at(-1), lastWon = (g, k) => g.npc[k].gave.at(-1);
const has = (g, name) => g.col.some((c) => c === byName(name));

// A line is a string, or [who, string]. A choice is [label, what happens], where what happens is a function of the game.
// Each function below returns { say: [...], ask: [...] }.
export const TALK = {
  // ---- Relics ----
  arrive: (g) => ({ who: "wendell", say: ["It sticks, that door. You have to lean on it. Well, you worked that out.", "Not on that rug! The other one, by the stove. That one’s had worse.", "Right. What’s your name?"], name: true }),
  book: (g) => ({ who: "wendell", say: [`${g.name}. Well, sit down, ${g.name}, there’s no ferry till morning. I’ve got something for you. Where did I… oh, it’s under the tea tin.`,
    "A man left this with me, it must be forty years ago. He said give it to somebody who comes in out of the rain and doesn’t ask what anything costs. They all ask. You haven’t yet, so quick, have it before you do.",
    "It’s only a card book. There’s fifteen in there, I think, and a gap. Well, open it."],
    ask: [["Open the book", (g) => g.show("label")]] }),
  book2: (g) => ({ who: "wendell", say: ["Never mind the crumbs. I’ve been eating my lunch off that for years.", "That’s Milo over there. He’s here every night and he’s had me playing since four o’clock. Give him a round, would you? I’d like to drink this while it’s hot."], end: (g) => { g.f.met = true; g.save(); } }),
  wendell: (g) => {
    const s = !g.npc.milo.played ? "Milo’s waiting for you. He’ll start kicking the table in a minute, so go on." : g.f.gem ? "Let me see it. Oh, that’s filled out nicely. Don’t bend it back like that. You’ll crack the spine. Here, give it to me. No, all right, you do it." : g.f.marrow ? "What shop? There’s no shop down there, I’ve lived here all my life. Is there? What’s he charging?" : g.f.tower ? "The tower, in this? You’ll be soaked. There’s a coat on the hook, it’s nobody’s. And watch the ninth stair." : "The man with the book? I sold him tobacco twice, I don’t know. Ask Dunstan. Down at the boats, and go now, he nods off.";
    return { who: "wendell", say: [s], ask: [["Was it always your shop?", (g) => g.talk("wendellFirst")], ["Is there one you’re after?", (g) => g.talk("wendellFav")], ["What’s in the case?", (g) => g.shop()], ...(g.owned() < 15 ? [["I’ve run short of cards", (g) => g.looseBox()]] : []), ["Goodnight, Wendell", null]] };
  },
  wendellFirst: () => ({ who: "wendell", say: ["It was my dad’s. We had the upstairs as well, till he bet it on a game. I pay rent on my own bedroom. What else?"], ask: [["Something else", (g) => g.talk("wendell")], ["Goodnight, Wendell", null]] }),
  wendellFav: () => ({ who: "wendell", say: ["Just one? There’s a list. It’s here somewhere. No, that’s the coal man."], ask: [["How long is the list?", (g) => g.talk("wendellList")], ["Something else", (g) => g.talk("wendell")]] }),
  wendellList: () => ({ who: "wendell", say: ["Too long. I cross one off and somebody comes in and tells me about another. Are you buying anything?"], ask: [["Something else", (g) => g.talk("wendell")], ["Goodnight, Wendell", null]] }),
  milo: (g) => {
    const p = g.npc.milo, L = lastLost(g, "milo"), W = lastWon(g, "milo");
    const s = !p.played ? "Are you any good? Dunstan’s good but he takes ages, I did a whole drawing once while he was thinking. Are we playing or not?" : W && p.last === "lost" ? `You’ve got my ${nm(W)}. I’m not bothered. Are you using it though? Is it in your book right now?` : L && p.last === "won" ? `I showed my sister your ${nm(L)} and she said so what. She doesn’t get it. It’s really good, I’d want it back if I was you.` : has(g, "Smoking Hills") ? "Wait, is that Smoking Hills? Is it real? Can I hold it? I haven’t been eating. I had a biscuit." : "Do you want to play? I’ve got to be home by half past. Quarter to, if we’re quick.";
    return { who: "milo", say: [s], ask: [["Let’s play", (g) => g.play("milo")], ["Whose cards are those?", (g) => g.talk("miloFirst")], ["What’s the best card there is?", (g) => g.talk("miloFav")], ["Not now", null]] };
  },
  miloFirst: () => ({ who: "milo", say: ["My sister’s. She’s got a job now so she doesn’t need them. And she said I could. Well, she said she didn’t care, and that’s the same. Do you want to see the Volcano?"], ask: [["Something else", (g) => g.talk("milo")], ["Not now", null]] }),
  miloFav: () => ({ who: "milo", say: ["Smoking Hills, easy. I’ve never seen one but Wendell has, and he told me what it does, and I told everyone at school and they said I made it up. You can ask him."], ask: [["Something else", (g) => g.talk("milo")], ["Not now", null]] }),
  miloAfter: (g) => { const p = g.npc.milo, first = p.played === 1; return { who: "milo", say: [p.last === "lost" ? "No, wait, I put the wrong one down. I did! I was going to do the other one. Can we go again?" : p.last === "won" ? "Yes! Wendell! Wendell, did you see that? He wasn’t even looking. Can you tell him? He won’t believe me." : "So who won? Nobody? That’s rubbish.", ...(first ? ["Oh, you should show Dunstan that book. He’s always going on about one like that, with a gap at the back. He tells it really slowly. He’s down at the boats."] : [])], end: (g) => { if (first) g.news("Dunstan’s at Wick’s End, back down by the ferry. It’s on your map."); } }; },
  // ---- the boats ----
  dunstan: (g) => {
    const p = g.npc.dunstan, L = lastLost(g, "dunstan"), W = lastWon(g, "dunstan");
    const s = !p.played ? "Evening. Mind the rope there. That book of yours, is that… well, sit down first. I’ll have to find my glasses." : has(g, "Cloud Sea") ? "That’s never Cloud Sea. Let me look at it a minute. I don’t suppose you’d… no. I wouldn’t either." : W && p.last === "lost" ? `How’s the ${nm(W)}? Don’t keep it by the fire, it’ll curl. It was like that when I got it, mostly.` : L && p.last === "won" ? `I’ve got your ${nm(L)} up in the wheelhouse. There’s a bit of tea on it now. Sorry about that.` : "Oh, it’s you. I was thinking about my knee. Sit down, sit down.";
    return { who: "dunstan", say: [s], ask: [[p.played ? "Another?" : "Sit down and play", (g) => g.play("dunstan")], ...(!g.f.tower ? [["Do you know this book?", (g) => g.talk("dunstanBook")]] : []), ["Why are your cards warped?", (g) => g.talk("dunstanFirst")], ["Which one got away?", (g) => g.talk("dunstanFav")], ["See you, Dunstan", null]] };
  },
  dunstanBook: (g) => ({ who: "dunstan", say: ["I might do. Give me a game while I think about it. I’m not being difficult, it just takes me that long."], ask: [["Then let’s play", (g) => g.play("dunstan")], ["Something else", (g) => g.talk("dunstan")]] }),
  dunstanFirst: () => ({ who: "dunstan", say: ["They got wet. We were stuck in fog off the Teeth, three days, might have been four, and the lad had left his book down in the bilge. I felt bad for him, so I bought them. I did try drying them on the stove."], ask: [["Something else", (g) => g.talk("dunstan")], ["See you, Dunstan", null]] }),
  dunstanFav: () => ({ who: "dunstan", say: ["Cloud Sea. I’ve been in one, you know, a real one. We lost the *Margery* in it. My brother was… he was down below. I came home on a hatch cover.", "So I’d like to have the card. You’d think I wouldn’t want to look at it."], ask: [["Something else", (g) => g.talk("dunstan")], ["See you, Dunstan", null]] }),
  dunstanAfter: (g) => { const p = g.npc.dunstan, first = p.played === 1; return { who: "dunstan", say: [p.last === "lost" ? "Oh, that’s good. I didn’t see that coming at all. Show me again how you did that last bit?" : p.last === "won" ? "I thought you had me on that last turn. I think you did have me, and you didn’t do it. Sorry." : "Is that level? We’ll have to do it again, then. Not tonight, I’ve gone stiff.", ...(first ? ["What was I… the book. Yes. The fellow who had it used to sit there, where you are. We’d have a game, and then off he’d go up to the Lantern Tower to count the lights.", "He always got one more than there are houses. I told him he was counting the pub twice. He wasn’t, though, I went up and tried it. Then he caught the ferry one morning without his book, and I never thought to ask."] : [])], end: (g) => { if (first) g.news("The Lantern Tower is on your map."); } }; },
  // ---- the tower ----
  stairs: (g) => ({ who: null, say: [g.f.marrow ? "The ninth stair gives, same as last time. You can still see it from the top, down that lane." : "The ninth stair gives a little under you. It’s mostly wind at the top, but you can see the whole Reach from here."], ask: [["Count the lights", (g) => g.show("lights")], ["Go back down", null]] }),
  counted: (g) => ({ who: null, img: "img/lights.png", say: ["Wick’s End is easy, the lights are all in a bunch. There are nine at the crossroads. There’s Wendell’s lamp. You follow each road with your finger so you don’t lose count.", "Then there’s one left over, down a lane that isn’t on your map.", "The rail’s covered in little notches, the kind you’d cut to keep count of something. There’s a coin purse tied on past the last one, with a bit of paper in it: *for the walk.*"], end: (g) => { if (!g.f.marrow) { g.f.marrow = true; g.gold += 15; g.hear("marrow"); g.save(); g.news("You found 15 gold. There’s a new mark on your map."); } } }),
  // ---- Marrow's ----
  marrow: (g) => ({ who: "marrow", say: [g.f.gem ? "Hello, hello. Is it about the clock? It isn’t ready. I don’t think it’s going to be, I’ve lost the middle of it." : g.f.wonBox ? "Well, open it, dear, it’s yours. I’ve cleared you a space on the counter." : g.npc.vanessa.played ? "She’s still here, look. I’ve made more tea. Sit anywhere you can find." : "Oh! There’s two of you. I’ve only the one good cup. Would you mind a jar?"], ask: [...(g.f.wonBox && !g.f.gem ? [["Open the box", (g) => g.show("gem")]] : !g.f.gem ? [["What’s in the box?", (g) => g.talk("marrowBox")]] : [["Whose was it?", (g) => g.talk("marrowWho")]]), ["How long have you been here?", (g) => g.talk("marrowFirst")], ["Do you ever play?", (g) => g.talk("marrowFav")], ["I’ll look around", null]] }),
  marrowBox: (g) => ({ who: "marrow", say: ["Which clocks, dear? Oh, the box. That was somebody’s grandmother’s. The family were clearing the house, and they stood just there, arguing about who had to have it, and then they all went home and nobody had.", "It’s been under there since the cat was a kitten. I’d like it to go to somebody who plays. But there’s two of you, and I can’t very well saw it in half.", ["vanessa", "I came in at ten past. You came in at fourteen minutes past."], ["marrow", "Well, you’d better play for it, then. Best of three, up here on the counter. Did anybody say yes to tea?"]], ask: [["Play her for it", (g) => g.play("vanessa")], ["Not yet", null]] }),
  underbox: (g) => g.f.wonBox ? { who: "marrow", say: ["Go on, dear. The lid sticks, so you’ll have to give it a thump."], ask: [["Open the box", (g) => g.show("gem")], ["In a minute", null]] } : ({ who: "marrow", say: ["Ah, leave that for now, dear. You two haven’t sorted out who’s having it. Was it milk?"], ask: [["How do we sort it out?", (g) => g.talk("marrowBox")], ["Leave it", null]] }),
  marrowFirst: () => ({ who: "marrow", say: ["Oh, a long while now. It’ll be written in the ledger, but the cat’s on it, and I don’t like to move her."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  marrowFav: () => ({ who: "marrow", say: ["Not now, dear. I used to, but I kept giving people their cards back. I like hearing about it, though. You can tell me how yours goes."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  marrowWho: () => ({ who: "marrow", say: ["Mrs. Alder, from up the valley. She came in every Sunday for a game and she was dreadful at it, really dreadful. She had a lovely time. None of the children wanted to learn."], ask: [["Something else", (g) => g.talk("marrow")], ["I’ll look around", null]] }),
  cat: (g) => ({ who: null, say: [g.f.catted ? "She’s still asleep. One ear turns round when you get close." : "She’s asleep on the shop ledger and she isn’t going to move. You can read one line past her elbow: *Nobody in today. Rain.*"], end: (g) => { g.f.catted = true; g.save(); } }),
  vanessa: (g) => {
    const p = g.npc.vanessa, L = lastLost(g, "vanessa"), W = lastWon(g, "vanessa");
    const s = !p.played ? "Can I see your book? I don’t need to touch it. You turn the pages and I’ll say when." : W && p.last === "lost" ? `You still have my ${nm(W)}. It’s on page forty with your name next to it. I’ve left the next line blank for when I win it back.` : L && p.last === "won" ? `Your ${nm(L)}’s fine. It’s on page twelve, in its own sleeve. One corner was already bent when I got it.` : "Have you changed anything in your book since last time? You don’t have to tell me. It’s quicker if you do.";
    return { who: "vanessa", say: [s], ask: [[g.f.gem || g.f.wonBox ? "Play again" : "Play her for the box", (g) => g.play("vanessa")], ["Who taught you to play?", (g) => g.talk("vanessaFirst")], ["Which one would you never trade?", (g) => g.talk("vanessaFav")], ...(g.f.gem ? [["Who else collects?", (g) => g.talk("vanessaHint")]] : []), ["Later", null]] };
  },
  vanessaFirst: () => ({ who: "vanessa", say: ["My gran. The lights went out for a week and there was nothing else to do. She cheated. She’d tell you she was cheating, and you still couldn’t see how."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]] }),
  vanessaFav: () => ({ who: "vanessa", say: ["Spring. I won it from my gran when I was eight. I’m fairly sure she let me. I’ve been back through the game and there’s no other explanation."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]] }),
  vanessaHint: () => ({ who: "vanessa", say: ["There are people who only collect one element. They’ve got their own building. I wrote to them once, and they sent my letter back with the spelling corrected.", "They come and find you if you’re good enough. They haven’t come to find me. I did ask why, in the letter."], ask: [["Something else", (g) => g.talk("vanessa")], ["Later", null]], end: (g) => { g.hear("guilds"); g.save(); } }),
  vanessaAfter: (g) => {
    const p = g.npc.vanessa;
    if (g.f.wonBox && !g.f.gem) return { who: "vanessa", say: ["Right. No, that’s fine, you won it. Can I stay while you open it? I’d like to write down what it is.", ["marrow", "There, all sorted. Come round this side, dear, and mind the jars."]], ask: [["Open the box", (g) => g.show("gem")]] };
    return { who: "vanessa", say: [p.last === "lost" ? "What was the third card you played in the first round? I looked down for a second and I missed it." : p.last === "won" ? "Thank you. That took twenty-two minutes. I’d guessed fifteen." : "A draw. I haven’t got a column for that. I’ll have to rule one.", ...(!g.f.gem ? [["marrow", "She hasn’t peeked, you know. I went out the back for ten minutes to see if she would. Have another go when you’re ready, dear."]] : [])] };
  },
};

// The back page of the book: what you've heard. Cam (Dec 8): "the back last page of th binder can be for side quest
// notes and reminders."
export const HEARD = {
  dunstan: { t: "Dunstan, down at the boats, might know this book.", done: (g) => g.npc.dunstan.played > 0 },
  tower: { t: "The man who had this book used to count the lights from the Lantern Tower. He always got one too many.", done: (g) => g.f.marrow },
  marrow: { t: "There’s a shop down a lane that isn’t on the map.", done: (g) => g.f.gem },
  guilds: { t: "Some people only collect one element. They’ve got their own building.", done: () => false },
};

// Wendell's advice during the first contest. Each shows once.
export function coach(s, x, screen) {
  const W = (key, text, book) => ({ key, text, pic: "img/p-wendell.png", book }); if (s.over) return null;
  const me = s.P[x], placed = me.worlds.flat().filter(Boolean).length, mine = s.phase === "play" && s.toMove === x && !s.drafts.length;
  if (s.phase === "between") return null;
  if (mine && s.turn === 1 && !me.spent) return W("start", "You get one level on the first turn, so find a card with one mark under its name and put it down. Then lock it in. It goes face down, he can’t see it.");
  if (mine && s.turn === 1 && me.spent) return W("pass", "He’s had his go, and you’ve nothing left to spend. So end the turn, and they all flip over.");
  if (mine && s.turn === 2 && !me.spent) return W("world", "Look at the symbols along the bottom of your card. A world wants exactly four of them, all the same or one of each. Five’s too many, people always try five.");
  if (mine && s.turn === 3 && !me.spent) return W("levels", "You’ve got three levels now. That’s three small places or one big one, and you can put down as many as you can pay for. Hold some back if you like, but you only get another go if he plays something after you.");
  if (s.phase === "choose" && s.ask.x === x) return W("choose", "That one does something. Pick one of the places that’s lit up. Or don’t, you’re allowed to leave it.");
  if (mine && s.turn === 4 && !me.spent) return W("rules", "See the white bar on some of them? That means there’s a rule on the card, so tap it and read it. Mostly, fire destroys, water sends a card back to its owner’s book, earth buries and air moves things. You’ll get used to it.");
  if (mine && s.turn === 5 && !me.spent) return W("last", "Last turn. Most balanced worlds wins. If that’s you, you keep one of the cards he played. If it’s him, he keeps one of yours. So have a think, but don’t take all night.");
  void placed; void screen; return null;
}
