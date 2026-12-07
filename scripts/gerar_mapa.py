#!/usr/bin/env python3
"""Mapa de Processos (criado pela re·co): ficha JSON -> um HTML único com SVG inline.
Uso: python3 gerar_mapa.py ficha.json mapa.html
"""
import html, json, sys
W = 1760
PADRAO = dict(papel='#F6F6F4', tinta='#1A1A1A', fio='#2F4BA0', coral='#E5533D', roxo='#6B57D6',
              nevoa='#E4E6F0', cinza='#5E6068',
              fonte_display='Helvetica Neue, Arial, sans-serif', fonte_texto='Helvetica Neue, Arial, sans-serif', fontes_url='')
ORD = {'alto': 0, 'médio': 1, 'medio': 1, 'baixo': 2}

def esc(s): return html.escape(str(s))
def wrap(txt, n):
    out, cur = [], ''
    for w in str(txt).split(' '):
        if len(cur) + len(w) + 1 > n and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    out.append(cur); return '|'.join(out)

def gerar(f):
    junto = 'passagens' in f   # mapa da empresa: colunas mais afastadas, para caber as setas entre raias
    PASSO, BW = 200, 160
    ncols = max([e['col'] for e in f.get('etapas', [])] or [0]) + 1
    W = max(1760, 190 + ncols * PASSO + 80) if junto else 1760
    I = dict(PADRAO); I.update(f.get('identidade', {}))
    P, T, F, C, R, N, G = (I[k] for k in ('papel', 'tinta', 'fio', 'coral', 'roxo', 'nevoa', 'cinza'))
    D = 'd'; X = 't'
    def lines(txt, x, y, size, weight, fill, lh, cls=X, anchor=None, extra=''):
        o = ''
        for i, l in enumerate(str(txt).split('|')):
            a = f' text-anchor="{anchor}"' if anchor else ''
            o += f'<text x="{x}" y="{y + i * lh}" font-size="{size}" font-weight="{weight}" fill="{fill}" class="{cls}"{a}{extra}>{esc(l)}</text>'
        return o
    def box(x, y, w, h, title, sub='', stroke=F, fill='#fff', cinza=False):
        st = G if cinza else stroke
        dash = ' stroke-dasharray="7 6"' if cinza else ''
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{st}" stroke-width="2.2"{dash}/>'
        n = len(str(title).split('|'))
        s += lines(title, x + 14, y + 30, 19, 700, T, 23, D)
        if sub: s += lines(sub, x + 14, y + 30 + n * 23 + 6, 13.5, 400, G, 18, X)
        return s
    def badge(cx, cy, n):
        return (f'<circle cx="{cx}" cy="{cy}" r="16" fill="{C}"/>'
                f'<text x="{cx}" y="{cy + 6}" font-size="17" font-weight="800" fill="#fff" text-anchor="middle" class="{D}">{esc(n)}</text>')
    def tag(x, y, txt):
        return f'<text x="{x}" y="{y}" font-size="15" letter-spacing="3" font-weight="600" fill="{G}" class="{X}">{esc(txt)}</text>'
    svg = ''; y0 = 0

    # ---- objetivo
    obj_txt = wrap(f.get('objetivo', ''), 120) + ('|' + f['meta'] if f.get('meta') else '')
    nl = len(obj_txt.split('|')); oh = 64 + 30 * nl
    svg += f'<rect x="60" y="0" width="{W-120}" height="{oh}" rx="16" fill="{N}" fill-opacity=".6"/>'
    svg += f'<text x="86" y="38" font-size="13" letter-spacing="2" font-weight="700" fill="{C}" class="{X}">OBJETIVO DO NEGÓCIO</text>'
    svg += lines(obj_txt, 86, 68, 22, 600, T, 30, D)
    y0 = oh + 65

    # ---- 1 organograma
    org = f.get('organograma')
    if org:
        svg += tag(60, y0, '1 · QUEM FAZ O QUÊ')
        svg += f'<text x="60" y="{y0+44}" font-size="38" font-weight="700" fill="{T}" class="{D}">{esc(f.get("titulo_organograma","Estrutura atual"))}</text>'
        ry = y0 + 80
        svg += box(W/2 - 190, ry, 380, 96, org['nome'], wrap(org.get('desc', ''), 44), stroke=T)
        kids = org.get('filhos', [])
        n = max(1, len(kids)); gap = 320 if (org.get('ligacoes') and n <= 3) else 30
        cw = min(520, int((W - 120 - gap * (n - 1)) / n))
        total = n * cw + gap * (n - 1); sx = (W - total) / 2
        ky = ry + 96 + 70
        svg += f'<path d="M{W/2} {ry+96} V{ky-34} H{sx+cw/2} M{W/2} {ky-34} H{sx+total-cw/2}" stroke="{F}" stroke-width="2.2" fill="none"/>'
        pos = {}
        maxbottom = ky
        for i, k in enumerate(kids):
            x = sx + i * (cw + gap)
            nm = k['nome']; pos[nm] = (x, ky, cw)
            svg += f'<path d="M{x+cw/2} {ky-34} V{ky}" stroke="{F}" stroke-width="2.2" fill="none"/>'
            sub = wrap(k.get('desc', ''), max(18, int((cw - 28) / 7.3)))
            h = 30 + 23 * len(nm.split('|')) + 6 + 18 * len(sub.split('|')) + 16
            h = max(h, 100)
            svg += box(x, ky, cw, h, nm, sub, stroke=k.get('cor', F), cinza=bool(k.get('nao_mapeado')))
            pos[nm] = (x, ky, cw, h)
            cy = ky + h + 14; cx = x
            for c in k.get('filhos', []):
                cwid = len(c['nome']) * 9 + 34
                if cx + cwid > x + cw and cx > x: cx = x; cy += 42
                svg += f'<rect x="{cx}" y="{cy}" width="{cwid}" height="34" rx="17" fill="{N}"/><text x="{cx+17}" y="{cy+23}" font-size="15" fill="{T}" class="{X}" font-weight="500">{esc(c["nome"])}</text>'
                cx += cwid + 8
            if k.get('filhos'): cy += 42
            maxbottom = max(maxbottom, cy)
        for l in org.get('ligacoes', []):
            a, b = pos.get(l['de']), pos.get(l['para'])
            if not a or not b: continue
            ya = a[1] + a[3] / 2
            x1 = a[0] + a[2] if a[0] < b[0] else a[0]; x2 = b[0] if a[0] < b[0] else b[0] + b[2]
            svg += f'<path d="M{x1} {ya} H{x2}" stroke="{C}" stroke-width="3" stroke-dasharray="9 7" fill="none"/>'
            mx = (x1 + x2) / 2
            if l.get('rotulo'):
                svg += f'<rect x="{mx-118}" y="{ya-28}" width="236" height="56" rx="10" fill="{P}"/>'
                svg += lines(l['rotulo'], mx, ya - 6, 14.5, 500, C, 18, X, anchor='middle')
            if l.get('trava'): svg += badge(x2 - 16 if a[0] < b[0] else x2 + 16, ya, l['trava'])
        y0 = maxbottom + 50

    # ---- 2 fluxo
    et = f.get('etapas', [])
    if et:
        raias = f.get('raias', ['Etapas'])
        svg += tag(60, y0, '2 · O CAMINHO DO TRABALHO')
        svg += f'<text x="60" y="{y0+44}" font-size="38" font-weight="700" fill="{T}" class="{D}">{esc(f.get("titulo_fluxo","Da entrada à entrega"))}</text>'
        LH = 160; VAO = 44 if junto else 20; ALT = 46 if junto else 34; top = y0 + 80
        ncol = max(e['col'] for e in et) + 1
        step = PASSO if junto else min(172, (W - 260) / ncol); bw = BW if junto else step - 12; bh = 104
        for i, nme in enumerate(raias):
            ly = top + i * (LH + VAO)
            svg += f'<rect x="40" y="{ly}" width="{W-80}" height="{LH}" rx="14" fill="{N}" fill-opacity=".45"/>'
            svg += f'<text x="62" y="{ly+34}" font-size="14" letter-spacing="2.5" font-weight="700" fill="{G}" class="{X}">{esc(nme.upper())}</text>'
        co = {}
        for e in et:
            x = 190 + e['col'] * step; y = top + e['raia'] * (LH + VAO) + ALT
            sub = e.get('sub', ''); h = bh + (8 if '|' in sub else 0)
            co[e['id']] = (x, y, bw, h); svg += box(x, y, bw, h, e['titulo'], sub, cinza=bool(e.get('nao_mapeado')))
        for a, b in f.get('ligacoes', []):
            if a not in co or b not in co: continue
            ax, ay, aw, ah = co[a]; bx, by, bw2, bh2 = co[b]
            arrow = f'fill="{F}"'
            if ay == by:
                svg += f'<path d="M{ax+aw} {ay+ah/2} H{bx}" stroke="{F}" stroke-width="2.2" fill="none"/><path d="M{bx} {ay+ah/2} l-11 -6 v12z" {arrow}/>'
            else:
                x1, y1 = ax + aw, ay + ah / 2; xe = bx + bw2 / 2
                if by > ay:
                    svg += f'<path d="M{x1} {y1} H{xe} V{by}" stroke="{F}" stroke-width="2.2" fill="none"/><path d="M{xe} {by} l-6 -11 h12z" {arrow}/>'
                else:
                    svg += f'<path d="M{x1} {y1} H{xe} V{by+bh2}" stroke="{F}" stroke-width="2.2" fill="none"/><path d="M{xe} {by+bh2} l-6 11 h12z" {arrow}/>'
        rel = f.get('relogio')
        if rel and rel.get('apos') in co:
            ax, ay, aw, ah = co[rel['apos']]; px = ax + aw + 22
            svg += f'<path d="M{ax+aw} {ay+52} H{px}" stroke="{C}" stroke-width="2.2" stroke-dasharray="6 5"/>'
            svg += f'<rect x="{px}" y="{ay+22}" width="300" height="62" rx="16" fill="{C}"/>'
            svg += lines(rel['titulo'], px + 150, ay + 48, 16, 700, '#fff', 20, D, anchor='middle')
            svg += lines(rel.get('sub', ''), px + 150, ay + 70, 14, 400, '#fff', 18, X, anchor='middle')
        passagens = f.get('passagens', [])
        estilo = {'confirmada': (R, '', 'registrada pelos dois'), 'um_lado': (C, '9 6', 'só um lado registrou'),
                  'sem_ficha': (G, '4 6', 'um dos lados ainda não tem ficha')}
        legenda = []
        for k, p in enumerate(passagens):
            if p['de'] not in co or p['para'] not in co: continue
            ax, ay, aw, ah = co[p['de']]; bx, by, _, bh2 = co[p['para']]
            cor, dash, txt = estilo[p['status']]
            letra = chr(65 + len(legenda) % 26)
            d = (k % 4) * 4
            y1 = ay + ah / 2 + 10 + d; y2 = by + bh2 / 2 - 10 - d
            gy = by - ALT - VAO / 2 - 6 + d if by > ay else by - ALT + LH + VAO / 2 - 6 + d
            x1 = ax + aw + 10 + d; x2 = bx - 24 + d
            svg += f'<path d="M{ax+aw} {y1} H{x1} V{gy} H{x2} V{y2} H{bx}" stroke="{cor}" stroke-width="2.6" stroke-dasharray="{dash}" fill="none"/><path d="M{bx} {y2} l-11 -6 v12z" fill="{cor}"/>'
            mx, my = x2, (gy + y2) / 2   # letra junto ao destino, para não empilhar
            svg += f'<circle cx="{mx}" cy="{my}" r="12" fill="{cor}"/><text x="{mx}" y="{my+5}" font-size="13" font-weight="800" fill="#fff" text-anchor="middle" class="{D}">{letra}</text>'
            legenda.append((letra, cor, f"{p['de_nome']} → {p['para_nome']}: {p['o_que'] or 'não informado'} ({txt})"))
        for e in et:
            if e.get('trava'):
                x, y, w, h = co[e['id']]; svg += badge(x + w - 6, y - 4, e['trava'])
        y0 = top + len(raias) * (LH + VAO) + 20
        if legenda:
            svg += tag(60, y0, 'O QUE PASSA DE UM DEPARTAMENTO A OUTRO'); y0 += 32
            for letra, cor, linha in legenda:
                svg += f'<circle cx="72" cy="{y0-5}" r="12" fill="{cor}"/><text x="72" y="{y0}" font-size="13" font-weight="800" fill="#fff" text-anchor="middle" class="{D}">{letra}</text>'
                partes = wrap(linha, 170)
                svg += lines(partes, 96, y0, 17, 500, T, 24)
                y0 += 24 * len(partes.split('|')) + 8
        y0 += 20

    # ---- 3 travas
    tr = sorted(f.get('travas', []), key=lambda t: (ORD.get(str(t.get('impacto', 'baixo')).lower(), 3), t['n']))
    if tr:
        svg += tag(60, y0, '3 · ONDE TRAVA')
        svg += f'<text x="60" y="{y0+44}" font-size="38" font-weight="700" fill="{T}" class="{D}">{esc(f.get("titulo_travas","Os pontos de trava, do maior para o menor impacto no objetivo"))}</text>'
        per = 5; cw = 316; cg = 20
        rows = [tr[i:i + per] for i in range(0, len(tr), per)]
        ch = 520; yy = y0 + 80
        for r in rows:
            for i, t in enumerate(r):
                x = 60 + i * (cw + cg)
                svg += f'<rect x="{x}" y="{yy}" width="{cw}" height="{ch}" rx="16" fill="#fff" stroke="{C}" stroke-width="2.2"/>'
                svg += badge(x + 34, yy + 36, t['n'])
                svg += f'<text x="{x+62}" y="{yy+41}" font-size="13" letter-spacing="1.6" font-weight="700" fill="{C}" class="{X}">{esc(t.get("tipo",""))}</text>'
                svg += lines(t['titulo'] if '|' in t['titulo'] else wrap(t['titulo'], 20), x + 22, yy + 88, 24, 700, T, 28, D)
                svg += f'<text x="{x+22}" y="{yy+150}" font-size="12.5" letter-spacing="1.4" font-weight="700" fill="{G}" class="{X}">O QUE FOI CONTADO</text>'
                svg += lines(wrap(t.get('hoje', ''), 34), x + 22, yy + 174, 16, 400, T, 22)
                svg += f'<line x1="{x+22}" y1="{yy+272}" x2="{x+cw-22}" y2="{yy+272}" stroke="{T}" stroke-opacity=".12"/>'
                svg += f'<text x="{x+22}" y="{yy+296}" font-size="12.5" letter-spacing="1.4" font-weight="700" fill="{F}" class="{X}">AGENTE POSSÍVEL</text>'
                svg += lines(wrap(t.get('agente', ''), 34), x + 22, yy + 320, 16, 500, T, 22)
                svg += f'<text x="{x+22}" y="{yy+410}" font-size="12.5" letter-spacing="1.4" font-weight="700" fill="{G}" class="{X}">IMPACTO NO OBJETIVO: {esc(str(t.get("impacto","")).upper())}</text>'
                svg += lines(wrap(t.get('razao', ''), 38), x + 22, yy + 432, 14, 400, G, 19)
                svg += f'<text x="{x+22}" y="{yy+ch-16}" font-size="13" fill="{G}" class="{X}" font-style="italic">Hipótese a validar</text>'
            yy += ch + 20
        y0 = yy + 10

    # ---- rodapé
    nm = [d for d in f.get('nao_mapeados', [])]
    nota = f.get('rodape', '')
    if nm: nota += ('|' if nota else '') + 'Ainda não mapeados: ' + ', '.join(nm) + '.'
    if nota:
        n = len(nota.split('|'))
        svg += f'<rect x="60" y="{y0}" width="{W-120}" height="{34+n*28}" rx="14" fill="{N}" fill-opacity=".6"/>'
        svg += lines(nota, 84, y0 + 36, 17, 500, T, 28); y0 += 34 + n * 28 + 24
    conv = f.get('convite') or 'Você acabou de ver o seu processo desenhado. O que ele significa para o seu negócio e por onde começar é outra conversa. Se quiser, a re·co lê esse mapa com você.'
    link = f.get('convite_link', 'raiox.recoutinho.com.br')
    svg += f'<rect x="60" y="{y0}" width="{W-120}" height="120" rx="16" fill="{T}"/>'
    svg += lines(wrap(conv, 120), 90, y0 + 44, 20, 500, '#fff', 28, D)
    svg += f'<text x="90" y="{y0+100}" font-size="16" font-weight="700" fill="{C}" class="{X}">{esc(link)}</text>'
    svg += f'<text x="{W-90}" y="{y0+100}" font-size="14" fill="#fff" fill-opacity=".7" text-anchor="end" class="{X}">Mapa de Processos, criado pela re·co</text>'
    TOT = y0 + 170

    fonts = f'<link rel="stylesheet" href="{esc(I["fontes_url"])}">' if I.get('fontes_url') else ''
    emp = esc(f.get('empresa', 'Empresa'))
    titulo = esc(f.get('titulo', f'Como o trabalho de {f.get("empresa","")} acontece e onde ele trava'))
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Mapa de Processos · {emp}</title>
{fonts}<style>html,body{{margin:0;background:{P};color:{T}}}
.top{{max-width:{W}px;margin:0 auto;padding:56px 60px 0;box-sizing:border-box;display:flex;justify-content:space-between;align-items:flex-end}}
.mark{{font-family:{I['fonte_display']};font-weight:800;font-size:34px}}
h1{{font-family:{I['fonte_display']};font-size:60px;line-height:1.04;margin:22px 0 10px;letter-spacing:-1.2px}}
.sub{{font-family:{I['fonte_texto']};font-size:20px;color:{G};max-width:980px;line-height:1.4}}
.meta{{font-family:{I['fonte_texto']};font-size:15px;color:{G};text-align:right;line-height:1.5}}
.wrap{{max-width:{W}px;margin:0 auto;padding:0 60px 34px;box-sizing:border-box}}
svg{{display:block;margin:0 auto;max-width:100%;height:auto}}
.d{{font-family:{I['fonte_display']}}}.t{{font-family:{I['fonte_texto']}}}</style></head><body>
<div class="top"><div class="mark">{emp}</div><div class="meta">Mapa de Processos<br>{esc(f.get('departamento',''))} · {esc(f.get('data',''))}<br>{esc('Identidade lida de ' + f['site'] if f.get('site') else '')}</div></div>
<div class="wrap"><h1>{titulo}</h1><div class="sub">Tudo o que está marcado em cor de alerta é hipótese a validar com quem faz o trabalho.</div></div>
<svg viewBox="0 0 {W} {TOT}" width="{W}" height="{TOT}" role="img" aria-label="Mapa de processos de {emp}">{svg}</svg>
<div style="height:60px"></div></body></html>'''

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit('uso: gerar_mapa.py ficha.json mapa.html')
    ficha = json.load(open(sys.argv[1], encoding='utf-8'))
    open(sys.argv[2], 'w', encoding='utf-8').write(gerar(ficha))
    print('ok', sys.argv[2])
