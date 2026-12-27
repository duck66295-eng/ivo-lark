// node build.mjs: writes the site into docs/
import { mkdirSync, writeFileSync, cpSync } from "node:fs";
import { dirname, join } from "node:path";
import { SERVICES, CASES, BUNDLE } from "./content.mjs";

const SITE = process.env.SITE ?? "";
const money = (n) => "£" + n.toLocaleString("en-GB");
const weeks = (n) => `${n} week${n === 1 ? "" : "s"}`;
const from = (s) => Math.min(...s.plans.map((p) => p.price));

const img = (name, w, h, alt, sizes, eager) => `<img src="{root}img/${name}-1000.webp" srcset="{root}img/${name}-1000.webp 1000w, {root}img/${name}-2000.webp ${w}w" sizes="${sizes}" width="${w}" height="${h}" alt="${alt}"${eager === "soon" ? ' fetchpriority="low"' : eager ? ' fetchpriority="high"' : ' loading="lazy"'}>`;
// Work is shown in the site's own blue until you point at it. The true colours are clipped away until then,
// which browsers count as off screen, so that copy can't be lazy or it would arrive late.
const duo = (c, sizes) => `<span class="duo"><span class="ink">${img(`${c.id}-1`, 2000, 1125, "", sizes)}</span>${img(`${c.id}-1`, 2000, 1125, c.alts[0], sizes, "soon")}</span>`;
// Headings are set in fixed lines, so they can stretch without re-wrapping.
const big = (tag, lines, cls = "") => `<${tag} class="big ${cls}">${lines.map((l) => `<span>${l}</span>`).join(" ")}</${tag}>`;

function page(path, { title, description, body, current = "", scripts = [], cls = "" }) {
  const root = "../".repeat(path.split("/").length - 1) || "./";
  const link = (href, text) => `<a href="{root}${href}/"${current === href ? ' aria-current="page"' : ""}>${text}</a>`;
  const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta name="description" content="${description}">
<meta name="theme-color" content="#09090b">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${description}">
<meta property="og:type" content="website">
${SITE ? `<meta property="og:url" content="${SITE}${path.replace("index.html", "")}">\n<meta property="og:image" content="${SITE}img/og.png">\n<meta name="twitter:card" content="summary_large_image">` : ""}
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}style.css">
${scripts.map((s) => `<script type="module" src="{root}js/${s}.js"></script>`).join("\n")}
</head>
<body class="${cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="me" href="{root}">Ivo Lark</a><nav aria-label="Main">${link("work", "Work")}${link("services", "Services")}${link("about", "About")}<a class="cta" href="{root}contact/"${current === "contact" ? ' aria-current="page"' : ""}>Contact</a></nav></header>
<main id="main">
${body}
</main>
<footer class="foot">
<p>Ivo Lark isn't a real person. This is a concept site, and the clients in it are invented.</p>
<nav aria-label="Footer">${link("work", "Work")}${link("services", "Services")}${link("about", "About")}${link("contact", "Contact")}</nav>
</footer>
</body>
</html>
`.replaceAll("{root}", root);
  const file = join("docs", path);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, html);
}

const proj = (c, sizes = "100vw") => `<a class="proj" href="{root}work/${c.id}/" style="--at:${c.at ?? "50%"};--lift:${c.lift ?? 1.8}">${duo(c, sizes)}<span class="meta"><span class="title">${c.name}</span><span class="what">${c.line}</span><span class="kind">${c.kind}</span></span></a>`;
const ask = `<a class="ask" href="{root}contact/"><span class="big"><span>Tell me what</span> <span>you're making.</span></span><span class="go">Start a project</span></a>`;

