const PERFIS = __PERFIS__;
const norm = (s) => String(s).trim().toLowerCase();
const lista = (perfis) => {
  const ord = [...perfis].sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
  return JSON.stringify({ total: ord.length, nomes: ord.map((p) => p.nome), perfis: ord });
};
const alvo = norm(query);
if (!alvo) return JSON.stringify({ erro: "Informe uma tecnologia." });
return lista(PERFIS.filter((p) => p.tecnologias.some((t) => norm(t) === alvo)));
