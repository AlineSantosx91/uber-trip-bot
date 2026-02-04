"""
Ponto de entrada principal do bot de análise de viagens do Uber.
"""

import sys
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

from .data_loader import carregar_dados_uber, validar_dados
from .query_interpreter import interpretar_pergunta
from .analytics_engine import executar_query, formatar_resposta
from .chat_interface import iniciar_chat


def processar_pergunta(df: pd.DataFrame, pergunta: str) -> str:
    """
    Processa uma pergunta do usuário e retorna a resposta.

    Args:
        df: DataFrame com dados de viagens
        pergunta: Pergunta em linguagem natural

    Returns:
        Resposta formatada
    """
    query = interpretar_pergunta(pergunta)
    resultado = executar_query(df, query)
    resposta = formatar_resposta(resultado, query)

    return resposta


def main() -> None:
    """Função principal que inicializa o bot."""
    # Carrega variáveis de ambiente do arquivo .env
    load_dotenv()

    print("\n🔄 Inicializando bot...")

    # Solicita caminho do arquivo de dados
    if len(sys.argv) > 1:
        caminho_arquivo = sys.argv[1]
    else:
        caminho_arquivo = input("\n📁 Digite o caminho do arquivo de dados do Uber: ").strip()

    if not caminho_arquivo:
        print("❌ Erro: Caminho do arquivo não pode estar vazio.")
        sys.exit(1)

    try:
        # Carrega e valida dados
        print(f"📂 Carregando dados de: {caminho_arquivo}")
        df = carregar_dados_uber(caminho_arquivo)
        validar_dados(df)

        print(f"✅ {len(df)} viagens carregadas com sucesso!")

        # Inicia chat interativo
        iniciar_chat(df, processar_pergunta)

    except FileNotFoundError as e:
        print(f"❌ Erro: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Erro de validação: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        sys.exit(1)
