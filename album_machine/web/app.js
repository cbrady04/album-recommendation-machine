import { colourAt, css, INK, textOn, WHITE } from "./colour.js";
import { drawMap, highlight, showNeedles } from "./map.js";
import { sleeve } from "./sleeve.js";

const $ = (selector) => document.querySelector(selector);
const COMMON_MOODS = 14;

const { albums, moods, genres, decades } = await fetch("api/catalogue").then((reply) => reply.json());
const byNumber = new Map(albums.map((album) => [album.number, album]));
const moodNames = Object.keys(moods).sort();

const state = {
  mode: "feel", // feel, mood, journey, or like
  needle: [0.62, 0.32],
  moods: new Set(["Melancholy", "Warm"]),
  from: "Melancholy",
  to: "Joyful",
  steps: 5,
  liked: null,
  heard: loadHeard(),
  picks: [],
  open: 0, // which pick is shown large
};

// ---------- Remembering what you've heard ----------

function loadHeard() {
  try {
    return new Set(JSON.parse(localStorage.getItem("heard")) ?? []);
  } catch {
    return new Set();
  }
}

function toggleHeard(number) {
  if (!state.heard.delete(number)) state.heard.add(number);
  localStorage.setItem("heard", JSON.stringify([...state.heard]));
  if ($("#hide-heard").checked) refresh();
  else render();
}

// ---------- Asking the machine ----------

function question() {
  const query = new URLSearchParams({ genre: $("#genre").value, decade: $("#decade").value });
  if ($("#hide-heard").checked) query.set("skip", [...state.heard].join());
  switch (state.mode) {
    case "feel":
      query.set("at", state.needle.map((n) => n.toFixed(3)).join());
      return `api/near?${query}`;
    case "mood":
      for (const mood of state.moods) query.append("mood", mood);
      return `api/match?${query}`;
    case "journey":
      query.set("from", moods[state.from].join());
      query.set("to", moods[state.to].join());
      query.set("steps", state.steps);
      return `api/journey?${query}`;
    case "like":
      query.set("album", state.liked);
      return `api/like?${query}`;
  }
}

async function ask(path) {
  const reply = await fetch(path);
  if (!reply.ok) throw new Error(`The machine said ${reply.status}`);
  return reply.json();
}

let latest = 0;
async function refresh() {
  const mine = ++latest;
  try {
    const picks = await ask(question());
    if (mine !== latest) return; // A newer question has been asked since
    state.picks = picks;
    state.open = 0;
    render();
  } catch {
    if (mine === latest) $("#heading").textContent = "The machine isn’t answering. Is it still running?";
  }
}

// ---------- Drawing ----------

function nearestMoods(point, count) {
  const gap = (name) => Math.hypot(moods[name][0] - point[0], moods[name][1] - point[1]);
  return [...moodNames].sort((a, b) => gap(a) - gap(b)).slice(0, count);
}

function heading() {
  if (!state.picks.length) return "Nothing fits all of that. Try loosening the filters.";
  switch (state.mode) {
    case "feel": return `For somewhere around ${nearestMoods(state.needle, 2).join(" and ").toLowerCase()}`;
    case "mood": return state.moods.size ? `For ${[...state.moods].join(" + ").toLowerCase()}` : "The best rated";
    case "journey": return `From ${state.from.toLowerCase()} to ${state.to.toLowerCase()}, in order`;
    case "like": return `If you like ${byNumber.get(state.liked).title}`;
  }
}

function make(tag, properties = {}, ...children) {
  const element = Object.assign(document.createElement(tag), properties);
  element.append(...children);
  return element;
}

function art(album, className) {
  return make("div", { className, innerHTML: sleeve(album) });
}

function renderFeature() {
  const box = $("#feature");
  const pick = state.picks[state.open];
  box.hidden = !pick;
  if (!pick) return box.replaceChildren();
  const album = byNumber.get(pick.number);
  const colour = colourAt(album.place);
  box.style.setProperty("--here", css(colour));
  box.style.setProperty("--on-here", textOn(colour));
  box.style.setProperty("--off-here", textOn(colour) === INK ? WHITE : INK);
  if (Number(box.dataset.number) === album.number && box.dataset.why === pick.why) {
    // Same album as before: don't replay the record sliding out
    box.querySelector(".heard").replaceWith(heardButton(album));
    return;
  }
  Object.assign(box.dataset, { number: album.number, why: pick.why });

  const search = encodeURIComponent(`${album.title} ${album.artist}`);
  box.replaceChildren(
    make("div", { className: "record" }, make("div", { className: "vinyl" }), art(album, "cover")),
    make("div", { className: "about" },
      make("h3", { textContent: album.title }),
      make("p", { className: "by", textContent: album.artist }),
      make("p", { textContent: `${album.year} · ${album.genre}` }),
      make("p", { textContent: pick.why })),
    make("div", { className: "actions" },
      make("a", { href: `https://open.spotify.com/search/${search}`, target: "_blank", rel: "noreferrer", textContent: "Find on Spotify" }),
      make("button", { type: "button", textContent: "More like this", onclick: () => like(album.number) }),
      heardButton(album)),
  );
}

function heardButton(album) {
  const heard = state.heard.has(album.number);
  const button = make("button", {
    type: "button", className: "heard", textContent: heard ? "✓ Heard" : "Heard it",
    onclick: () => {
      toggleHeard(album.number);
      $("#feature .heard")?.focus();
    },
  });
  button.setAttribute("aria-pressed", heard);
  return button;
}

