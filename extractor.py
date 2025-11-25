import re
import pandas as pd

def extract():
    with open('pedido.txt', 'r', encoding='utf-8') as file:
        conteudo = file.read()

    items: list[dict] = []
    # Implementar regex para extração dos dados
    #regex_pattern: str = r'(?P<codigo>)(?P<codigo_ean>)(?P<descricao>)(?P<quantidade>)(?P<preco>)(?P<embalagem>)'

    # Implementar lógica de extração... (lógica de extração)
    match_cnpj = re.search(r'cnpj cliente:\s+([\d\.\/-]+)', conteudo)
    cnpj_cliente = match_cnpj.group(1) if match_cnpj else ''

    match_header = re.search(r'\d+\s+(?P<pedido>\d+).*?(?P<dt_entrega>\d{2}/\d{2}/\d{4})\s+(?P<condicao>\d+)', conteudo)
    numero_do_pedido = match_header.group('pedido') if match_header else ''
    data_de_entrega = match_header.group('dt_entrega') if match_header else ''
    condicao_de_pagamento = match_header.group('condicao') if match_header else ''

    posicao_inicio = conteudo.find('vlr. total')
    if posicao_inicio != -1:
        conteudo_filtrado = conteudo[posicao_inicio:]
    else:
        conteudo_filtrado = conteudo

    regex_pattern = r'(?<!\d)(?P<codigo>\d+)\s+(?:(?P<codigo_ean>\d{7,14})\s+)?(?P<descricao>.+?)\s+(?P<quantidade>[\d\.]+,\d{6})\s+(?:(?P<embalagem>\w{2})\s+)?(?P<preco>[\d\.]+,\d{6})\s+(?P<valor_total>[\d\.]+,\d{2})'
    for match in re.finditer(regex_pattern, conteudo_filtrado, re.DOTALL):
        desc_limpa = ' '.join(match.group('descricao').split())

        embalagem_capturada = match.group('embalagem')

        if not embalagem_capturada:
            resgate = re.search(r'\b(un|cx|kg|l)\b', desc_limpa, re.IGNORECASE)
            if resgate:
                embalagem_capturada = resgate.group(1)

        if not embalagem_capturada:
             embalagem_capturada = ""

        item = {
            "codigo": match.group('codigo'),
            "codigo_ean": match.group('codigo_ean') if match.group('codigo_ean') else "",
            "descricao": desc_limpa,
            "quantidade": match.group('quantidade'),
            "embalagem": embalagem_capturada,
            "preco": match.group('preco'),
            "valor_total": match.group('valor_total')
        }
        items.append(item)
    # Dataframe do pandas espera, nesse caso, receber uma lista de dicionários
    # ex.: [{"codigo": "123", "descricao": "descricao", "qty": "1", "valor": "1", "embalagem": "1"}, ...]
        df = pd.DataFrame(items)
    
    if not df.empty:
        df['cnpj_cliente'] = cnpj_cliente
        df['numero_do_pedido'] = numero_do_pedido
        df['data_de_entrega'] = data_de_entrega
        df['condicao_de_pagamento'] = condicao_de_pagamento
        
        colunas_finais = [
            'cnpj_cliente', 'numero_do_pedido', 'data_de_entrega', 'condicao_de_pagamento',
            'codigo', 'codigo_ean', 'descricao', 'quantidade', 'preco', 'valor_total', 'embalagem'
        ]
        df = df[colunas_finais]

    return df

if __name__ == '__main__':
    df = extract()
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)
    print(df)
    print(f"\nTotal de itens extraídos: {len(df)}")