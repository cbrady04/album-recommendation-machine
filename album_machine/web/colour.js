// The colours of the mood map, and mixing between them.

// A 3 by 3 grid: heavy to light across, charged to still down.
const GRID = [
  ["#c62f34", "#f0642f", "#f9b824"],
  ["#6d2c60", "#dc7486", "#e3cf74"],
  ["#1f2a63", "#6480cc", "#7fd0dc"],
].map((row) => row.map(parse));

function parse(hex) {
  return [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
}

export function mix(a, b, amount) {
  return a.map((channel, i) => channel + (b[i] - channel) * amount);
}

/** The colour at a point on the map, as [r, g, b]. x and y run from -1 to 1. */
export function colourAt([x, y]) {
  const across = Math.min(1.9999, Math.max(0, x + 1));
  const down = Math.min(1.9999, Math.max(0, 1 - y));
  const col = Math.floor(across);
  const row = Math.floor(down);
  const top = mix(GRID[row][col], GRID[row][col + 1], across - col);
  const bottom = mix(GRID[row + 1][col], GRID[row + 1][col + 1], across - col);
  return mix(top, bottom, down - row);
}

export function css(rgb) {
  return `rgb(${rgb.map(Math.round).join(" ")})`;
}

function luminance(rgb) {
  const [r, g, b] = rgb.map((c) => (c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export const WHITE = "#ffffff";
export const INK = "#08070d";

/** Whichever of ink or white is easier to read on this colour. */
export function textOn(rgb) {
  const light = luminance(rgb);
  return 1.05 / (light + 0.05) > (light + 0.05) / 0.052 ? WHITE : INK;
}

export function paint(canvas) {
  const context = canvas.getContext("2d");
  const { width, height } = canvas;
  const image = context.createImageData(width, height);
  for (let row = 0; row < height; row++) {
    for (let col = 0; col < width; col++) {
      const rgb = colourAt([(col / (width - 1)) * 2 - 1, 1 - (row / (height - 1)) * 2]);
      image.data.set([...rgb.map(Math.round), 255], (row * width + col) * 4);
    }
  }
  context.putImageData(image, 0, 0);
}
