"""
Módulo de teste que simula a interpretação de perguntas sem usar LLM.
Usado apenas para testes quando não há API key configurada.
"""

import re
from typing import Dict, Any
from datetime import datetime


def interpretar_pergunta_mock(pergunta: str) -> Dict[str, Any]:
    """
    Simula a interpretação de perguntas sem usar LLM.
    Útil para testes sem API key.

    Args:
        pergunta: Pergunta do usuário em linguagem natural

    Returns:
        Dicionário com a query estruturada
    """
    pergunta_lower = pergunta.lower()

    # Determina o tipo de agregação
    tipo_agregacao = "count"
    if any(palavra in pergunta_lower for palavra in ["primeira", "primeiro", "inicial", "quando foi minha primeira"]):
        tipo_agregacao = "first"
    elif any(palavra in pergunta_lower for palavra in ["última", "ultima", "último", "ultimo", "quando foi minha última", "quando foi minha ultima"]):
        tipo_agregacao = "last"
    elif any(palavra in pergunta_lower for palavra in ["quanto", "total", "gastei", "gasto"]):
        tipo_agregacao = "sum"
    elif any(palavra in pergunta_lower for palavra in ["média", "media", "médio", "medio"]):
        tipo_agregacao = "average"
    elif any(palavra in pergunta_lower for palavra in ["quantas", "quantos"]):
        tipo_agregacao = "count"

    # Extrai origem
    origem = None
    if "de " in pergunta_lower or "da " in pergunta_lower or "partindo" in pergunta_lower:
        # Tenta extrair origem após "de" ou "da" (excluindo datas)
        match = re.search(r'\b(?:de|da)\s+([^para]+?)(?:\s+para|\s+até|$)', pergunta_lower)
        if match:
            possivel_origem = match.group(1).strip()
            # Ignora se for parte de uma expressão de data
            if not any(mes in possivel_origem for mes in ["janeiro", "fevereiro", "março", "marco", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]):
                if not re.search(r'\d{4}', possivel_origem):  # Ignora se contém ano
                    origem = possivel_origem

    # Extrai destino
    destino = None
    if "para" in pergunta_lower or "até" in pergunta_lower or "indo" in pergunta_lower:
        # Lista de destinos comuns para reconhecer
        destinos_comuns = ["aeroporto", "centro", "paulista", "shopping", "trabalho",
                          "casa", "guarulhos", "congonhas", "jardins", "vila madalena",
                          "pinheiros", "moema", "itaim"]

        for dest in destinos_comuns:
            if dest in pergunta_lower:
                destino = dest.capitalize()
                break

        # Se não encontrou, tenta extrair após "para" ou "indo"
        if not destino:
            match = re.search(r'\b(?:para|até|indo para|ao)\s+(?:o\s+)?([a-záàâãéèêíïóôõöúçñ\s]+?)(?:\?|$|em|entre)', pergunta_lower)
            if match:
                destino = match.group(1).strip()

    # Extrai datas
    data_inicio = None
    data_fim = None

    # Meses
    meses = {
        "janeiro": "01", "fevereiro": "02", "março": "03", "marco": "03",
        "abril": "04", "maio": "05", "junho": "06",
        "julho": "07", "agosto": "08", "setembro": "09",
        "outubro": "10", "novembro": "11", "dezembro": "12"
    }

    # Procura por mês
    for mes_nome, mes_num in meses.items():
        if mes_nome in pergunta_lower:
            # Procura ano
            ano_match = re.search(r'20\d{2}', pergunta)
            ano = ano_match.group(0) if ano_match else "2024"

            data_inicio = f"{ano}-{mes_num}-01"

            # Último dia do mês
            if mes_num in ["01", "03", "05", "07", "08", "10", "12"]:
                ultimo_dia = "31"
            elif mes_num == "02":
                ultimo_dia = "29" if int(ano) % 4 == 0 else "28"
            else:
                ultimo_dia = "30"

            data_fim = f"{ano}-{mes_num}-{ultimo_dia}"
            break

    # Procura por ano
    if not data_inicio and re.search(r'\b20\d{2}\b', pergunta):
        ano = re.search(r'\b(20\d{2})\b', pergunta).group(1)
        data_inicio = f"{ano}-01-01"
        data_fim = f"{ano}-12-31"

    # Procura por datas específicas (formato DD/MM/YYYY ou YYYY-MM-DD)
    datas = re.findall(r'\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2}', pergunta)
    if len(datas) >= 1:
        data_inicio = converter_data(datas[0])
    if len(datas) >= 2:
        data_fim = converter_data(datas[1])

    query = {
        "tipo_agregacao": tipo_agregacao,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "origem": origem,
        "destino": destino
    }

    return query


def converter_data(data_str: str) -> str:
    """
    Converte data para formato ISO (YYYY-MM-DD).

    Args:
        data_str: Data em formato DD/MM/YYYY ou YYYY-MM-DD

    Returns:
        Data em formato ISO (YYYY-MM-DD)
    """
    if "/" in data_str:
        dia, mes, ano = data_str.split("/")
        return f"{ano}-{mes}-{dia}"
    return data_str
