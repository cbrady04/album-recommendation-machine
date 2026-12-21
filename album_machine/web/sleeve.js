// Made-up sleeve art. The colours come from where the album sits on the mood map
// and the shapes from how charged it is: jagged at the top, drifting at the bottom.

import { colourAt, css, mix } from "./colour.js";

const INK = [24, 22, 36];
const PAPER = [247, 243, 234];

/** Random numbers that are always the same for the same seed. */
function randomFrom(seed) {
  let state = seed * 2654435761;
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const times = (count, make) => Array.from({ length: count }, (_, i) => make(i)).join("");

const CHARGED = [
  function shards(random, [a, b]) {
    return times(6, (i) => {
      const x = i * 18 - 6;
      return `<path d="M${x} 100 L${x + 8 + random() * 26} ${random() * 50} L${x + 24} 100Z" fill="${i % 2 ? a : b}"/>`;
    });
  },
  function burst(random, [a, b]) {
    const x = 25 + random() * 50, y = 30 + random() * 45;
    const rays = times(12, (i) => {
      const from = (i / 12) * Math.PI * 2, to = from + 0.26;
      const end = (angle) => `${x + Math.cos(angle) * 150} ${y + Math.sin(angle) * 150}`;
      return `<path d="M${x} ${y} L${end(from)} L${end(to)}Z" fill="${a}"/>`;
    });
    return `${rays}<circle cx="${x}" cy="${y}" r="15" fill="${b}"/>`;
  },
  function slashes(random, [a, b]) {
    const lean = random() < 0.5 ? 40 : -40;
    return times(5, (i) => {
      const x = i * 26 - 12, width = 6 + random() * 12;
      return `<path d="M${x} 100 l${lean} -100 h${width} l${-lean} 100Z" fill="${i % 3 ? a : b}"/>`;
    });
  },
];

const BETWEEN = [
  function tiles(random, [a, b]) {
    return times(16, (i) => {
      const x = (i % 4) * 25, y = Math.floor(i / 4) * 25, turn = Math.floor(random() * 4) * 90;
      return `<path d="M0 0H25A25 25 0 0 1 0 25Z" fill="${random() < 0.5 ? a : b}" transform="translate(${x} ${y}) rotate(${turn} 12.5 12.5)"/>`;
    });
  },
  function steps(random, [a, b]) {
    return times(5, (i) => `<rect x="${i * 20}" y="${15 + random() * 65}" width="20" height="100" fill="${i % 2 ? a : b}"/>`);
  },
  function halves(random, [a, b]) {
    const y = 40 + random() * 20;
    return `<path d="M12 ${y}a38 38 0 0 1 76 0Z" fill="${a}"/><path d="M24 ${y + 6}a34 34 0 0 0 68 0Z" fill="${b}"/>`;
  },
];

const STILL = [
  function ripples(random, [a, b]) {
    const x = 20 + random() * 60, y = 25 + random() * 50;
    return times(6, (i) => `<circle cx="${x}" cy="${y}" r="${78 - i * 14}" fill="none" stroke="${i % 2 ? a : b}" stroke-width="6"/>`);
  },
  function horizon(random, [a, b]) {
    const x = 25 + random() * 50;
    return `<circle cx="${x}" cy="50" r="24" fill="${a}"/>${times(5, (i) => `<rect y="${54 + i * 9}" width="100" height="${3 + i * 1.2}" fill="${b}"/>`)}`;
  },
  function waves(random, [a, b]) {
    const lift = 8 + random() * 14;
    return times(5, (i) => {
      const y = 25 + i * 16;
      return `<path d="M0 ${y} C30 ${y - lift} 40 ${y + lift} 60 ${y} S90 ${y - lift} 100 ${y} V100 H0Z" fill="${i % 2 ? a : b}" opacity="${0.55 + i * 0.1}"/>`;
    });
  },
];

export function sleeve(album) {
  const random = randomFrom(album.number);
  const [x, y] = album.place;
  const here = colourAt([x, y]);
  const opposite = colourAt([-x, -y]);
  const looks = [
    [INK, here, PAPER],
    [PAPER, here, INK],
    [mix(here, INK, 0.55), opposite, PAPER],
    [mix(here, PAPER, 0.6), mix(here, INK, 0.5), opposite],
  ];
  const [ground, ...shapes] = looks[Math.floor(random() * looks.length)].map(css);
  const family = y > 0.3 ? CHARGED : y > -0.3 ? BETWEEN : STILL;
  const draw = family[Math.floor(random() * family.length)];
  return `<svg viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="${ground}"/>${draw(random, shapes)}</svg>`;
}