page("index.html", {
  title: "Ivo Lark: websites, branding and advertising", cls: "home", scripts: ["frame"],
  description: "Websites, branding and advertising design for businesses that would like to be hard to miss.",
  body: `<section class="hero">
<h1 class="quiet">Hard to miss.</h1>
<div class="stage" id="stage"><div class="frame" id="frame"><div class="words" aria-hidden="true"><span>Hard to</span><span>miss.</span></div><p class="print" aria-hidden="true"><span>Ivo Lark</span><span>Websites, brands, adverts</span></p><button class="grip" id="grip" type="button" aria-label="Resize the block. Drag it, or use the arrow keys."></button></div></div>
<div class="under"><p class="format"><span id="format">This window</span><button type="button" id="toggle">Pause</button></p>
<p class="intro">I'm Ivo. I design websites, brands and advertising that hold up at any size. Drag the corner and see.</p>
<a class="button" href="{root}work/">See the work</a></div>
</section>
<section class="works">
${big("h2", ["Four clients,", "four big ideas"])}
<div class="list">${CASES.map((c, i) => proj(c, i % 3 ? "(max-width: 60rem) 100vw, 50vw" : "100vw")).join("\n")}</div>
</section>
<section class="offer">
${big("h2", ["Three things,", "done properly"])}
<ul class="rows">${SERVICES.map((s) => `<li><a href="{root}services/#${s.id}"><span class="t">${s.name}</span><span class="d">${s.line}</span><span class="p">From ${money(from(s))}</span></a></li>`).join("")}</ul>
</section>
${ask}`,
});

page("work/index.html", {
  title: "Work | Ivo Lark", description: "Four case studies in websites, branding and advertising.", current: "work",
  body: `<section class="works first">${big("h1", ["Work"], "huge")}<p class="lede hint">Point at a project to see it in its own colours.</p>
<div class="list">${CASES.map((c, i) => proj(c, i % 3 ? "(max-width: 60rem) 100vw, 50vw" : "100vw")).join("\n")}</div></section>${ask}`,
});

CASES.forEach((c, i) => {
  const next = CASES[(i + 1) % CASES.length];
  page(`work/${c.id}/index.html`, {
    title: `${c.name} | Ivo Lark`, description: c.line, current: "work", cls: "case",
    body: `<article>
<header class="casehead">${big("h1", [c.name], "huge")}<p class="lede">${c.line}</p></header>
<div class="cover">${img(`${c.id}-1`, 2000, 1125, c.alts[0], "100vw", true)}</div>
<div class="brief"><dl><div><dt>Client</dt><dd>${c.client}</dd></div><div><dt>Made</dt><dd><ul>${c.did.map((d) => `<li>${d}</li>`).join("")}</ul></dd></div></dl>
<div class="story">${c.story.map(([h, t]) => `<section><h2>${h}</h2><p>${t}</p></section>`).join("")}${c.live ? `<a class="button" href="${c.live}">Open the live site</a>` : ""}</div></div>
<div class="pair">${[2, 3].map((n) => img(`${c.id}-${n}`, 1400, 1400, c.alts[n - 1], "(max-width: 60rem) 100vw, 50vw")).join("")}</div>
</article>
<nav class="next" aria-label="Next project"><p>Next project</p>${proj(next)}</nav>`,
  });
});

page("services/index.html", {
  title: "Services and pricing | Ivo Lark", description: "Fixed prices for websites, branding and advertising, with a calculator.", current: "services", scripts: ["estimate"],
  body: `<section class="intro-block">${big("h1", ["Services"], "huge")}<p class="lede">Fixed prices, agreed before we start. Take two or more services together and ${BUNDLE * 100}% comes off.</p></section>
${SERVICES.map((s) => `<section class="service" id="${s.id}">${big("h2", [s.name])}<p class="line">${s.line}</p>
<ul class="includes">${s.includes.map((x) => `<li>${x}</li>`).join("")}</ul>
<ul class="plans">${s.plans.map((p) => `<li><h3>${p.name}</h3><p class="price">${money(p.price)}</p><p>${p.note}</p><p class="time">About ${weeks(p.weeks)}</p></li>`).join("")}</ul></section>`).join("\n")}
<section class="estimate" aria-labelledby="est-h"><h2 class="big" id="est-h"><span>Add it up</span></h2>
<form id="estimate" action="{root}contact/" data-off="${BUNDLE}">
${SERVICES.map((s) => `<fieldset><legend>${s.name}</legend><label><input type="radio" name="${s.id}" value="" data-price="0" data-weeks="0" checked><span>None</span></label>${s.plans.map((p) => `<label><input type="radio" name="${s.id}" value="${p.id}" data-price="${p.price}" data-weeks="${p.weeks}"><span>${p.name}<b>${money(p.price)}</b></span></label>`).join("")}</fieldset>`).join("")}
<div class="sum" role="status"><p class="total" id="total">£0</p><p id="detail">Choose what you need.</p><button class="button" type="submit" id="send" disabled>Take this to the contact form</button></div>
</form></section>
<section class="steps"><h2 class="big"><span>How it goes</span></h2><ol>
<li><h3>A call</h3><p>Half an hour, free. You talk, I ask awkward questions.</p></li>
<li><h3>One idea</h3><p>You see one direction I believe in, not three I don't.</p></li>
<li><h3>Making it</h3><p>You get a link that updates as I work, so there are no surprises.</p></li>
<li><h3>Handing over</h3><p>You get every file, an hour of training, and a month of fixes.</p></li></ol></section>
${ask}`,
});

