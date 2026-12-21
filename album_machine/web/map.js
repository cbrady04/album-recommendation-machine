// The mood map: a colour field with every album on it, and needles to put on it.

import { paint } from "./colour.js";
import { sleeve } from "./sleeve.js";

const map = document.querySelector("#map");
const plot = document.querySelector("#plot");
const route = document.querySelector("#route polyline");

const across = (x) => ((x + 1) / 2) * 100;
const down = (y) => ((1 - y) / 2) * 100;
const clamp = (value) => Math.max(-1, Math.min(1, value));

const sleeves = new Map();

function put(element, [x, y]) {
  element.style.left = `${across(x)}%`;
  element.style.top = `${down(y)}%`;
}

/** Draw the albums. onMove(point) is called whenever someone points somewhere. */
export function drawMap(albums, onMove) {
  paint(document.querySelector("#field"));
  for (const album of albums) {
    const dot = document.createElement("div");
    dot.className = "dot";
    dot.title = `${album.title} — ${album.artist}`;
    dot.innerHTML = sleeve(album);
    put(dot, album.place);
    plot.append(dot);
    sleeves.set(album.number, dot);
  }

  const point = (event) => {
    const box = plot.getBoundingClientRect();
    return [
      clamp(((event.clientX - box.left) / box.width) * 2 - 1),
      clamp(1 - ((event.clientY - box.top) / box.height) * 2),
    ];
  };
  map.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    map.setPointerCapture(event.pointerId);
    onMove(point(event), "start");
  });
  map.addEventListener("pointermove", (event) => {
    if (map.hasPointerCapture(event.pointerId)) onMove(point(event), "drag");
  });
}

/**
 * Show needles as [{ point, label }], replacing the ones that were there.
 * With labelsOnly, leave out the rings so they don't cover the albums underneath.
 */
export function showNeedles(needles, labelsOnly = false) {
  plot.querySelectorAll(".needle").forEach((old, i) => i >= needles.length && old.remove());
  needles.forEach(({ point, label }, i) => {
    let needle = plot.querySelectorAll(".needle")[i];
    if (!needle) {
      needle = document.createElement("div");
      needle.className = "needle";
      needle.append(document.createElement("span"));
      plot.append(needle);
    }
    put(needle, point);
    needle.firstChild.textContent = label;
    needle.classList.toggle("label-only", labelsOnly);
    needle.classList.toggle("flip-x", point[0] > 0.55);
    needle.classList.toggle("flip-y", point[1] < -0.8);
  });
}

/** Bring some albums forward. With numbered on, join them up in order too. */
export function highlight(numbers, numbered) {
  for (const [number, dot] of sleeves) {
    const place = numbers.indexOf(number);
    dot.classList.toggle("picked", place >= 0);
    dot.classList.toggle("first", place === 0 && !numbered);
    if (place >= 0 && numbered) dot.dataset.step = place + 1;
    else delete dot.dataset.step;
  }
  route.setAttribute("points", numbered
    ? numbers.map((n) => [sleeves.get(n).style.left, sleeves.get(n).style.top].map(parseFloat).join()).join(" ")
    : "");
}
