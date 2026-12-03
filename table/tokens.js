// The playing pieces. Each is a small drawing on a 64 by 64 grid, painted in the player's colour; the darker marks
// are black at a low opacity so they work on any colour. These are drawn by hand for this game, not copied.
const TOKENS = [
  { id: "hat", name: "Top hat", markup:
    '<ellipse cx="32" cy="50" rx="26" ry="7"/><path d="M18 49V15q0-5 5-5h18q5 0 5 5v34z"/>' +
    '<rect x="18" y="37" width="28" height="7" fill="#000" opacity=".35"/>' },
  { id: "car", name: "Race car", markup:
    '<path d="M3 46v-8q0-4 5-5l10-2 7-9q2-2 5-2h12q4 0 6 3l6 8 8 2q3 1 3 5v8z"/>' +
    '<path d="M26 31l5-7h10l5 7z" fill="#000" opacity=".35"/>' +
    '<circle cx="18" cy="47" r="7.5" stroke="#14171c" stroke-width="2.5"/><circle cx="49" cy="47" r="7.5" stroke="#14171c" stroke-width="2.5"/>' +
    '<circle cx="18" cy="47" r="3" fill="#000" opacity=".55"/><circle cx="49" cy="47" r="3" fill="#000" opacity=".55"/>' },
  { id: "boot", name: "Boot", markup:
    '<path d="M19 6h19v25c0 3 2 5 6 7l13 5q4 2 4 7v6H10V6z"/>' +
    '<rect x="10" y="50" width="51" height="6" fill="#000" opacity=".4"/>' +
    '<rect x="19" y="14" width="19" height="4" fill="#000" opacity=".3"/>' },
  { id: "thimble", name: "Thimble", markup:
    '<path d="M16 52h32l-3-24q-1-16-13-16T19 28z"/><rect x="12" y="50" width="40" height="8" rx="2"/>' +
    '<g fill="#000" opacity=".35"><circle cx="26" cy="24" r="2"/><circle cx="34" cy="20" r="2"/><circle cx="40" cy="28" r="2"/>' +
    '<circle cx="24" cy="34" r="2"/><circle cx="32" cy="32" r="2"/><circle cx="38" cy="40" r="2"/><circle cx="26" cy="44" r="2"/></g>' },
  { id: "ship", name: "Battleship", markup:
    '<path d="M3 40h58l-9 15H13z"/><rect x="20" y="28" width="22" height="12"/><rect x="27" y="18" width="9" height="10"/>' +
    '<rect x="42" y="32" width="15" height="3"/><rect x="31" y="7" width="2.5" height="11"/>' +
    '<rect x="13" y="45" width="38" height="3" fill="#000" opacity=".3"/>' },
  { id: "barrow", name: "Wheelbarrow", markup:
    '<path d="M6 20h40l-9 22H17z"/><path d="M46 20l16-5v5l-14 7z"/><rect x="36" y="40" width="4" height="15"/>' +
    '<circle cx="11" cy="47" r="8" stroke="#14171c" stroke-width="2.5"/><circle cx="11" cy="47" r="3" fill="#000" opacity=".55"/>' +
    '<path d="M10 24h30" stroke="#000" stroke-width="2" opacity=".3"/>' },
  { id: "iron", name: "Iron", markup:
    '<path d="M3 52L24 28h28q9 0 9 10v14z"/>' +
    '<path d="M26 28q0-18 17-18t17 18h-7q0-11-10-11t-10 11z" transform="translate(-8 0)"/>' +
    '<rect x="3" y="47" width="58" height="5" fill="#000" opacity=".35"/>' +
    '<circle cx="46" cy="38" r="3" fill="#000" opacity=".4"/>' },
  { id: "dog", name: "Terrier", markup:
    '<rect x="11" y="26" width="38" height="15" rx="5"/><rect x="14" y="38" width="7" height="15"/><rect x="39" y="38" width="7" height="15"/>' +
    '<path d="M43 19h11l7 9-5 9H43z"/><path d="M44 13l5 9h-7z"/><path d="M12 28L5 14h5l8 12z"/>' +
    '<circle cx="53" cy="25" r="1.8" fill="#000" opacity=".7"/>' },
  { id: "rocket", name: "Rocket", markup:
    '<path d="M32 3q13 10 13 28v16H19V31Q19 13 32 3z"/><path d="M19 38l-10 14h10zM45 38l10 14H45z"/>' +
    '<circle cx="32" cy="24" r="5" fill="#000" opacity=".4"/><path d="M25 50h14l-4 11h-6z" fill="#000" opacity=".35"/>' },
  { id: "cannon", name: "Cannon", markup:
    '<path d="M6 28l38-8 6 12-38 8z"/><rect x="42" y="18" width="10" height="18" rx="2" transform="rotate(12 47 27)"/>' +
    '<circle cx="34" cy="46" r="11" stroke="#14171c" stroke-width="2.5"/><circle cx="34" cy="46" r="4" fill="#000" opacity=".5"/>' +
    '<circle cx="9" cy="30" r="2.5" fill="#000" opacity=".55"/>' },
];

