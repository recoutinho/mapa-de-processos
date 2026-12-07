#!/usr/bin/env python3
"""Mapa de Processos: junta as fichas de departamento de uma pasta em uma ficha única da empresa.
Uso: python3 juntar_fichas.py PASTA_COM_FICHAS ficha-empresa.json [Nome da empresa]
Depois: python3 gerar_mapa.py ficha-empresa.json mapa-empresa.html
Regras: usa a ficha mais recente de cada departamento; marca como 'ainda não mapeado' todo departamento citado
e sem ficha; transforma divergência de passagem (A diz que entrega a B, B não diz que recebe de A) em gargalo.
"""
import glob, json, os, sys

ORD = {'alto': 0, 'médio': 1, 'medio': 1, 'baixo': 2}

def norm(s): return str(s).strip().lower()

def fluxo(lista, fichas, num):
    """Uma raia por departamento, etapas ligadas e passagens entre departamentos."""
    raias = [f['departamento'] for f in lista]
    raia = {norm(d): i for i, d in enumerate(raias)}
    nos, ordem, internas = {}, {}, []
    for ri, f in enumerate(lista):
        es = sorted(f.get('etapas', []), key=lambda e: (e.get('col', 0), e.get('raia', 0)))
        for e in es:
            nid = f"{ri}:{e['id']}"
            nos[nid] = {'id': nid, 'raia': ri, 'col': e.get('col', 0), 'titulo': e['titulo'], 'sub': e.get('sub', ''),
                        'trava': num.get((f['departamento'], e.get('trava')))}
        ordem[ri] = [f"{ri}:{e['id']}" for e in es]
        internas += [(f"{ri}:{a}", f"{ri}:{b}") for a, b in f.get('ligacoes', []) if f"{ri}:{a}" in nos and f"{ri}:{b}" in nos]
    pares, nomes = {}, {}
    for f in lista:
        a = f['departamento']
        for lado, chave, itens in (('entrega', 'para', f.get('entrega_a', [])), ('recebe', 'de', f.get('recebe_de', []))):
            for x in itens:
                de, para = (a, x[chave]) if lado == 'entrega' else (x[chave], a)
                nomes.setdefault(norm(de), de); nomes.setdefault(norm(para), para)
                p = pares.setdefault((norm(de), norm(para)), {'lados': set(), 'o_que': [], 'saida': None, 'chegada': None})
                p['lados'].add(lado)
                if x.get('o_que') and x['o_que'] not in p['o_que']: p['o_que'].append(x['o_que'])
                if x.get('etapa'): p['saida' if lado == 'entrega' else 'chegada'] = x['etapa']
    # departamento citado em uma passagem e sem ficha ganha uma raia cinza
    for chave in [k for par in pares for k in par]:
        if chave not in raia:
            ri = len(raias); raia[chave] = ri; raias.append(nomes[chave])
            nid = f"{ri}:x"
            nos[nid] = {'id': nid, 'raia': ri, 'col': 0, 'titulo': 'Ainda não|mapeado', 'sub': '', 'trava': None, 'nao_mapeado': True}
            ordem[ri] = [nid]
    passagens = []
    for (de, para), p in pares.items():
        i, j = raia[de], raia[para]
        if not ordem.get(i) or not ordem.get(j) or i == j: continue
        o = f"{i}:{p['saida']}"; d = f"{j}:{p['chegada']}"
        o = o if o in nos else ordem[i][-1]
        d = d if d in nos else ordem[j][0]
        sem_ficha = de not in fichas or para not in fichas
        status = 'sem_ficha' if sem_ficha else ('confirmada' if len(p['lados']) == 2 else 'um_lado')
        passagens.append({'de': o, 'para': d, 'de_nome': raias[i], 'para_nome': raias[j],
                          'o_que': '; '.join(p['o_que']), 'status': status})
    # colunas: cada etapa fica depois do que vem antes dela; ida e volta não vira ciclo
    adj = {n: set() for n in nos}
    def alcanca(a, b):
        pilha, visto = [a], set()
        while pilha:
            x = pilha.pop()
            if x == b: return True
            if x not in visto: visto.add(x); pilha += adj[x]
        return False
    for a, b in internas + [(p['de'], p['para']) for p in passagens]:
        if not alcanca(b, a): adj[a].add(b)
    def acomodar():
        for _ in range(len(nos)):
            mudou = False
            for a in adj:
                for b in adj[a]:
                    if nos[b]['col'] <= nos[a]['col']: nos[b]['col'] = nos[a]['col'] + 1; mudou = True
            if not mudou: return
    for _ in range(len(nos)):
        acomodar()
        ocupado, choque = set(), False
        for n in sorted(nos.values(), key=lambda n: n['col']):
            while (n['raia'], n['col']) in ocupado: n['col'] += 1; choque = True
            ocupado.add((n['raia'], n['col']))
        if not choque: break
    return raias, list(nos.values()), [list(x) for x in internas], passagens

