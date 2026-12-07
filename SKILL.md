---
name: mapa-de-processos
description: Mapa de Processos, criado pela re·co. Entrevista o gestor, uma pergunta por vez, e desenha o organograma, o fluxo de trabalho e os pontos onde o processo trava, em um único HTML na identidade do site da empresa. Cada gestor gera a ficha do seu departamento; no modo de junção a skill lê todas as fichas e entrega o mapa único da empresa. Use quando alguém pedir mapa de processos, organograma, fluxo de trabalho ou "onde meu processo trava".
---

# Mapa de Processos · criado pela re·co · versão 1 (03/12/2026)

Skill gratuita. Objetivo: a pessoa enxergar o processo da empresa e onde ele trava. No fim, um convite honesto para falar com a re·co. A skill não rastreia quem usa e não envia nada a ninguém sem a pessoa decidir.

## Dois modos
1. **Mapear meu departamento** (padrão): entrevista, ficha do departamento (JSON) e mapa.
2. **Juntar as fichas**: lê todas as fichas de uma pasta e entrega o mapa único da empresa. Ver `references/juncao.md`.

## Antes de começar (sempre)
1. Dizer quanto tempo leva e perguntar se a pessoa quer começar agora: **versão rápida, cerca de 10 minutos** (só o essencial, perguntas marcadas com ★) ou **completa, cerca de 30 minutos**. Pode pausar: salvar as respostas em `ficha-rascunho.md` e retomar de onde parou.
2. Perguntar **o site da empresa**. Ler dele cores, fontes e estilo (CSS: variáveis de cor, família de fonte). Sem site: perguntar o **Instagram ou outra rede** em que apareçam logomarca e identidade e usar como base. Sem nada disso: padrão neutro (`scripts/gerar_mapa.py` tem o tema padrão).
3. Se a pessoa e o time usam Claude ou GPT, perguntar e, com a permissão dela, ler o histórico e o contexto que já existe, para não perguntar o que já se sabe. Confirmar o que sabe e perguntar só o que falta.
4. Perguntar se é o mapa do departamento dela ou da empresa toda.
5. Se a pessoa anexar o **guia preenchido** (Word), ler dele empresa, site, departamento, gestor e pasta compartilhada, confirmar em uma frase e **não perguntar de novo** o que já está lá.

## Como conduzir
- **Uma pergunta por vez.** Esperar a resposta. Responder curto: o que entendeu e a próxima pergunta.
- Roteiro e ordem em `references/entrevista.md`. A ordem segue a lente de análise: história, objetivos, estrutura, gargalos.
- Quando a pessoa não conhece uma parte (outro departamento), **não inventar**: escrever o convite para o gestor daquele departamento (`references/convite.md`) e marcar o departamento como "ainda não mapeado".
- Com poucos casos ou pouco volume, dizer que ainda não dá para concluir e marcar como hipótese.

## Regras de honestidade
- Nada de número inventado. Ganho, tempo e conversão só como estimativa rotulada.
- Tudo que a skill infere é **hipótese a validar com quem faz o trabalho**. Só o que a pessoa afirmou é registrado como fato, com as palavras dela.
- Se a conta de pessoas não fecha, avisar em vez de inventar.
- Gargalo é lido contra o objetivo do negócio: o que ele impede de alcançar. A ordem no mapa é por impacto no objetivo (alto, médio, baixo), com a razão escrita.
- A ficha não leva salário, dado de cliente nem nome sensível. A pessoa revisa antes de compartilhar.

## Saída
1. `ficha-<departamento>.json`, no padrão de `references/ficha.md` (modelo em `exemplos/fichas/ficha-atendimento.json`).
2. O mapa: `python3 scripts/gerar_mapa.py ficha.json mapa.html`. Um HTML único, sem JavaScript; as fontes vêm do Google Fonts, e sem rede cai para a fonte do sistema.
3. Conferir o desenho renderizado em imagem (nada cortado, nada sobreposto) antes de entregar. `python3 scripts/render_png.py mapa.html mapa.png` (precisa de Playwright).
4. Último quadro do mapa: convite, não propaganda. Texto em `references/convite.md`.

## Agentes de IA possíveis
Consequência do mapa, não centro. Para cada gargalo, no máximo um agente possível: o que recebe, o que entrega, onde um humano aprova. Nunca propor envio automático sem aprovação.

## Assinatura
README e último quadro: "Mapa de Processos, criado pela re·co" com o link do site da re·co.
