const PERFIS = __PERFIS__;
const norm = (s) => String(s).trim().toLowerCase();
const lista = (perfis) => {
  const ord = [...perfis].sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
  return JSON.stringify({ total: ord.length, nomes: ord.map((p) => p.nome), perfis: ord });
};
const contagem = {};
for (const p of PERFIS) {
  for (const t of new Set(p.tecnologias.map(norm))) contagem[t] = (contagem[t] || 0) + 1;
}
return JSON.stringify({ contagem });
