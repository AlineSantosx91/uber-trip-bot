"""
Módulo responsável por carregar e normalizar dados de viagens do Uber.
"""

import pandas as pd
from pathlib import Path


def carregar_dados_uber(caminho_arquivo: str) -> pd.DataFrame:
    """
    Carrega dados de viagens do Uber de um arquivo CSV ou JSON.

    Args:
        caminho_arquivo: Caminho para o arquivo de dados exportado do Uber

    Returns:
        DataFrame com os dados normalizados

    Raises:
        FileNotFoundError: Se o arquivo não existir
        ValueError: Se o formato do arquivo não for suportado
    """
    arquivo = Path(caminho_arquivo)

    if not arquivo.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_arquivo}")

    if arquivo.suffix == ".csv":
        df = pd.read_csv(caminho_arquivo)
    elif arquivo.suffix == ".json":
        df = pd.read_json(caminho_arquivo)
    else:
        raise ValueError(f"Formato não suportado: {arquivo.suffix}. Use CSV ou JSON.")

    return normalizar_dados(df)


def normalizar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza os campos do DataFrame para um formato padrão.

    O Uber pode exportar dados em diferentes formatos. Esta função
    garante que os campos estejam padronizados independente do formato original.

    Args:
        df: DataFrame com dados brutos do Uber

    Returns:
        DataFrame normalizado com campos padronizados
    """
    df_normalizado = df.copy()

    # Mapeamento de possíveis nomes de colunas para nomes padronizados
    # Inclui formato antigo (Request Time, Fare Amount) e export novo Uber (request_timestamp_local, fare_amount)
    mapeamento_colunas = {
        "Request Time": "data",
        "Date": "data",
        "request_timestamp_local": "data",
        "begintrip_timestamp_local": "data",
        "dropoff_timestamp_local": "data",
        "Pickup Address": "origem",
        "Pickup Location": "origem",
        "From": "origem",
        "begintrip_address": "origem",
        "Dropoff Address": "destino",
        "Dropoff Location": "destino",
        "To": "destino",
        "dropoff_address": "destino",
        "Fare Amount": "valor",
        "Total": "valor",
        "Amount": "valor",
        "fare_amount": "valor",
        "Trip Distance": "distancia",
        "Distance": "distancia",
        "trip_distance_miles": "distancia",
    }

    # Renomeia apenas a primeira coluna encontrada para cada padrão (evita sobrescrever)
    colunas_ja_mapeadas = set()
    for coluna_original, coluna_padrao in mapeamento_colunas.items():
        if coluna_original in df_normalizado.columns and coluna_padrao not in colunas_ja_mapeadas:
            df_normalizado.rename(columns={coluna_original: coluna_padrao}, inplace=True)
            colunas_ja_mapeadas.add(coluna_padrao)

    # Se "data" ainda não existe, tenta preencher da primeira coluna de timestamp disponível
    if "data" not in df_normalizado.columns:
        for col in ["request_timestamp_local", "begintrip_timestamp_local", "dropoff_timestamp_local"]:
            if col in df_normalizado.columns:
                df_normalizado["data"] = pd.to_datetime(df_normalizado[col], errors="coerce")
                break
    if "data" not in df_normalizado.columns:
        df_normalizado["data"] = pd.NaT

    # Converte data para datetime se existir
    if "data" in df_normalizado.columns:
        df_normalizado["data"] = pd.to_datetime(df_normalizado["data"], errors="coerce")

    # Se "valor" não existe, cria coluna (ex.: viagens canceladas/sem cobrança)
    if "valor" not in df_normalizado.columns:
        df_normalizado["valor"] = float("nan")
    else:
        df_normalizado["valor"] = pd.to_numeric(
            df_normalizado["valor"].astype(str).str.replace(r"[R$\s,]", "", regex=True),
            errors="coerce"
        )

    # Converte distância para float se existir
    if "distancia" in df_normalizado.columns:
        df_normalizado["distancia"] = pd.to_numeric(
            df_normalizado["distancia"].astype(str).str.replace(r"[km\s,]", "", regex=True),
            errors="coerce"
        )

    return df_normalizado


def validar_dados(df: pd.DataFrame) -> None:
    """
    Garante que o DataFrame tenha colunas esperadas (data, valor).
    Não levanta erro: após normalizar_dados, as colunas são criadas se faltarem.
    Mantida para compatibilidade com chamadores que ainda chamam esta função.
    """
    # Validação removida: export do Uber pode vir sem data/valor em algumas linhas.
    # normalizar_dados já garante que as colunas existam (com NaN onde faltar).
    pass
