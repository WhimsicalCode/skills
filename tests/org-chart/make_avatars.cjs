// Draws the example's avatars with Boring Avatars (MIT, https://github.com/boringdesigners/boring-avatars),
// on this machine: no service is called. One PNG per fictional person, the same each time.
//
//   mkdir /tmp/avatars-npm && npm install --prefix /tmp/avatars-npm boring-avatars@2.0.4 react react-dom @resvg/resvg-js
//   node tests/org-chart/make_avatars.cjs /tmp/avatars-npm people.tsv docs/examples/org-chart/avatars
//
// people.tsv: one person a line, the file name (without .png), a tab, then the name the avatar is drawn from.

const fs = require("fs");
const path = require("path");
const { createRequire } = require("module");

const [packages, list, outDir] = process.argv.slice(2);
if (!outDir) {
  console.error("usage: node make_avatars.cjs <npm folder> <people.tsv> <out folder>");
  process.exit(1);
}
const req = createRequire(path.join(path.resolve(packages), "package.json"));
const React = req("react");
const { renderToStaticMarkup } = req("react-dom/server");
const Avatar = req("boring-avatars").default;
const { Resvg } = req("@resvg/resvg-js");

const COLORS = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"];  // muted, for pale cards
fs.mkdirSync(outDir, { recursive: true });
for (const line of fs.readFileSync(list, "utf8").split("\n").filter(Boolean)) {
  const [file, name] = line.split("\t");
  const svg = renderToStaticMarkup(React.createElement(Avatar, { name, variant: "beam", size: 128, colors: COLORS }));
  const png = new Resvg(svg, { fitTo: { mode: "width", value: 128 } }).render().asPng();
  fs.writeFileSync(path.join(outDir, `${file}.png`), png);
}
