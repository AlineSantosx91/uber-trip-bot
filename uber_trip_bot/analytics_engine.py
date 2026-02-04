"""
Módulo responsável por executar análises sobre os dados de viagens.
"""

import pandas as pd
from typing import Dict, Any, Optional, Union

# Resultado pode ser numérico (count/sum/average) ou dict com dados da primeira/última viagem
ResultadoQuery = Union[float, Dict[str, Any]]


def executar_query(df: pd.DataFrame, query: Dict[str, Any]) -> ResultadoQuery:
    """
    Executa uma query estruturada sobre os dados de viagens.

    Args:
        df: DataFrame com dados de viagens normalizados
        query: Query estruturada com filtros e tipo de agregação

    Returns:
        Resultado numérico (count/sum/average) ou dict com data/origem/destino (first/last)
    """
    df_filtrado = aplicar_filtros(df, query)
    tipo = query["tipo_agregacao"]

    if tipo == "first":
        return obter_primeira_ou_ultima_viagem(df_filtrado, "first")
    if tipo == "last":
        return obter_primeira_ou_ultima_viagem(df_filtrado, "last")

    return aplicar_agregacao(df_filtrado, tipo)


def aplicar_filtros(df: pd.DataFrame, query: Dict[str, Any]) -> pd.DataFrame:
    """
    Aplica os filtros da query sobre o DataFrame.

    Args:
        df: DataFrame original
        query: Query com os filtros

    Returns:
        DataFrame filtrado
    """
    df_filtrado = df.copy()

    # Filtro por data (só aplica se a coluna existir e tiver valores válidos)
    if "data" in df_filtrado.columns:
        if query.get("data_inicio"):
            df_filtrado = df_filtrado[
                df_filtrado["data"].notna()
                & (df_filtrado["data"] >= pd.to_datetime(query["data_inicio"]))
            ]
        if query.get("data_fim"):
            df_filtrado = df_filtrado[
                df_filtrado["data"].notna()
                & (df_filtrado["data"] <= pd.to_datetime(query["data_fim"]))
            ]

    # Filtro por origem (busca parcial, case-insensitive)
    if query.get("origem") and "origem" in df_filtrado.columns:
        df_filtrado = df_filtrado[
            df_filtrado["origem"].str.contains(
                query["origem"],
                case=False,
                na=False
            )
        ]

    # Filtro por destino (busca parcial, case-insensitive)
    if query.get("destino") and "destino" in df_filtrado.columns:
        df_filtrado = df_filtrado[
            df_filtrado["destino"].str.contains(
                query["destino"],
                case=False,
                na=False
            )
        ]

    return df_filtrado


def aplicar_agregacao(df: pd.DataFrame, tipo_agregacao: str) -> float:
    """
    Aplica a agregação numérica sobre os dados filtrados.

    Tipos "first" e "last" são tratados por obter_primeira_ou_ultima_viagem, não aqui.

    Args:
        df: DataFrame filtrado
        tipo_agregacao: "count", "sum" ou "average"

    Returns:
        Resultado numérico da agregação
    """
    if len(df) == 0:
        return 0.0

    if tipo_agregacao == "count":
        return float(len(df))

    elif tipo_agregacao == "sum":
        if "valor" not in df.columns:
            return 0.0
        return float(df["valor"].fillna(0).sum())

    elif tipo_agregacao == "average":
        if "valor" not in df.columns:
            return 0.0
        s = df["valor"].dropna()
        return float(s.mean()) if len(s) else 0.0

    else:
        raise ValueError(f"Tipo de agregação inválido: {tipo_agregacao}")


def obter_primeira_ou_ultima_viagem(
    df: pd.DataFrame, ordem: str
) -> Dict[str, Any]:
    """
    Retorna a primeira ou a última viagem (por data) do DataFrame filtrado.

    Args:
        df: DataFrame filtrado (com coluna "data" preenchida onde houver)
        ordem: "first" (menor data) ou "last" (maior data)

    Returns:
        Dict com "data", "origem", "destino", "valor" (quando existirem)
    """
    if len(df) == 0 or "data" not in df.columns:
        return {"data": None, "origem": None, "destino": None, "valor": None}

    df_com_data = df[df["data"].notna()]
    if len(df_com_data) == 0:
        return {"data": None, "origem": None, "destino": None, "valor": None}

    if ordem == "first":
        linha = df_com_data.loc[df_com_data["data"].idxmin()]
    else:
        linha = df_com_data.loc[df_com_data["data"].idxmax()]

    data = linha["data"]
    origem = _celula_para_str_ou_none(linha.get("origem"))
    destino = _celula_para_str_ou_none(linha.get("destino"))
    valor = linha.get("valor") if "valor" in df.columns else None
    if valor is not None and pd.isna(valor):
        valor = None

    return {"data": data, "origem": origem, "destino": destino, "valor": valor}


