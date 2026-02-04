"""
Arquivo de exemplo de testes (não executável sem pytest instalado).

Este arquivo serve como referência de como adicionar testes no futuro,
seguindo o padrão BDD (Dado...Quando...Então) das diretrizes Orla.

Para usar:
1. Instale o pacote: pip install -e .
2. Instale pytest: pip install pytest
3. Execute: pytest tests/test_exemplo.py
"""

import pandas as pd
import pytest
from uber_trip_bot.data_loader import normalizar_dados, validar_dados
from uber_trip_bot.analytics_engine import aplicar_filtros, aplicar_agregacao, formatar_resposta


# ============================================================================
# TESTES DO MÓDULO data_loader.py
# ============================================================================

def test_dado_dataframe_com_request_time_quando_normalizar_entao_converte_para_data():
    """Testa se Request Time é normalizado para 'data'."""
    # Arrange (Dado)
    df_original = pd.DataFrame({
        "Request Time": ["2024-01-15 08:30:00"],
        "Fare Amount": [25.50]
    })

    # Act (Quando)
    df_normalizado = normalizar_dados(df_original)

    # Assert (Então)
    assert "data" in df_normalizado.columns
    assert pd.api.types.is_datetime64_any_dtype(df_normalizado["data"])


def test_dado_dataframe_com_fare_amount_quando_normalizar_entao_converte_para_valor():
    """Testa se Fare Amount é normalizado para 'valor'."""
    # Arrange (Dado)
    df_original = pd.DataFrame({
        "Date": ["2024-01-15"],
        "Fare Amount": ["R$ 25.50"]
    })

    # Act (Quando)
    df_normalizado = normalizar_dados(df_original)

    # Assert (Então)
    assert "valor" in df_normalizado.columns
    assert df_normalizado["valor"].dtype == "float64"
    assert df_normalizado["valor"].iloc[0] == 25.50


def test_dado_dataframe_sem_campos_obrigatorios_quando_validar_entao_nao_lanca_excecao():
    """Validação foi removida; export Uber pode vir sem data/valor. validar_dados não levanta erro."""
    # Arrange (Dado)
    df_sem_data_valor = pd.DataFrame({
        "origem": ["São Paulo"],
        "destino": ["Campinas"]
    })

    # Act & Assert (Quando & Então) — validar_dados é no-op, não levanta
    validar_dados(df_sem_data_valor)


def test_dado_dataframe_com_campos_obrigatorios_quando_validar_entao_nao_lanca_excecao():
    """Testa se validação aceita DataFrame com campos mínimos."""
    # Arrange (Dado)
    df_valido = pd.DataFrame({
        "data": ["2024-01-15"],
        "valor": [25.50]
    })

    # Act & Assert (Quando & Então)
    try:
        validar_dados(df_valido)
    except ValueError:
        pytest.fail("validar_dados() lançou ValueError inesperadamente")


# ============================================================================
# TESTES DO MÓDULO analytics_engine.py
# ============================================================================

def test_dado_query_com_destino_quando_aplicar_filtros_entao_filtra_corretamente():
    """Testa se filtro por destino funciona corretamente."""
    # Arrange (Dado)
    df = pd.DataFrame({
        "data": pd.to_datetime(["2024-01-15", "2024-01-16", "2024-01-17"]),
        "valor": [25.50, 18.30, 32.80],
        "destino": ["Aeroporto de Congonhas", "Rua da Consolação", "Aeroporto de Guarulhos"]
    })
    query = {
        "tipo_agregacao": "count",
        "data_inicio": None,
        "data_fim": None,
        "origem": None,
        "destino": "Aeroporto"
    }

    # Act (Quando)
    df_filtrado = aplicar_filtros(df, query)

    # Assert (Então)
    assert len(df_filtrado) == 2
    assert all("aeroporto" in destino.lower() for destino in df_filtrado["destino"])


def test_dado_query_com_datas_quando_aplicar_filtros_entao_filtra_por_periodo():
    """Testa se filtro por período funciona corretamente."""
    # Arrange (Dado)
    df = pd.DataFrame({
        "data": pd.to_datetime(["2024-01-15", "2024-02-16", "2024-03-17"]),
        "valor": [25.50, 18.30, 32.80]
    })
    query = {
        "tipo_agregacao": "count",
        "data_inicio": "2024-02-01",
        "data_fim": "2024-02-29",
        "origem": None,
        "destino": None
    }

    # Act (Quando)
    df_filtrado = aplicar_filtros(df, query)

    # Assert (Então)
    assert len(df_filtrado) == 1
    assert df_filtrado["data"].iloc[0] == pd.to_datetime("2024-02-16")


