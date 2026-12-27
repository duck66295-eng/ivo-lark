// The blue block. It reshapes itself through real formats, and the headline is refitted on every frame:
// lines are broken to suit the shape, then each line's width axis is stretched until it fills the block.
const frame = document.getElementById("frame");
const stage = document.getElementById("stage");
const label = document.getElementById("format");
const toggle = document.getElementById("toggle");
const grip = document.getElementById("grip");
const words = frame.querySelector(".words");
const print = frame.querySelector(".print");

const BREAKS = [["Hard to miss."], ["Hard to", "miss."], ["Hard", "to", "miss."]];
const STOPS = [62, 80, 100, 125];
const CAP = 0.72;      // height of a capital, in ems
const LEAD = 0.13;     // gap between lines, in ems
const TRACK = -0.035;
const EDGE = 0.05;     // blank space beside the outer letters, in ems

const FORMATS = [
  { name: "This window", fill: true },
  { name: "Phone", size: "390 × 844 px", ratio: 390 / 844, scale: 1 },
  { name: "Billboard", size: "6 × 3 m", ratio: 2, scale: 1 },
  { name: "Business card", size: "85 × 55 mm", ratio: 85 / 55, scale: 0.62 },
  { name: "Web banner", size: "970 × 250 px", ratio: 970 / 250, scale: 1 },
  { name: "Poster", size: "420 × 594 mm", ratio: 420 / 594, scale: 1 },
  { name: "Social post", size: "1080 × 1080 px", ratio: 1, scale: 0.9 },
];

let widths = null;
function measure() {
  const probe = document.createElement("span");
  probe.style.cssText = `position:absolute;visibility:hidden;white-space:nowrap;font-size:100px;letter-spacing:${TRACK}em;word-spacing:.07em`;
  words.append(probe);
  widths = new Map();
  for (const text of new Set(BREAKS.flat())) {
    probe.textContent = text;
    widths.set(text, STOPS.map((s) => { probe.style.fontStretch = `${s}%`; return probe.getBoundingClientRect().width / 100 - TRACK - EDGE; }));
  }
  probe.remove();
}

function stretchFor(text, target) {
  const w = widths.get(text);
  if (target <= w[0]) return STOPS[0];
  for (let i = 1; i < w.length; i++) {
    if (target <= w[i]) return STOPS[i - 1] + (STOPS[i] - STOPS[i - 1]) * (target - w[i - 1]) / (w[i] - w[i - 1]);
  }
  return STOPS.at(-1);
}

function widthAt(text, stretch) {
  const w = widths.get(text);
  const i = Math.max(1, STOPS.findIndex((s) => stretch <= s));
  return w[i - 1] + (w[i] - w[i - 1]) * (stretch - STOPS[i - 1]) / (STOPS[i] - STOPS[i - 1]);
}

let drawn = -1;
function fit(W, H) {
  frame.style.width = `${W}px`;
  frame.style.height = `${H}px`;
  const pad = Math.max(10, Math.min(36, Math.min(W, H) * 0.075));
  const w = W - pad * 2, h = H - pad * 2;
  let best = null;
  BREAKS.forEach((lines, index) => {
    const tall = CAP * lines.length + LEAD * (lines.length - 1);
    const size = Math.min(h / tall, ...lines.map((t) => w / widths.get(t)[0]));
    const stretch = lines.map((t) => stretchFor(t, w / size));
    // a little loyalty to the current line breaks stops them flickering mid-move
    const filled = lines.reduce((sum, t, i) => sum + size * CAP * Math.min(w, size * widthAt(t, stretch[i])), 0);
    const score = filled * (index === drawn ? 1.06 : 1);
    if (!best || score > best.score) best = { lines, index, size, stretch, tall, score };
  });
  if (best.index !== drawn) {
    words.replaceChildren(...best.lines.map((t) => Object.assign(document.createElement("span"), { textContent: t })));
    drawn = best.index;
  }
  words.style.fontSize = `${best.size}px`;
  words.style.transform = `translate(${pad}px, ${pad}px)`;
  [...words.children].forEach((el, i) => { el.style.fontStretch = `${best.stretch[i].toFixed(2)}%`; });
  const left = h - best.size * best.tall;
  print.style.inset = `auto ${pad}px ${pad}px ${pad}px`;
  print.classList.toggle("on", left > 64 && w > 110);
}

const room = () => ({ W: stage.clientWidth, H: stage.clientHeight });
function sizeOf(f) {
  const { W, H } = room();
  if (f.fill) return [W, H];
  const h = Math.min(H, W / f.ratio) * f.scale;
  return [h * f.ratio, h];
}

let now = [0, 0], at = 0, timer = 0, moving = 0, playing = false, seen = true;
const still = matchMedia("(prefers-reduced-motion: reduce)");
const ease = (t) => (t < 0.5 ? 16 * t ** 5 : 1 - (-2 * t + 2) ** 5 / 2);

function name(f) { label.textContent = f.fill ? f.name : `${f.name}, ${f.size}`; }

function go(index, time = 1100) {
  at = index % FORMATS.length;
  const from = [...now], to = sizeOf(FORMATS[at]);
  cancelAnimationFrame(moving);
  if (still.matches || !time) { now = to; fit(...now); name(FORMATS[at]); return; }
  const start = performance.now();
  let named = false;
  const tick = (t) => {
    const p = Math.min(1, Math.max(0, (t - start) / time)), e = ease(p);
    now = [from[0] + (to[0] - from[0]) * e, from[1] + (to[1] - from[1]) * e];
    fit(...now);
    if (!named && p > 0.5) { name(FORMATS[at]); named = true; }
    if (p < 1) moving = requestAnimationFrame(tick);
  };
  moving = requestAnimationFrame(tick);
}

function play(on) {
  playing = on;
  toggle.textContent = on ? "Pause" : "Play";
  clearInterval(timer);
  if (on) timer = setInterval(() => { if (seen && !document.hidden) go(at + 1); }, 2900);
}
toggle.addEventListener("click", () => { play(!playing); if (playing) go(at + 1); });

function free(W, H) {
  const r = room();
  now = [Math.min(r.W, Math.max(120, W)), Math.min(r.H, Math.max(64, H))];
  fit(...now);
  label.textContent = `Your size, ${Math.round(now[0])} × ${Math.round(now[1])} px`;
}
grip.addEventListener("pointerdown", (e) => {
  e.preventDefault();
  play(false);
  cancelAnimationFrame(moving);
  grip.setPointerCapture(e.pointerId);
  const start = [e.clientX, e.clientY], size = [...now];
  const move = (m) => free(size[0] + m.clientX - start[0], size[1] + m.clientY - start[1]);
  const end = () => { grip.removeEventListener("pointermove", move); frame.classList.remove("held"); };
  frame.classList.add("held");
  grip.addEventListener("pointermove", move);
  grip.addEventListener("lostpointercapture", end, { once: true });
});
grip.addEventListener("keydown", (e) => {
  const step = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
  if (!step) return;
  e.preventDefault();
  play(false);
  cancelAnimationFrame(moving);
  free(now[0] + step[0], now[1] + step[1]);
});

document.fonts.load('800 100px "Archivo"').then(() => {
  measure();
  go(0, 0);
  frame.classList.add("ready");
  new ResizeObserver(() => { if (label.textContent.startsWith("Your")) free(...now); else go(at, 0); }).observe(stage);
  new IntersectionObserver(([x]) => { seen = x.isIntersecting; }).observe(stage);
  play(!still.matches);
});
