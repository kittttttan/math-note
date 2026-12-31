// 数式が KaTeX で描画できるか、真理値表の各列が見出しの式どおりかを検査する
const fs = require("fs");
const katex = require(process.argv[2]);
const files = process.argv.slice(3);
let bad = 0;
const decode = s => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");

function parse(tex) {
  const toks = tex.replace(/\\bigl|\\bigr|\\;/g, "").match(/\\[A-Za-z]+|[PQR()]/g) || [];
  let i = 0;
  const peek = () => toks[i], next = () => toks[i++];
  function atom() {
    const t = next();
    if (t === "\\lnot") { const a = atom(); return e => !a(e); }
    if (t === "(") { const a = imp(); if (next() !== ")") throw new Error("paren"); return a; }
    if (/^[PQR]$/.test(t)) return e => e[t];
    throw new Error("token " + t);
  }
  function and() { let a = atom(); while (peek() === "\\land") { next(); const b = atom(), l = a; a = e => l(e) && b(e); } return a; }
  function or() { let a = and(); while (peek() === "\\lor") { next(); const b = and(), l = a; a = e => l(e) || b(e); } return a; }
  function imp() {
    const a = or();
    if (peek() === "\\Rightarrow") { next(); const b = imp(); return e => !a(e) || b(e); }
    if (peek() === "\\Leftrightarrow") { next(); const b = imp(); return e => a(e) === b(e); }
    return a;
  }
  const r = imp();
  if (i !== toks.length) throw new Error("trailing");
  return r;
}

for (const f of files) {
  const html = fs.readFileSync(f, "utf8");
  const body = html.replace(/<script[\s\S]*?<\/script>/g, "").replace(/<style[\s\S]*?<\/style>/g, "").replace(/<svg[\s\S]*?<\/svg>/g, "");
  let n = 0;
  const rest = body.replace(/\$\$([\s\S]+?)\$\$/g, (m, t) => { n++; try { katex.renderToString(decode(t), { displayMode: true, throwOnError: true }); } catch (e) { bad++; console.log(f, "DISPLAY", e.message); } return ""; });
  rest.replace(/\$([^$]+?)\$/g, (m, t) => { n++; try { katex.renderToString(decode(t), { throwOnError: true }); } catch (e) { bad++; console.log(f, "INLINE", t, e.message); } return ""; });
  if ((rest.match(/\$/g) || []).length % 2) { bad++; console.log(f, "odd number of $"); }
  let tables = 0, cols = 0;
  for (const tm of html.matchAll(/<table class="tt">([\s\S]*?)<\/table>/g)) {
    const heads = [...tm[1].matchAll(/<th(?:\s[^>]*)?>([\s\S]*?)<\/th>/g)].map(m => m[1].trim());
    const rows = [...tm[1].matchAll(/<tr[^>]*>((?:\s*<td[\s\S]*?<\/td>)+)\s*<\/tr>/g)].map(r => [...r[1].matchAll(/<td class="([tf])[^"]*">([TF])<\/td>/g)].map(c => { if ((c[1] === "t") !== (c[2] === "T")) { bad++; console.log(f, "class/text mismatch"); } return c[2] === "T"; }));
    if (!rows.length) continue;
    tables++;
    const fns = heads.map(h => { const m = h.match(/^\$([^$]+)\$$/); if (!m) return null; try { return parse(m[1]); } catch (e) { console.log(f, "skip header", h, e.message); return null; } });
    for (const row of rows) {
      if (row.length !== heads.length) { bad++; console.log(f, "row width", row.length, heads.length); continue; }
      const env = {}; heads.forEach((h, k) => { const m = h.match(/^\$([PQR])\$$/); if (m) env[m[1]] = row[k]; });
      fns.forEach((fn, k) => { if (!fn) return; cols++; if (fn(env) !== row[k]) { bad++; console.log(f, "WRONG", heads[k], JSON.stringify(env), "written", row[k]); } });
    }
  }
  console.log(f, "math segments:", n, "| truth tables:", tables, "| cells checked:", cols);
}
console.log(bad ? "PROBLEMS: " + bad : "all checks passed");
