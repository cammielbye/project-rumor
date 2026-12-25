// How to read a card, and what you're trying to do with it, in five taps (Cam, Dec 25: "a bit more step by step detail.
// Like an explanation of what the things on a card face represent. It should be as succinct at possible and lean into the
// elegant design philosophy"). One real card teaches the face, one part lit at a time. Nothing is said twice.
import { byName } from "./cards.js";
import { face, back, disc } from "./face.js";
const f = (n, mini) => face(byName(n), mini), mini = (n) => `<div class="m">${f(n, true)}</div>`, EL = ["water", "earth", "fire", "air"];
const world = (names, note) => `<figure><div class="w">${names.map((n) => (n ? mini(n) : "<i></i>")).join("")}</div><figcaption>${note}</figcaption></figure>`;
export const STEPS = [
  { h: "Symbols", show: `<div class="one lit-pips">${f("Volcano")}</div>`, p: `What a place is made of.<span class="els">${EL.map((e) => `<span>${disc(e)}${e}</span>`).join("")}</span>` },
  { h: "Level", show: `<div class="one lit-stones">${f("Volcano")}</div>`, p: "What it costs. You get one level to spend on turn 1, two on turn 2, up to five. No marks means it’s free." },
  { h: "Rule", show: `<div class="one lit-tx">${f("Volcano")}</div>`, p: "What it does once it’s face up. Words in italics are only a rumor." },
  { h: "Worlds", show: `<div class="two">${world(["Glacier", "Hill", "Dune", "Spire"], "One of each")}${world(["Plateau", "Hill", "Stone Field", null], "Four the same")}</div>`, p: "Exactly four symbols make a world, and a world is worth a point. Five is worth nothing." },
  { h: "Turns", show: `<div class="two turn"><div class="m">${back()}</div><div class="m">${back()}</div>${mini("Volcano")}</div>`, p: "Put cards down, then lock them in. When you’ve both finished, they turn over. Most points after turn 5 wins, and the winner keeps a card the other one played." },
];
export const stepHTML = (i, last) => { const s = STEPS[i], end = i === STEPS.length - 1; return `<div class="learn"><div class="stage">${s.show}</div><h2>${s.h}</h2><p>${s.p}</p><div class="dots" aria-label="${i + 1} of ${STEPS.length}">${STEPS.map((_, k) => `<i class="${k === i ? "on" : ""}"></i>`).join("")}</div><div class="btns">${i ? '<button data-m="prev">Back</button>' : '<button data-m="done">Skip</button>'}${end && last === "Close" ? '<button data-m="full">Full rules</button>' : ""}<button data-m="${end ? "done" : "next"}" class="go">${end ? last : "Next"}</button></div></div>`; };
