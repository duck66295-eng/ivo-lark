import { SERVICES, BUNDLE } from "./data.js";

const form = document.getElementById("contact");
const done = document.getElementById("done");
const money = (n) => "£" + Math.round(n).toLocaleString("en-GB");

// Bring over what was chosen in the calculator.
const wanted = (new URLSearchParams(location.search).get("plan") ?? "").split(",");
const picks = SERVICES.flatMap((s) => s.plans.filter((p) => wanted.includes(p.id)).slice(0, 1).map((p) => ({ ...p, service: s.id })));
if (picks.length) {
  for (const p of picks) form.querySelector(`[value="${p.service}"]`).checked = true;
  const sum = picks.reduce((n, p) => n + p.price, 0) * (picks.length > 1 ? 1 - BUNDLE : 1);
  const plan = document.getElementById("plan");
  plan.textContent = `Your estimate: ${picks.map((p) => p.name.toLowerCase()).join(", ")}. ${money(sum)}.`;
  plan.hidden = false;
}

const RULES = {
  name: (v) => (v ? "" : "Add your name."),
  email: (v) => (!v ? "Add your email so there's a way to reply." : /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? "" : "That email looks incomplete. It needs an @ and a domain, like name@example.com."),
  about: (v) => (v ? "" : "Say a little about the project."),
};
function check(id) {
  const el = form.elements[id];
  const problem = RULES[id](el.value.trim());
  document.getElementById(`${id}-e`).textContent = problem;
  if (problem) { el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", `${id}-e`); }
  else { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); }
  return !problem;
}
form.addEventListener("input", (e) => { if (e.target.getAttribute("aria-invalid")) check(e.target.name); });
form.addEventListener("submit", (e) => {
  e.preventDefault();   // nothing leaves the page
  const bad = Object.keys(RULES).filter((id) => !check(id));
  if (bad.length) { form.elements[bad[0]].focus(); return; }
  document.getElementById("thanks").textContent = `Thanks, ${form.elements.name.value.trim().split(/\s+/)[0]}.`;
  form.reset();
  form.hidden = true;
  done.hidden = false;
  done.focus();
});