def test_dado_agregacao_count_quando_aplicar_entao_retorna_contagem():
    """Testa se agregação de contagem funciona."""
    # Arrange (Dado)
    df = pd.DataFrame({
        "data": pd.to_datetime(["2024-01-15", "2024-01-16", "2024-01-17"]),
        "valor": [25.50, 18.30, 32.80]
    })

    # Act (Quando)
    resultado = aplicar_agregacao(df, "count")

    # Assert (Então)
    assert resultado == 3.0


def test_dado_agregacao_sum_quando_aplicar_entao_retorna_soma():
    """Testa se agregação de soma funciona."""
    # Arrange (Dado)
    df = pd.DataFrame({
        "data": pd.to_datetime(["2024-01-15", "2024-01-16"]),
        "valor": [25.50, 18.30]
    })

    # Act (Quando)
    resultado = aplicar_agregacao(df, "sum")

    # Assert (Então)
    assert resultado == 43.80


def test_dado_agregacao_average_quando_aplicar_entao_retorna_media():
    """Testa se agregação de média funciona."""
    # Arrange (Dado)
    df = pd.DataFrame({
        "data": pd.to_datetime(["2024-01-15", "2024-01-16"]),
        "valor": [20.0, 30.0]
    })

    # Act (Quando)
    resultado = aplicar_agregacao(df, "average")

    # Assert (Então)
    assert resultado == 25.0


def test_dado_dataframe_vazio_quando_aplicar_agregacao_entao_retorna_zero():
    """Testa se agregação em DataFrame vazio retorna 0."""
    # Arrange (Dado)
    df_vazio = pd.DataFrame({"data": [], "valor": []})

    # Act (Quando)
    resultado_count = aplicar_agregacao(df_vazio, "count")
    resultado_sum = aplicar_agregacao(df_vazio, "sum")

    # Assert (Então)
    assert resultado_count == 0.0
    assert resultado_sum == 0.0


def test_dado_query_count_quando_formatar_resposta_entao_retorna_texto_correto():
    """Testa se formatação de resposta para count está correta."""
    # Arrange (Dado)
    resultado = 5.0
    query = {
        "tipo_agregacao": "count",
        "data_inicio": None,
        "data_fim": None,
        "origem": None,
        "destino": None
    }

    # Act (Quando)
    resposta = formatar_resposta(resultado, query)

    # Assert (Então)
    assert "5 viagens" in resposta


def test_dado_query_sum_com_destino_quando_formatar_resposta_entao_inclui_contexto():
    """Testa se formatação de resposta inclui contexto do filtro."""
    # Arrange (Dado)
    resultado = 100.50
    query = {
        "tipo_agregacao": "sum",
        "data_inicio": None,
        "data_fim": None,
        "origem": None,
        "destino": "Aeroporto"
    }

    # Act (Quando)
    resposta = formatar_resposta(resultado, query)

    # Assert (Então)
    assert "R$ 100.50" in resposta
    assert "Aeroporto" in resposta


# ============================================================================
# TESTES DE INTEGRAÇÃO (exemplo)
# ============================================================================

def test_dado_csv_exemplo_quando_processar_query_count_entao_retorna_contagem_correta():
    """Teste de integração completo (necessita data/dados_teste.csv)."""
    # Arrange (Dado)
    from pathlib import Path
    from uber_trip_bot.data_loader import carregar_dados_uber
    from uber_trip_bot.analytics_engine import executar_query

    caminho_csv = Path(__file__).resolve().parent.parent / "data" / "dados_teste.csv"
    if not caminho_csv.exists():
        pytest.skip("Arquivo data/dados_teste.csv não encontrado")

    df = carregar_dados_uber(str(caminho_csv))
    query = {
        "tipo_agregacao": "count",
        "data_inicio": None,
        "data_fim": None,
        "origem": None,
        "destino": None
    }

    # Act (Quando)
    resultado = executar_query(df, query)

    # Assert (Então)
    assert resultado == float(len(df))
