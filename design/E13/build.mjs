// The import logic, dialogs and assets ship in one local JS file.
import {readFileSync, mkdirSync, writeFileSync, copyFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {dirname, join} from "node:path";
const dir = dirname(fileURLToPath(import.meta.url));
const read = (path, enc = "utf8") => readFileSync(join(dir, path), enc);
const icons = {};
for (const icon of ["mask", "tide", "crown", "cards", "mirror", "horn", "pulse", "step", "restore"]) {
  icons[icon] = read("../../e12/ui/" + icon + ".svg");
}
const art = {
  Hana: read("../../e13/portraits/hana.png", "base64"),
  Marisa: read("../../e13/portraits/marisa.png", "base64"),
  Arena: read("../../review/E12/visual/map.png", "base64")
};
const payload = {T: JSON.parse(read("tokens.json")), ICONS: icons, ART: art};
const constants = Object.entries(payload).map(([k,v]) => "const " + k + " = " + JSON.stringify(v) + ";\n").join("");
const out = join(dir, "dist");
mkdirSync(out, {recursive:true});
writeFileSync(join(out, "code.js"), constants + read("import.js"));
for (const file of ["manifest.json", "tokens.json", "README.md"]) copyFileSync(join(dir, file), join(out, file));
console.log("Local Figma plugin ready in " + out);
