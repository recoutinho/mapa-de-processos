# Ficha do departamento · padrão (versão 1)

Arquivo JSON. Um por departamento. Modelo completo: `exemplos/fichas/ficha-atendimento.json`.

Campos:
- `versao` (string, "1"), `data` (AAAA-MM-DD), `empresa`, `departamento`, `responsavel` (função, sem dado sensível)
- `site`, `identidade`: `papel`, `tinta`, `fio` (cor principal), `coral` (cor de alerta), `roxo`, `nevoa`, `cinza`, `fonte_display`, `fonte_texto`, `fontes_url` (opcional)
- `historia` (texto curto), `objetivo` (texto), `meta` (texto ou vazio)
- `organograma`: `{nome, desc, filhos:[{nome, desc, cor?, filhos:[{nome}]}]}` e `ligacoes:[{de, para, rotulo, trava?}]` (passagens entre nós)
- `raias`: lista de nomes das raias do fluxo
- `etapas`: `[{id, raia (índice), col (índice), titulo ("linha 1|linha 2"), sub ("linha 1|linha 2"), trava (número ou null)}]`
- `ligacoes`: `[["A","B"], ...]` (ordem do fluxo)
- `relogio`: `{apos:"D", titulo, sub}` (opcional: regra de tempo)
- `recebe_de`: `[{de, o_que, etapa?}]`, `entrega_a`: `[{para, o_que, etapa?}]` (`etapa` = id da etapa em que chega ou de onde sai; sem ela, o mapa da empresa usa a primeira e a última)
- `nao_mapeados`: lista de departamentos citados e ainda sem ficha
- `travas`: `[{n, tipo, titulo, hoje, agente, impacto ("alto"|"médio"|"baixo"), razao}]` (`hoje` = o que a pessoa contou; `agente` = agente possível, sugestão)
- `rodape`: texto de aviso (o que ainda não dá para concluir)
- `convite`: texto do quadro final (opcional; padrão em `convite.md`)

Regras: sem salário, sem dado de cliente, sem nome sensível. Tudo inferido vai marcado como hipótese; o que a pessoa afirmou vai com as palavras dela.
