# Mapa de Processos

**Descubra onde o trabalho trava na sua empresa.** A IA entrevista cada gestor, uma pergunta por vez, e desenha o mapa: quem faz o quê, por onde o pedido passa e onde ele fica parado. Gratuito, criado pela re·co.

### [Baixar o Mapa de Processos (ZIP)](https://github.com/recoutinho/mapa-de-processos/archive/refs/heads/main.zip)

Quer testar sem instalar nada? Abra o [SKILL.md](SKILL.md), copie o texto, cole em uma conversa nova com a sua IA e escreva: "comece a entrevista do meu departamento".

![Exemplo de mapa: organograma e caminho do pedido, com os pontos onde ele trava](exemplo-mapa.png)

*Exemplo com um escritório fictício.*

**Para quem é:** empresas com mais de um departamento, como escritórios de advocacia e de contabilidade, agências, clínicas e prestadores de serviço.

## Como funciona
1. Cada gestor conversa com a IA, uma pergunta por vez (cerca de 10 minutos na versão rápida, 30 na completa).
2. Cada um recebe a ficha do seu departamento e um mapa em HTML.
3. As fichas vão para uma pasta compartilhada.
4. Uma pessoa pede para juntar tudo. Sai um mapa único da empresa, com as passagens que não batem entre departamentos.

## Como usar (escolha a sua ferramenta)

[Baixe o ZIP](https://github.com/recoutinho/mapa-de-processos/archive/refs/heads/main.zip) e descompacte.

### Claude Code
1. Na sua pasta de trabalho, crie `.claude/skills/mapa-de-processos/`.
2. Copie para dentro dela o conteúdo do ZIP.
3. Peça: "Use a skill mapa-de-processos para mapear o meu departamento". Para juntar: "Junte as fichas da pasta X".

### Codex (ChatGPT)
1. Na sua pasta de trabalho, crie `.agents/skills/mapa-de-processos/`. Para usar em qualquer pasta, crie em `~/.agents/skills/mapa-de-processos/`.
2. Copie para dentro dela o conteúdo do ZIP.
3. Abra o Codex nessa pasta e peça: "Use a skill mapa-de-processos para mapear o meu departamento". Para juntar: "Junte as fichas da pasta X".

### ChatGPT ou Claude no navegador (sem instalar nada)
1. Abra uma conversa nova.
2. Anexe o arquivo `SKILL.md` (ou cole o texto dele) e escreva: "Siga estas instruções e comece a entrevista do meu departamento".
3. A IA conduz as perguntas e entrega a ficha do departamento em texto. Guarde as fichas de cada gestor numa pasta.
4. Para juntar as fichas e gerar o mapa em HTML é preciso rodar os scripts em Python (Claude Code, Codex ou o ambiente de código da sua IA). Sem isso, anexe as fichas numa conversa e peça a junção em texto.

Os mapas usam Python 3. Conferir o desenho em imagem pede Playwright (opcional).

## Exemplo
`exemplos/fichas/` traz dois departamentos de um escritório de advocacia fictício.

```
python3 scripts/juntar_fichas.py exemplos/fichas ficha-empresa.json "Escritório fictício"
python3 scripts/gerar_mapa.py ficha-empresa.json mapa-empresa.html
```

## Cuidados
- Primeira versão, em teste. O uso no Codex e no navegador ainda está sendo validado.
- Tudo o que aparece como trava é hipótese a validar com quem faz o trabalho.
- Não coloque salário, dado de cliente nem nome sensível nas fichas.
- A skill não rastreia quem usa e não envia nada a ninguém. As respostas passam pela IA que você escolher: confira a política de dados do seu plano.

## English
Process map skill, in Portuguese: each department lead is interviewed, gets a process map, and the sheets are merged into one company map showing where work gets stuck. Created by re·co.

## Quem criou
Renata Coutinho, re·co: https://raiox.recoutinho.com.br

Licença MIT.
