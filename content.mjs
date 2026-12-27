// Ivo Lark is invented. So are Tern and Grist. Plinth and Moonless are concept sites you can open.
export const SERVICES = [
  {
    id: "websites", name: "Websites", line: "Fast, clear sites that work on every screen and are easy to change yourself.",
    includes: ["Design and build", "Phone, tablet and desktop layouts", "Words edited with you", "Set up so you can update it", "A month of fixes after launch"],
    plans: [
      { id: "page", name: "One page", price: 1400, weeks: 2, note: "A launch, an event or a single offer." },
      { id: "site", name: "Business site", price: 3200, weeks: 5, note: "Up to eight pages, with a simple editor." },
      { id: "shop", name: "Online shop", price: 5800, weeks: 8, note: "Products, basket, payments and delivery." },
    ],
  },
  {
    id: "branding", name: "Branding", line: "A name, a mark and a set of rules that hold together from van to website.",
    includes: ["Logo and symbol", "Colours and typefaces", "Cards, signs and templates", "A short guide you'll really use", "Files for print and screen"],
    plans: [
      { id: "refresh", name: "Refresh", price: 900, weeks: 2, note: "Tidy up what you have and make it consistent." },
      { id: "identity", name: "Full identity", price: 2600, weeks: 4, note: "From a blank page to a finished brand." },
    ],
  },
  {
    id: "advertising", name: "Advertising", line: "One strong idea, drawn for every space you have booked.",
    includes: ["The idea and the headline", "Posters, press and billboards", "Social and web formats", "Print-ready artwork", "Delivery to each publisher"],
    plans: [
      { id: "ad", name: "One advert", price: 650, weeks: 1, note: "A single design in up to six sizes." },
      { id: "campaign", name: "Campaign", price: 2400, weeks: 3, note: "One idea across print, street and screen." },
    ],
  },
];
export const BUNDLE = 0.1;

export const CASES = [
  {
    id: "plinth", name: "Plinth", lift: 1.05, kind: "Website, branding", client: "An online shop for desk electronics",
    line: "A shop that shows every product at its real size.",
    did: ["Brand and wordmark", "Online shop", "Product photography", "Launch offer"],
    live: "https://duck66295-eng.github.io/plinth/",
    story: [
      ["The problem", "Shopping for a monitor online means guessing. Every product photo fills the same square, so a 24-inch screen looks just like a 34-inch one."],
      ["The idea", "Put everything on a plinth, in one studio, at one scale. The name, the wordmark and the photographs all come from that one block."],
      ["What was made", "A twelve-product shop with filters, side-by-side comparison and a view that shrinks the whole range to true size. The brand stays black, white and grey, so the products do the talking."],
    ],
    alts: ["The Plinth shop on an ultrawide monitor in a dark studio", "The Plinth product page on a phone", "Black headphones on a dark plinth"],
  },
  {
    id: "tern", name: "Tern", kind: "Branding, advertising", client: "A small island ferry company",
    line: "A ferry you can recognise from the end of the pier.",
    did: ["Symbol and wordmark", "Tickets and signs", "Posters", "Colour system"],
    story: [
      ["The problem", "Three ferries, one harbour, and all of them white. Visitors kept queuing for the wrong boat."],
      ["The idea", "A tern is mostly two sharp wings, and so is a wave. One folded shape does both jobs, and it is simple enough to paint two metres high on a hull."],
      ["What was made", "A symbol, a signal red that stands out against sea and sky, tickets with the return leg printed upside down, and posters that sell the crossing instead of the island."],
    ],
    alts: ["Tern poster glowing in a street lightbox at night", "Red and white Tern tickets fanned on a dark surface", "Large red Tern harbour sign"],
  },
  {
    id: "moonless", name: "Moonless", at: "70%", kind: "Website, advertising", client: "A campaign for darker nights",
    line: "Asking a town to switch its lights off.",
    did: ["Campaign idea", "Interactive website", "Billboards", "Calendar of dates"],
    live: "https://duck66295-eng.github.io/moonless/",
    story: [
      ["The problem", "Light pollution is hard to show, because the thing you've lost is the thing you can't see."],
      ["The idea", "Let people switch the lights off themselves. Drag a row of streetlights down and the real night sky comes out above them, star by star."],
      ["What was made", "A one-page site with 8,404 real stars, the next six moonless nights worked out for the visitor, and billboards that are almost entirely black."],
    ],
    alts: ["Moonless billboard at night, almost entirely black", "The Moonless site on a monitor", "The Moonless site on a phone"],
  },
  {
    id: "grist", name: "Grist", kind: "Branding, advertising", client: "A stone-ground flour mill",
    line: "Flour bags that tell you what to bake.",
    did: ["Name and wordmark", "Packaging", "Shelf labels", "Posters"],
    story: [
      ["The problem", "Flour is sold by protein count, and most people don't know what that number is for."],
      ["The idea", "Lead with the loaf. Each bag says what it makes in the biggest letters that will fit, and keeps the numbers for the back."],
      ["What was made", "A name, a wordmark cut like a millstone groove, three bags that read from across a shop, and posters with three words that fill the whole sheet."],
    ],
    alts: ["Three Grist flour bags in a dark studio", "Close view of the Bread bag label", "Grist poster in a lightbox"],
  },
];
