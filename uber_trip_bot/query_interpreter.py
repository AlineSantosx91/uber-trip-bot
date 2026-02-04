"""
Módulo responsável por interpretar perguntas em linguagem natural usando LLM.
"""

import json
import os
from typing import Dict, Any

import httpx
from openai import OpenAI

# Tipos de agregação aceitos (fonte única para validação e prompt)
TIPOS_AGREGACAO = ("count", "sum", "average", "first", "last")

# Cliente HTTP reutilizado; evita erro "proxies" com openai + httpx 0.28+
_http_client: httpx.Client | None = None


def _get_http_client() -> httpx.Client:
    global _http_client
    if _http_client is None:
        _http_client = httpx.Client()
    return _http_client


def interpretar_pergunta(pergunta: str) -> Dict[str, Any]:
    """
    Interpreta uma pergunta em linguagem natural e retorna uma query estruturada.

    Args:
        pergunta: Pergunta do usuário em linguagem natural

    Returns:
        Dicionário com a query estruturada contendo:
        - tipo_agregacao: "count", "sum", "average", "first" ou "last"
        - data_inicio: data inicial opcional
        - data_fim: data final opcional
        - origem: origem da viagem opcional
        - destino: destino da viagem opcional

    Raises:
        ValueError: Se a API key não estiver configurada
        Exception: Se houver erro na comunicação com o LLM
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY não configurada. "
            "Configure a variável de ambiente com sua chave da OpenAI."
        )

    client = OpenAI(api_key=api_key, http_client=_get_http_client())

    prompt = criar_prompt_interpretacao(pergunta)

    conteudo = ""
    try:
        resposta = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": "Você é um assistente que converte perguntas sobre viagens do Uber em queries estruturadas."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0,  # Queremos respostas determinísticas
        )

        conteudo = resposta.choices[0].message.content or ""
        query = json.loads(conteudo)

        return validar_query(query)

    except json.JSONDecodeError:
        raise Exception(f"Resposta do LLM não está em formato JSON válido: {conteudo!r}")
    except Exception as e:
        raise Exception(f"Erro ao interpretar pergunta: {str(e)}")


def criar_prompt_interpretacao(pergunta: str) -> str:
    """
    Cria o prompt para o LLM interpretar a pergunta.

    Args:
        pergunta: Pergunta do usuário

    Returns:
        Prompt formatado para o LLM
    """
    tipos_str = " | ".join(f'"{t}"' for t in TIPOS_AGREGACAO)
    return f"""
Analise a pergunta abaixo e retorne APENAS um JSON (sem markdown, sem explicações) com a seguinte estrutura:

{{
  "tipo_agregacao": {tipos_str},
  "data_inicio": "YYYY-MM-DD" ou null,
  "data_fim": "YYYY-MM-DD" ou null,
  "origem": "texto da origem" ou null,
  "destino": "texto do destino" ou null
}}

Regras:
- tipo_agregacao:
  - "count": contar quantas viagens (ex: "quantas viagens fiz?")
  - "sum": somar valores gastos (ex: "quanto gastei no total?")
  - "average": média de gastos (ex: "qual a média por viagem?")
  - "first": PRIMEIRA viagem — data e/ou local (ex: "quando foi minha primeira viagem?", "qual data e local da primeira viagem?", "minha primeira viagem")
  - "last": ÚLTIMA viagem — data e/ou local (ex: "quando foi minha última viagem?", "última viagem")
- Datas devem estar no formato ISO (YYYY-MM-DD)
- Interprete expressões como "mês passado", "este ano", etc.
- origem e destino devem ser textos parciais que podem ser encontrados nos endereços
- Se a informação não estiver na pergunta, use null

Pergunta: {pergunta}
"""


def validar_query(query: Dict[str, Any]) -> Dict[str, Any]:
    """
    Valida e normaliza a query estruturada retornada pelo LLM.

    Args:
        query: Query retornada pelo LLM

    Returns:
        Query validada e normalizada

    Raises:
        ValueError: Se a query estiver em formato inválido
    """
    if "tipo_agregacao" not in query:
        raise ValueError("Query inválida: campo 'tipo_agregacao' é obrigatório")

    if query["tipo_agregacao"] not in TIPOS_AGREGACAO:
        raise ValueError(
            f"tipo_agregacao inválido: {query['tipo_agregacao']}. "
            f"Use: {', '.join(TIPOS_AGREGACAO)}."
        )

    # Garante que campos opcionais existam
    campos_opcionais = ["data_inicio", "data_fim", "origem", "destino"]
    for campo in campos_opcionais:
        if campo not in query:
            query[campo] = None

    return query