function renderPicks() {
  const inOrder = state.mode === "journey";
  $("#picks").replaceChildren(...state.picks.map((pick, i) => {
    const album = byNumber.get(pick.number);
    const button = make("button", {
      type: "button",
      onclick: () => {
        state.open = i;
        render();
        $("#picks").children[i].firstChild.focus();
      },
    },
      ...(inOrder ? [make("span", { className: "step", textContent: i + 1 })] : []),
      art(album, "thumb"),
      make("span", { className: "names" },
        make("strong", { textContent: album.title }),
        make("span", { textContent: `${album.artist}, ${album.year}` })),
      make("span", { className: "tick", textContent: state.heard.has(album.number) ? "✓ Heard" : "" }));
    if (i === state.open) button.setAttribute("aria-current", "true");
    return make("li", {}, button);
  }));
}

function renderMoodChips() {
  const typed = $("#mood-search").value.trim().toLowerCase();
  const counts = new Map();
  for (const album of albums) for (const mood of album.moods) counts.set(mood, (counts.get(mood) ?? 0) + 1);
  const common = [...counts.keys()].sort((a, b) => counts.get(b) - counts.get(a)).slice(0, COMMON_MOODS);
  const offered = typed ? moodNames.filter((mood) => mood.toLowerCase().startsWith(typed)) : common;
  const shown = [...new Set([...state.moods, ...offered])];
  $("#mood-chips").replaceChildren(...shown.map((mood) => {
    const chip = make("button", {
      type: "button", textContent: mood,
      onclick: () => {
        if (!state.moods.delete(mood)) state.moods.add(mood);
        $("#mood-search").value = "";
        renderMoodChips();
        [...$("#mood-chips").children].find((other) => other.textContent === mood)?.focus();
        refresh();
      },
    });
    chip.setAttribute("aria-pressed", state.moods.has(mood));
    return chip;
  }));
  if (typed && !offered.length) $("#mood-chips").append(make("p", { textContent: "No mood starts with that." }));
}

function renderNeedles() {
  if (state.mode === "feel") {
    showNeedles([{ point: state.needle, label: nearestMoods(state.needle, 1)[0] }]);
  } else if (state.mode === "journey") {
    showNeedles([state.from, state.to].map((mood) => ({ point: moods[mood], label: mood })), true);
  } else {
    showNeedles([]);
  }
}

function render() {
  for (const button of document.querySelectorAll("#modes button")) {
    button.setAttribute("aria-pressed", button.dataset.mode === state.mode);
  }
  for (const controls of document.querySelectorAll(".controls")) {
    controls.hidden = controls.dataset.for !== state.mode;
  }
  $("#journey-from").value = state.from;
  $("#journey-to").value = state.to;
  $("#heard-count").textContent = state.heard.size ? `(${state.heard.size})` : "";
  const text = heading();
  if ($("#heading").textContent !== text) $("#heading").textContent = text;
  renderNeedles();
  renderFeature();
  renderPicks();
  highlight(state.picks.map((pick) => pick.number), state.mode === "journey");
}

// ---------- Responding ----------

function setMode(mode) {
  state.mode = mode;
  render();
  refresh();
}

function like(number) {
  state.liked = number;
  setMode("like");
  $("#panel").scrollTo({ top: 0 });
}

function moveNeedle(point) {
  state.mode = "feel";
  state.needle = point;
  renderNeedles();
  refresh();
}

let dragging = "to";
function pointAt(point, phase) {
  if (state.mode !== "journey") return moveNeedle(point);
  // On a journey, move whichever end is closer, snapping to a mood
  if (phase === "start") {
    const gap = (mood) => Math.hypot(moods[mood][0] - point[0], moods[mood][1] - point[1]);
    dragging = gap(state.from) < gap(state.to) ? "from" : "to";
  }
  const [mood] = nearestMoods(point, 1);
  if (mood === state[dragging]) return;
  state[dragging] = mood;
  refresh();
}

const options = (values, label = (value) => value) => values.map((value) => new Option(label(value), value));
$("#genre").append(...options([...genres].sort()));
$("#decade").append(...options(decades, (decade) => `${decade}s`));
$("#journey-from").append(...options(moodNames));
$("#journey-to").append(...options(moodNames));

$("#modes").addEventListener("click", (event) => event.target.dataset.mode && setMode(event.target.dataset.mode));
for (const id of ["#genre", "#decade", "#hide-heard"]) $(id).addEventListener("change", refresh);
$("#mood-search").addEventListener("input", renderMoodChips);
$("#mood-search").addEventListener("keydown", (event) => {
  if (event.key !== "Enter") return;
  // The chip takes the focus, and would otherwise be pressed again by this same key
  event.preventDefault();
  $("#mood-chips button[aria-pressed=false]")?.click();
  event.target.focus();
});
$("#journey-from").addEventListener("change", (event) => { state.from = event.target.value; refresh(); });
$("#journey-to").addEventListener("change", (event) => { state.to = event.target.value; refresh(); });
$("#journey-steps").addEventListener("change", (event) => {
  state.steps = Math.min(12, Math.max(2, Math.round(event.target.valueAsNumber) || 5));
  event.target.value = state.steps;
  refresh();
});
$("#surprise").addEventListener("click", async () => {
  const query = new URL(question(), location.href).searchParams;
  const [pick] = await ask(`api/surprise?${query}`).catch(() => []);
  if (pick) moveNeedle(byNumber.get(pick.number).place);
  else refresh();
});
$("#map").addEventListener("keydown", (event) => {
  const step = { ArrowLeft: [-0.08, 0], ArrowRight: [0.08, 0], ArrowUp: [0, 0.08], ArrowDown: [0, -0.08] }[event.key];
  if (!step) return;
  event.preventDefault();
  moveNeedle(state.needle.map((value, i) => Math.max(-1, Math.min(1, value + step[i]))));
});

drawMap(albums, pointAt);
renderMoodChips();
refresh();
