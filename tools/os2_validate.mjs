// Valida, com os esquemas do próprio servidor OpenSubtitles 2.0, os pedidos que o Legendário envia ao conector
// e as respostas simuladas nos testes (gravados pelo tests/t24.py com a variável OS_DUMP).
//
// Preparação (uma vez):
//   git clone https://github.com/opensubtitles/mcp.opensubtitles.com
//   cd mcp.opensubtitles.com && npm ci && npm run build
// Uso:
//   OS_MCP_DIR=<pasta do clone> node tools/os2_validate.mjs <dump.jsonl>
//   OS_MCP_DIR=<pasta do clone> node tools/os2_validate.mjs --args '{"query":"Chicago Fire","languages":["pt-PT"]}'
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { join } from "node:path";

const dir = process.env.OS_MCP_DIR;
if (!dir) {
  console.error("Defina OS_MCP_DIR com a pasta do clone compilado de opensubtitles/mcp.opensubtitles.com.");
  process.exit(2);
}
const load = (f) => import(pathToFileURL(join(dir, "dist", "tools", f)).href);
const { SearchInput, SearchOutput } = await load("search-subtitles.js");
const { DownloadInput, DownloadOutput } = await load("download-subtitle.js");
const issues = (r) => r.error.issues.slice(0, 5).map((i) => `${i.path.join(".") || "(raiz)"}: ${i.message}`).join("; ");

if (process.argv[2] === "--args") {
  const r = SearchInput.safeParse(JSON.parse(process.argv[3]));
  console.log(r.success ? "aceites pelo servidor 2.0" : `REJEITADOS pelo servidor 2.0: ${issues(r)}`);
  process.exit(r.success ? 0 : 1);
}

const lines = readFileSync(process.argv[2], "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const SCHEMAS = { search_subtitles: [SearchInput, SearchOutput], download_subtitle: [DownloadInput, DownloadOutput] };
let ok = 0;
let bad = 0;
for (const x of lines) {
  const pair = SCHEMAS[x.tool];
  if (!pair) { bad++; console.log("ferramenta desconhecida:", x.tool); continue; }
  const ri = pair[0].safeParse(x.args);
  if (ri.success) ok++;
  else { bad++; console.log("ARGUMENTOS INVÁLIDOS", x.tool, JSON.stringify(x.args), "—", issues(ri)); }
  if (x.out) {
    const ro = pair[1].safeParse(x.out);
    if (ro.success) ok++;
    else { bad++; console.log("RESPOSTA SIMULADA FORA DO ESQUEMA", x.tool, "—", issues(ro)); }
  }
}
console.log(`pedidos: ${lines.length} · validações: ${ok} ok, ${bad} com problemas`);
process.exit(bad ? 1 : 0);