page("about/index.html", {
  title: "About | Ivo Lark", description: "Who Ivo is, and how the work gets done.", current: "about",
  body: `<section class="intro-block">${big("h1", ["One person,", "two projects", "at a time"], "huge")}</section>
<section class="bio"><div class="cover">${img("studio", 2000, 1125, "A dark studio desk with a monitor glowing blue, a keyboard and headphones", "100vw")}</div>
<div class="cols"><p class="lede">I started out painting shop signs, and I still judge everything by whether it reads from across the road.</p>
<div><p>These days that includes websites, brands and advertising, because most businesses need all three and suffer when they don't match. I do the design and the building myself, so the person you talk to is the person doing the work.</p>
<p>I take on two projects at once and no more. It means you sometimes have to wait to start, and never have to wait for a reply.</p></div></div></section>
<section class="beliefs"><h2 class="big"><span>What I hold to</span></h2><ul>
<li><h3>Big before clever</h3><p>If the idea doesn't survive at the size of a stamp, it isn't an idea yet.</p></li>
<li><h3>Plain words</h3><p>I'll cut your copy in half and it will say twice as much.</p></li>
<li><h3>Yours at the end</h3><p>No lock-in. Every file, font licence and password is handed over.</p></li></ul></section>
${ask}`,
});

page("contact/index.html", {
  title: "Contact | Ivo Lark", description: "Tell Ivo about your project.", current: "contact", scripts: ["contact"],
  body: `<section class="contact"><div>${big("h1", ["Say hello"], "huge")}<p class="lede">Tell me what you're making and when you need it. I answer within a day.</p><p class="demo">This is a demo form. Nothing you type is sent or saved.</p></div>
<form id="contact" novalidate>
<div class="field"><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required><p class="err" id="name-e"></p></div>
<div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required><p class="err" id="email-e"></p></div>
<fieldset class="field"><legend>What do you need?</legend><div class="chips">${SERVICES.map((s) => `<label><input type="checkbox" name="need" value="${s.id}"><span>${s.name}</span></label>`).join("")}</div></fieldset>
<p class="field plan" id="plan" hidden></p>
<div class="field"><label for="about">About the project</label><textarea id="about" name="about" rows="5" required></textarea><p class="err" id="about-e"></p></div>
<button class="button" type="submit">Send message</button>
</form>
<div class="done" id="done" tabindex="-1" hidden><p class="big"><span id="thanks">Thanks.</span></p><p class="lede">If Ivo were real, this would be in the inbox by now. Nothing was sent or saved.</p><a class="button" href="{root}work/">Back to the work</a></div>
</section>`,
});

for (const f of ["js", "fonts", "style.css", "favicon.svg"]) cpSync(`src/${f}`, `docs/${f}`, { recursive: true });
mkdirSync("docs/img", { recursive: true });
cpSync("src/og.png", "docs/img/og.png");
writeFileSync("docs/js/data.js", `export const SERVICES = ${JSON.stringify(SERVICES.map(({ id, name, plans }) => ({ id, name, plans })))};\nexport const BUNDLE = ${BUNDLE};\n`);
writeFileSync("docs/.nojekyll", "");
console.log("built", 5 + CASES.length, "pages");
