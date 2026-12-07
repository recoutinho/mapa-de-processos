# Modo de junção · Mapa de Processos

Para empresas com vários departamentos. Cada gestor gera a ficha do seu departamento (modo padrão) e salva em uma pasta compartilhada (Drive ou OneDrive) que fica sincronizada no computador de quem vai juntar.

## Passo a passo
1. Cada gestor roda a skill, revisa a ficha e salva `ficha-<departamento>.json` na pasta compartilhada.
2. Uma pessoa (o coordenador) abre a IA dela (Claude ou GPT) com a skill instalada e pede: "juntar as fichas da pasta X".
3. A skill roda `python3 scripts/juntar_fichas.py PASTA ficha-empresa.json "Nome da empresa"` e depois `python3 scripts/gerar_mapa.py ficha-empresa.json mapa-empresa.html`. Sem Python, a IA lê as fichas e monta a ficha da empresa seguindo `ficha.md`.
4. Conferir o mapa em imagem e entregar.

## O que a junção faz
- Usa a ficha mais recente de cada departamento (campo `data`).
- Monta um organograma único: a empresa no topo, um nó por departamento.
- Liga o fluxo entre departamentos com setas: roxa quando os dois lados registraram a passagem, tracejada em cor de alerta quando só um registrou, cinza quando falta a ficha de um deles. Cada seta tem uma letra, explicada abaixo do fluxo.
- Departamento citado por alguém e sem ficha vira nó cinza, "ainda não mapeado".
- **Divergência de passagem vira gargalo:** se o departamento A diz que entrega algo a B e B não registrou que recebe de A (ou o contrário), a skill cria um ponto de trava pedindo que os dois gestores combinem.
- Reúne os gargalos de todos os departamentos, ordena por impacto no objetivo e numera.
- Abre com os objetivos informados, segue com a estrutura única e termina nos gargalos priorizados.

## Cuidados
- A junção não decide quem tem razão numa divergência: aponta e deixa para os gestores.
- Se as fichas usam versões diferentes do padrão, avisar e pedir que o gestor refaça.
- A ficha não leva salário, dado de cliente nem nome sensível.
