const PERFIS = __PERFIS__;
const norm = (s) => String(s).trim().toLowerCase();
const lista = (perfis) => {
  const ord = [...perfis].sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
  return JSON.stringify({ total: ord.length, nomes: ord.map((p) => p.nome), perfis: ord });
};
const alvos = String(query).split(",").map(norm).filter(Boolean);
if (alvos.length === 0) return JSON.stringify({ erro: "Informe tecnologias separadas por virgula." });
return lista(PERFIS.filter((p) => alvos.every((a) => p.tecnologias.map(norm).includes(a))));
