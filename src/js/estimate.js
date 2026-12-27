const form = document.getElementById("estimate");
const total = document.getElementById("total");
const detail = document.getElementById("detail");
const send = document.getElementById("send");
const off = Number(form.dataset.off);
const money = (n) => "£" + Math.round(n).toLocaleString("en-GB");
const still = matchMedia("(prefers-reduced-motion: reduce)");
let shown = 0, frame = 0;

function count(to) {
  cancelAnimationFrame(frame);
  if (still.matches) { shown = to; total.textContent = money(to); return; }
  const from = shown, start = performance.now();
  const tick = (t) => {
    const p = Math.min(1, Math.max(0, (t - start) / 600));
    shown = from + (to - from) * (1 - (1 - p) ** 4);
    total.textContent = money(shown);
    if (p < 1) frame = requestAnimationFrame(tick);
  };
  frame = requestAnimationFrame(tick);
}

function update() {
  const picks = [...form.querySelectorAll("input:checked")].filter((i) => i.value);
  const sum = picks.reduce((n, i) => n + Number(i.dataset.price), 0);
  const weeks = picks.reduce((n, i) => n + Number(i.dataset.weeks), 0);
  const saved = picks.length > 1 ? sum * off : 0;
  count(sum - saved);
  detail.textContent = !picks.length ? "Choose what you need."
    : `About ${weeks} week${weeks === 1 ? "" : "s"}.${saved ? ` Includes ${money(saved)} off for taking ${picks.length === 2 ? "two" : "three"} together.` : ""}`;
  send.disabled = !picks.length;
}
form.addEventListener("change", update);
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const plan = [...form.querySelectorAll("input:checked")].map((i) => i.value).filter(Boolean).join(",");
  location.href = `${form.getAttribute("action")}?plan=${plan}`;
});
update();
