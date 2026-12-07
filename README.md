# Mapa de Processos

Organograma, fluxo de trabalho e pontos onde o processo trava. Criado pela re·co.

Para empresas com mais de um departamento: escritórios de advocacia, de contabilidade, agências, clínicas, prestadores de serviço e outros.

## Como funciona
1. Cada gestor conversa com a IA, uma pergunta por vez (cerca de 10 minutos na versão rápida, 30 na completa).
2. Cada um recebe a ficha do seu departamento e um mapa em HTML.
3. As fichas vão para uma pasta compartilhada.
4. Uma pessoa pede para juntar tudo. Sai um mapa único da empresa, com as passagens que não batem entre departamentos.

## Instalar no Claude Code
1. Na sua pasta de trabalho, crie `.claude/skills/mapa-de-processos/`.
2. Copie para dentro dela o conteúdo deste repositório (botão Code, Download ZIP).
3. Peça: "Use a skill mapa-de-processos para mapear o meu departamento". Para juntar: "Junte as fichas da pasta X".

Os mapas usam Python 3. Conferir o desenho em imagem pede Playwright (opcional).

## Exemplo
`exemplos/fichas/` traz dois departamentos de um escritório de advocacia fictício.

```
python3 scripts/juntar_fichas.py exemplos/fichas ficha-empresa.json "Escritório fictício"
python3 scripts/gerar_mapa.py ficha-empresa.json mapa-empresa.html
```

## Cuidados
- Primeira versão, em teste.
- Tudo o que aparece como trava é hipótese a validar com quem faz o trabalho.
- Não coloque salário, dado de cliente nem nome sensível nas fichas.
- A skill não rastreia quem usa e não envia nada a ninguém. As respostas passam pela IA que você escolher: confira a política de dados do seu plano.

## English
Process map skill, in Portuguese: each department lead is interviewed, gets a process map, and the sheets are merged into one company map showing where work gets stuck. Created by re·co.

## Quem criou
Renata Coutinho, re·co: https://raiox.recoutinho.com.br

Licença MIT.