// Ten player colours, chosen to be told apart on the board's green and from each other. A game seats up to ten.
const PLAYER_COLOURS = [
  { id: "red", name: "Red", hex: "#e5484d" },
  { id: "blue", name: "Blue", hex: "#3e8bff" },
  { id: "green", name: "Green", hex: "#2fb26b" },
  { id: "yellow", name: "Yellow", hex: "#f5c518" },
  { id: "purple", name: "Purple", hex: "#9b59d0" },
  { id: "orange", name: "Orange", hex: "#f08a24" },
  { id: "teal", name: "Teal", hex: "#1fb5ad" },
  { id: "pink", name: "Pink", hex: "#f06fb4" },
  { id: "brown", name: "Brown", hex: "#9a6a3c" },
  { id: "silver", name: "Silver", hex: "#c3cad6" },
];

// The two special walkers. Each has a sitting drawing and a walking drawing; the walking one swaps its legs
// back and forth (the keyframes are added below) so a cat that is moving looks like it is stepping.
const SPECIAL = [
  { id: "blackcat", name: "Black cat", fill: "#16181d", stroke: "#e8ecf1", eye: "#ffd33d" },
  { id: "whitecat", name: "White cat", fill: "#f6f6f2", stroke: "#2a2f38", eye: "#2a2f38" },
];

function catMarkup(pose, eye) {
  if (pose === "walk") {
    return '<ellipse cx="30" cy="34" rx="19" ry="9"/><circle cx="50" cy="26" r="8.5"/>' +
      '<path d="M44 22l1-11 7 7zM54 20l4-9 1 11z"/><path d="M13 33Q3 27 8 13q2-2 4 0-2 11 6 17z"/>' +
      '<g class="legs-a"><rect x="15" y="40" width="5.5" height="15" rx="2"/><rect x="39" y="40" width="5.5" height="15" rx="2"/></g>' +
      '<g class="legs-b"><rect x="23" y="40" width="5.5" height="15" rx="2"/><rect x="46" y="40" width="5.5" height="15" rx="2"/></g>' +
      `<circle cx="53.5" cy="25" r="1.7" fill="${eye}" stroke="none"/>`;
  }
  return '<path d="M18 58Q14 58 14 50Q14 34 26 30h12q12 4 12 20 0 8-4 8z"/><circle cx="32" cy="21" r="10"/>' +
    '<path d="M23 15L22 3l9 8zM41 15l1-12-9 8z"/><path d="M46 56Q61 56 58 41q-1-4-4-1 1 8-8 10z"/>' +
    `<circle cx="28" cy="21" r="1.9" fill="${eye}" stroke="none"/><circle cx="36" cy="21" r="1.9" fill="${eye}" stroke="none"/>`;
}

function tokenSvg(id, colour, pose) {
  const cat = SPECIAL.find(x => x.id === id);
  if (cat) {
    const state = pose === "walk" ? "walking" : "sitting";
    return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" class="cat ${state}" fill="${cat.fill}" ` +
      `stroke="${cat.stroke}" stroke-width="1.5" stroke-linejoin="round" aria-label="${cat.name}, ${state}">` +
      `${catMarkup(pose, cat.eye)}</svg>`;
  }
  const t = TOKENS.find(x => x.id === id) || TOKENS[0];
  return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" fill="${colour}" stroke="#fff" stroke-width="1.5" ` +
    `stroke-linejoin="round" aria-label="${t.name}">${t.markup}</svg>`;
}

(function addCatStyles() {
  const style = document.createElement("style");
  style.textContent =
    ".cat.walking .legs-a { animation: legs-a .5s steps(1) infinite; } .cat.walking .legs-b { animation: legs-b .5s steps(1) infinite; }" +
    "@keyframes legs-a { 0% { opacity: 1; } 50% { opacity: 0; } } @keyframes legs-b { 0% { opacity: 0; } 50% { opacity: 1; } }" +
    ".cat.sitting .legs-a, .cat.sitting .legs-b { display: none; }";
  document.head.appendChild(style);
})();
