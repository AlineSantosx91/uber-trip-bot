"""
Versão de teste do bot que não requer API key da OpenAI.
Usa interpretação mock para testar a aplicação.

Execute da raiz do projeto: python -m tests.main_test
Ou com arquivo: python -m tests.main_test data/dados_teste.csv
"""

import sys
from pathlib import Path

import pandas as pd

from uber_trip_bot.data_loader import carregar_dados_uber, validar_dados
from uber_trip_bot.query_interpreter_mock import interpretar_pergunta_mock
from uber_trip_bot.analytics_engine import executar_query, formatar_resposta
from uber_trip_bot.chat_interface import iniciar_chat


def processar_pergunta(df: pd.DataFrame, pergunta: str) -> str:
    """
    Processa uma pergunta do usuário e retorna a resposta.
    Versão de teste que usa mock do LLM.
    """
    print("\n🔍 [DEBUG] Interpretando pergunta...")
    query = interpretar_pergunta_mock(pergunta)
    print(f"📋 [DEBUG] Query gerada: {query}")

    resultado = executar_query(df, query)
    print(f"📊 [DEBUG] Resultado: {resultado}")

    resposta = formatar_resposta(resultado, query)

    return resposta


def main() -> None:
    """Função principal que inicializa o bot em modo de teste."""
    print("\n" + "=" * 60)
    print("🧪 BOT DE ANÁLISE DE VIAGENS - MODO DE TESTE")
    print("=" * 60)
    print("⚠️  Usando interpretação simulada (sem OpenAI)")
    print("=" * 60)

    # Caminho padrão: data/dados_teste.csv a partir da raiz do projeto
    raiz = Path(__file__).resolve().parent.parent
    caminho_padrao = raiz / "data" / "dados_teste.csv"

    if len(sys.argv) > 1:
        caminho_arquivo = sys.argv[1]
    else:
        caminho_arquivo = input("\n📁 Digite o caminho do arquivo de dados: ").strip()
        if not caminho_arquivo:
            caminho_arquivo = str(caminho_padrao)
            print(f"📂 Usando arquivo padrão: {caminho_arquivo}")

    try:
        print(f"\n📂 Carregando dados de: {caminho_arquivo}")
        df = carregar_dados_uber(caminho_arquivo)
        validar_dados(df)

        print(f"✅ {len(df)} viagens carregadas com sucesso!")
        print(f"\n📊 Resumo dos dados:")
        print(f"   • Período: {df['data'].min().date()} até {df['data'].max().date()}")
        print(f"   • Total gasto: R$ {df['valor'].sum():.2f}")
        print(f"   • Média por viagem: R$ {df['valor'].mean():.2f}")

        iniciar_chat(df, processar_pergunta)

    except FileNotFoundError as e:
        print(f"❌ Erro: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Erro de validação: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