def _celula_para_str_ou_none(val: Any) -> Optional[str]:
    """Converte valor de célula (Series/pandas) para str ou None. Evita duplicação de lógica."""
    if val is None:
        return None
    try:
        if pd.isna(val):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(val, "item"):
        v = val.item()
        if v is None:
            return None
        try:
            if pd.isna(v):
                return None
        except (TypeError, ValueError):
            pass
        return str(v)
    return str(val)


def formatar_resposta(resultado: ResultadoQuery, query: Dict[str, Any]) -> str:
    """
    Formata o resultado (numérico ou dict da primeira/última viagem) em resposta textual.

    Args:
        resultado: Resultado numérico (count/sum/average) ou dict (first/last)
        query: Query original para contextualizar a resposta

    Returns:
        Resposta formatada em texto
    """
    tipo = query["tipo_agregacao"]

    if tipo == "first":
        return _formatar_primeira_ou_ultima(resultado, primeira=True)
    if tipo == "last":
        return _formatar_primeira_ou_ultima(resultado, primeira=False)

    # resultado é float
    if tipo == "count":
        resposta = f"Foram encontradas {int(resultado)} viagens"
    elif tipo == "sum":
        resposta = f"O total gasto foi de R$ {resultado:.2f}"
    elif tipo == "average":
        resposta = f"A média de gastos foi de R$ {resultado:.2f}"
    else:
        resposta = f"Resultado: {resultado}"

    # Adiciona contexto dos filtros
    filtros = []

    if query.get("origem"):
        filtros.append(f"partindo de '{query['origem']}'")

    if query.get("destino"):
        filtros.append(f"indo para '{query['destino']}'")

    if query.get("data_inicio") and query.get("data_fim"):
        filtros.append(f"entre {query['data_inicio']} e {query['data_fim']}")
    elif query.get("data_inicio"):
        filtros.append(f"a partir de {query['data_inicio']}")
    elif query.get("data_fim"):
        filtros.append(f"até {query['data_fim']}")

    if filtros:
        resposta += " " + ", ".join(filtros)

    resposta += "."

    return resposta


def _formatar_primeira_ou_ultima(
    resultado: Dict[str, Any], primeira: bool
) -> str:
    """Formata a resposta para primeira ou última viagem."""
    if not isinstance(resultado, dict):
        return "Nenhuma viagem encontrada."

    data = resultado.get("data")
    origem = resultado.get("origem")
    destino = resultado.get("destino")
    valor = resultado.get("valor")

    termo = "primeira" if primeira else "última"

    if data is None:
        return f"Sua {termo} viagem não pôde ser determinada (sem data)."
    ts = pd.Timestamp(data)
    if pd.isna(ts):
        return f"Sua {termo} viagem não pôde ser determinada (sem data)."

    data_str = ts.strftime("%d/%m/%Y")
    try:
        if hasattr(ts, "hour") and pd.notna(ts.hour):
            data_str = ts.strftime("%d/%m/%Y às %H:%M")
    except (TypeError, ValueError):
        # Formato de hora pode falhar em alguns tipos de timestamp
        pass

    partes = [f"Sua {termo} viagem foi em {data_str}"]

    if origem or destino:
        if origem and destino:
            partes.append(f"de {origem} para {destino}")
        elif origem:
            partes.append(f"de {origem}")
        else:
            partes.append(f"para {destino}")

    if valor is not None and not (hasattr(valor, "__float__") and pd.isna(valor)):
        try:
            v = float(valor)
            partes.append(f"e custou R$ {v:.2f}")
        except (TypeError, ValueError):
            pass

    return ", ".join(partes) + "."
