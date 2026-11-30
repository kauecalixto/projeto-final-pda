// Executa o codigo das tools do n8n (n8n/tools/*.js) contra data/casos-de-teste.json.
// Mesmo contrato que o pytest usa para a versao Python. Sai com codigo != 0 se falhar.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const perfis = readFileSync(join(raiz, "data", "perfis.json"), "utf8");
const { casos } = JSON.parse(readFileSync(join(raiz, "data", "casos-de-teste.json"), "utf8"));

// Comparacao canonica: a ordem das chaves de um objeto nao importa; a das listas importa.
const canon = (v) => JSON.stringify(v, (_k, x) =>
  x && typeof x === "object" && !Array.isArray(x) ? Object.fromEntries(Object.entries(x).sort(([a], [b]) => a.localeCompare(b))) : x);

let falhas = 0;
for (const caso of casos) {
  const corpo = readFileSync(join(raiz, "n8n", "tools", `${caso.tool}.js`), "utf8").replace("__PERFIS__", perfis);
  const fn = new Function("query", corpo);
  const saida = JSON.parse(fn(caso.entrada));
  const obtido = caso.esperado_contagem !== undefined ? saida.contagem : saida.nomes;
  const esperado = caso.esperado_contagem !== undefined ? caso.esperado_contagem : caso.esperado;
  const ok = canon(obtido) === canon(esperado);
  console.log(`${ok ? "ok  " : "FALHA"} ${caso.tool}(${JSON.stringify(caso.entrada)})`);
  if (!ok) { falhas++; console.log("   esperado:", JSON.stringify(esperado), "\n   obtido:  ", JSON.stringify(obtido)); }
}
console.log(`${casos.length - falhas}/${casos.length} casos ok`);
process.exit(falhas ? 1 : 0);