def main():
    pasta, saida = sys.argv[1], sys.argv[2]
    empresa = sys.argv[3] if len(sys.argv) > 3 else None
    fichas = {}
    for fp in glob.glob(os.path.join(pasta, '*.json')):
        try: f = json.load(open(fp, encoding='utf-8'))
        except Exception as e: print('ignorada (JSON inválido):', fp, e); continue
        if 'departamento' not in f: continue
        d = norm(f['departamento'])
        if d not in fichas or str(f.get('data', '')) > str(fichas[d].get('data', '')): fichas[d] = f
    if not fichas: sys.exit('nenhuma ficha encontrada em ' + pasta)
    lista = sorted(fichas.values(), key=lambda f: f['departamento'])
    base = lista[0]
    emp = empresa or base.get('empresa', 'Empresa')
    mapeados = {norm(f['departamento']) for f in lista}
    citados = {}
    for f in lista:
        for x in f.get('nao_mapeados', []): citados[norm(x)] = x
        for r in f.get('recebe_de', []): citados.setdefault(norm(r['de']), r['de'])
        for r in f.get('entrega_a', []): citados.setdefault(norm(r['para']), r['para'])
    nao_map = [v for k, v in citados.items() if k not in mapeados]
    # organograma: empresa com um filho por departamento
    filhos = []
    for f in lista:
        o = f.get('organograma') or {}
        filhos.append({'nome': f['departamento'], 'desc': (f.get('responsavel', '') + '. ' + (f.get('objetivo', '') or '')).strip('. '),
                       'filhos': [{'nome': c['nome']} for c in (o.get('filhos') or [])][:6]})
    for x in nao_map: filhos.append({'nome': x, 'desc': 'Ainda não mapeado.', 'nao_mapeado': True})
    # divergências de passagem
    travas = []; n = 0
    for f in lista:
        a = f['departamento']
        for e in f.get('entrega_a', []):
            b = fichas.get(norm(e['para']))
            if b is None: continue
            ok = any(norm(r['de']) == norm(a) for r in b.get('recebe_de', []))
            if not ok:
                n += 1
                travas.append({'n': 100 + n, 'tipo': 'PASSAGEM ENTRE TIMES', 'titulo': f'{a} entrega a {e["para"]}',
                               'hoje': f'{a} diz que entrega a {e["para"]} ("{e.get("o_que","")}"), mas {e["para"]} não registrou que recebe de {a}.',
                               'agente': 'Combinar entre os dois gestores o que muda de mão, em que formato e quando.',
                               'impacto': 'médio', 'razao': 'Passagem que só um lado enxerga costuma se perder.'})
        for e in f.get('recebe_de', []):
            b = fichas.get(norm(e['de']))
            if b is None: continue
            ok = any(norm(r['para']) == norm(a) for r in b.get('entrega_a', []))
            if not ok:
                n += 1
                travas.append({'n': 100 + n, 'tipo': 'PASSAGEM ENTRE TIMES', 'titulo': f'{a} recebe de {e["de"]}',
                               'hoje': f'{a} diz que recebe de {e["de"]} ("{e.get("o_que","")}"), mas {e["de"]} não registrou que entrega a {a}.',
                               'agente': 'Combinar entre os dois gestores o que muda de mão, em que formato e quando.',
                               'impacto': 'médio', 'razao': 'Passagem que só um lado enxerga costuma se perder.'})
    # travas dos departamentos, renumeradas e com a origem no título
    for f in lista:
        for t in f.get('travas', []):
            n += 1; t2 = dict(t); t2['_orig'] = (f['departamento'], t.get('n')); t2['n'] = n; t2['tipo'] = t.get('tipo', '') ; t2['titulo'] = f"{t['titulo']}|({f['departamento']})" if '|' not in t['titulo'] else t['titulo']
            travas.append(t2)
    travas.sort(key=lambda t: (ORD.get(norm(t.get('impacto', 'baixo')), 3), t['n']))
    num = {}
    for i, t in enumerate(travas, 1):
        t['n'] = i
        if '_orig' in t: num[t.pop('_orig')] = i
    raias, etapas, ligs, passagens = fluxo(lista, fichas, num)
    obj = ' | '.join(f"{f['departamento']}: {f['objetivo']}" for f in lista if f.get('objetivo'))
    emp_ficha = {
        'versao': '1', 'data': max(str(f.get('data', '')) for f in lista), 'empresa': emp, 'departamento': 'Empresa inteira',
        'site': base.get('site', ''), 'identidade': base.get('identidade', {}),
        'objetivo': 'Objetivos informados pelos departamentos.', 'meta': obj[:240],
        'titulo': f'Como o trabalho de {emp} acontece e onde ele trava',
        'titulo_organograma': 'A empresa, departamento por departamento.', 'titulo_fluxo': 'Como o trabalho passa de um departamento a outro.',
        'titulo_travas': 'Os pontos de trava da empresa, do maior para o menor impacto no objetivo.',
        'organograma': {'nome': emp, 'desc': f'{len(lista)} departamento(s) mapeado(s)' + (f', {len(nao_map)} ainda não.' if nao_map else '.'), 'filhos': filhos},
        'raias': raias, 'etapas': etapas, 'ligacoes': ligs, 'passagens': passagens, 'travas': travas, 'nao_mapeados': nao_map,
        'rodape': 'Cada departamento fala do que conhece. Divergências entre as fichas aparecem como pontos de trava e precisam ser confirmadas pelos dois gestores.',
    }
    json.dump(emp_ficha, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok:', len(lista), 'departamentos,', len(nao_map), 'não mapeados,', len(travas), 'travas ->', saida)

main()
