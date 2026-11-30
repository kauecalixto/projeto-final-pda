const PERFIS = __PERFIS__;
const norm = (s) => String(s).trim().toLowerCase();
const lista = (perfis) => {
  const ord = [...perfis].sort((a, b) => a.nome.localeCompare(b.nome, "pt-BR"));
  return JSON.stringify({ total: ord.length, nomes: ord.map((p) => p.nome), perfis: ord });
};
const alvo = norm(query);
if (!alvo) return JSON.stringify({ erro: "Informe um trecho do nome." });
return lista(PERFIS.filter((p) => norm(p.nome).includes(alvo)));
