// Offline structural test. The VM models only the Figma API used by this plugin.
import "./build.mjs";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
const read = path => readFileSync(new URL(path,import.meta.url),"utf8");
const manifest = JSON.parse(read("./dist/manifest.json"));
assert.deepEqual(manifest.networkAccess.allowedDomains,["none"]);
assert.equal(manifest.documentAccess,"dynamic-page");
const source = read("./dist/"+manifest.main);
const tokens = JSON.parse(read("./dist/tokens.json"));

const officialKey = "2rMUjBlzoOB57f5r7WCuO0";
const officialURL = "https://www.figma.com/design/"+officialKey;
function sandbox(withMark, options = {}) {
  const nodes = new Map(), styles = [], pictures = [];
  let exported = 0, runStatus = "";
  class Node {
    constructor(type) {
      this.id = "1:"+String(nodes.size+1);
      this.type = type;
      this.children = [];
      this.selection = [];
      this.data = new Map();
      nodes.set(this.id,this);
    }
    appendChild(child) { this.children.push(child); }
    resize(w,h) {
      assert.ok(w>0 && h>0);
      this.width = w;
      this.height = h;
    }
    rescale(k) { this.resize(this.width*k,this.height*k); }
    createInstance() {
      assert.equal(this.type,"COMPONENT");
      const n = new Node("INSTANCE");
      n.name = this.name;
      n.resize(this.width,this.height);
      for (const child of this.children) n.children.push({...child});
      return n;
    }
    findOne(fn) { return this.children.find(fn); }
    setPluginData(k,v) { this.data.set(k,v); }
    getPluginData(k) { return this.data.get(k)||""; }
    async setReactionsAsync(reactions) {
      assert.equal(reactions[0].trigger.type,"ON_CLICK");
      this.action = reactions[0].actions[0];
    }
    async setFillStyleIdAsync(id) { assert.equal(nodes.get(id).type,"PAINT"); }
    async setStrokeStyleIdAsync(id) { assert.equal(nodes.get(id).type,"PAINT"); }
    async setTextStyleIdAsync(id) { assert.equal(nodes.get(id).type,"TYPE"); }
    async setEffectStyleIdAsync(id) { assert.equal(nodes.get(id).type,"EFFECT"); }
    async exportAsync(opts) {
      assert.equal(this.name,"E13 / Studio Mark");
      assert.equal(opts.format,"PNG");
      exported++;
      return new Uint8Array([1]);
    }
  }
  const root = new Node("DOCUMENT"), original = new Node("PAGE"), selected = new Node("RECTANGLE");
  root.name = options.name || tokens.name;
  original.name = options.page || "Existing page";
  selected.name = withMark ? "E13 / Studio Mark" : "Unrelated existing selection";
  original.appendChild(selected);
  original.selection = [selected];
  root.appendChild(original);
  const unchanged = JSON.stringify(original);
  let copied = false;
  const figma = {
    get fileKey() {
      if (options.privateAPI) throw Error("Private API unavailable");
      return options.fileKey;
    },
    ui:{ close(){} },
    showUI(html) {
      const controls = {
        link:{value:options.url || officialURL + "/NEXUS-SAGA?node-id=55-2&t=test"},
        check:{}, cancel:{}, copy:{}, done:{}, output:{focus(){},select(){}}
      };
      const document = {
        getElementById:id => controls[id],
        execCommand:cmd => { assert.equal(cmd,"copy"); copied=true; return true; }
      };
      const parent = {postMessage:m => this.ui.onmessage(m.pluginMessage)};
      runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document,parent});
      if (controls.check.onclick) {
        queueMicrotask(()=>controls[options.cancel?"cancel":"check"].onclick());
      } else {
        runStatus = html;
        controls.copy.onclick();
      }
    },
    async getLocalPaintStylesAsync(){ return options.style ? [{name:options.style}] : []; },
    async getLocalTextStylesAsync(){ return []; },
    async getLocalEffectStylesAsync(){ return []; },
    root, currentPage:original,
    createPage(){ const p = new Node("PAGE"); root.appendChild(p); return p; },
    async setCurrentPageAsync(page){ this.currentPage = page; },
    async getNodeByIdAsync(id){ return nodes.get(id); },
    async loadFontAsync(font){ if (withMark && font.family!=="Inter") throw Error("Try fallback"); },
    base64Decode(s) {
      const png = Buffer.from(s,"base64");
      assert.equal(png.subarray(1,4).toString(),"PNG");
      return png;
    },
    createImage(data){ pictures.push(data.length); return {hash:"picture"+pictures.length}; },
    createNodeFromSvg(svg){ assert.match(svg,/^<svg/); const n = new Node("FRAME"); n.resize(192,192); return n; },
    viewport:{scrollAndZoomIntoView(){}},
    closePlugin(status){ runStatus = status; }
  };
  for (const t of ["Frame","Text","Ellipse","Star","Rectangle","Component"]) figma["create"+t] = () => new Node(t.toUpperCase());
  for (const [name,type] of [["Paint","PAINT"],["Text","TYPE"],["Effect","EFFECT"]]) {
    figma["create"+name+"Style"] = () => { const n = new Node(type); styles.push(n); return n; };
  }
  return async () => {
    const run = () => runInNewContext(source,{figma,console});
    await run();
    if (options.reject) {
      assert.match(runStatus,/Tiada perubahan/);
      assert.equal(root.children.length,1);
      assert.equal(root.getPluginData("neoframe_e13"),"");
      assert.equal(nodes.size,3);
      assert.equal(exported + pictures.length + styles.length,0);
      assert.equal(JSON.stringify(original),unchanged);
      console.log("OK • blocked before mutation • "+options.reject);
      return;
    }
    assert.match(runStatus,/E13 sedia/);
    assert.ok(copied);
    const page = figma.currentPage;
    assert.equal(page.getPluginData("neoframe_e13"),"ready");
    assert.equal(root.children.length,2);
    assert.equal(pictures.length,withMark?4:3);
    assert.equal(exported,withMark?1:0);
    assert.equal(styles.length,["color","type","elevation"].reduce((n,k) => n+Object.keys(tokens[k]).length,0));
    const screens = page.children.filter(n=>n.name.startsWith("03"));
    const edges = new Map();
    const components = [...nodes.values()].filter(n=>n.type==="COMPONENT");
    assert.equal(new Set(components.map(c=>c.name)).size,components.length);
    for (const a of components) for (const b of components) if (a !== b) {
      assert.ok(a.x+a.width<=b.x || b.x+b.width<=a.x || a.y+a.height<=b.y || b.y+b.height<=a.y,
        "Overlapping components "+a.name+" and "+b.name);
    }
    const brand = components.find(n => n.name === "Brand / Studio mark");
    assert.equal(brand.children.some(c=>c.characters==="NEOFRAME STUDIO"),!withMark);
    assert.ok(brand.children.some(c=>c.name===(withMark?"Swap / Studio":"Swap / Approved studio mark")));
    const urls = runStatus.match(/https:\/\/www\.figma\.com\/design\/\w+\?node-id=\d+-\d+/g);
    assert.equal(urls.length,32);
    for (const n of page.children) assert.ok(urls.includes(officialURL+"?node-id="+n.id.replace(":","-")));
    const ids = screens.map(n=>n.id);
    let count = 0;
    for (const s of screens) {
      assert.equal(s.width,1280);
      assert.equal(s.height,720);
      const targets = new Set();
      function scan(n) {
        if (n.action) {
          count++;
          if (n.action.type !== "BACK") {
            assert.equal(n.action.navigation,"NAVIGATE");
            assert.ok(ids.includes(n.action.destinationId));
            targets.add(n.action.destinationId);
          }
        }
        for (const child of n.children) scan(child);
      }
      scan(s);
      edges.set(s.id,targets);
    }
    const start = page.flowStartingPoints[0].nodeId;
    assert.match(nodes.get(start).name,/Splash/);
    const visited = new Set([start]);
    for (const id of visited) for (const next of edges.get(id)) visited.add(next);
    assert.deepEqual(visited,new Set(ids));
    for (const hero of ["Hana","Marisa"]) {
      const route = ["Splash","Loading","Main Menu","Hero Select","Hero Lobby","Mode Selection",
        "Match Preparation","Match HUD","Victory","Main Menu"];
      const path = route.map(name => screens.find(s=>s.name.endsWith("/   "+name) || s.name.endsWith("/   "+name+"   /   "+hero)).id);
      for (let i=1;i<path.length;i++) assert.ok(edges.get(path[i-1]).has(path[i]),hero+" → "+route[i]);
    }
    assert.equal(screens.length,30);
    assert.equal(count,90);
    assert.equal(components.length,31);
    const before = nodes.size;
    await run();
    assert.match(runStatus,/sudah wujud/);
    assert.equal(nodes.size,before);
    assert.equal(JSON.stringify(original),unchanged);
    console.log("OK • "+screens.length+" screens • "+count+" interactions • "+components.length+
      " components • "+styles.length+" styles • "+(withMark?"selected mark + fallback font":"unrelated selection")+" • second run preserved layers");
  };
}
for (const options of [
  {fileKey:"anotherKey",reject:"wrong file key with matching title"},
  {name:"Other",reject:"wrong name"},
  {url:officialURL+"Suffix",reject:"wrong Share URL key"},
  {url:officialURL.replace("www.figma.com","unrelated.invalid"),reject:"wrong Share host"},
  {cancel:true,reject:"cancelled"},
  {page:"NEXUS SAGA   /   E13",reject:"existing page"},
  {style:"NEXUS SAGA / E13 / Color / cyan",reject:"existing styles"}
]) await sandbox(true,options)();
await sandbox(false,{fileKey:officialKey})();
await sandbox(true,{privateAPI:true})();
