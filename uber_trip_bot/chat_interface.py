"""
Módulo responsável pela interface de chat via terminal (CLI).
"""

import pandas as pd
from typing import Callable


def iniciar_chat(df: pd.DataFrame, processar_pergunta: Callable[[pd.DataFrame, str], str]) -> None:
    """
    Inicia o loop de chat interativo no terminal.

    Args:
        df: DataFrame com dados de viagens carregados
        processar_pergunta: Função que processa uma pergunta e retorna a resposta
    """
    exibir_boas_vindas()
    exibir_exemplos()

    while True:
        try:
            pergunta = input("\n💬 Sua pergunta (ou 'sair' para encerrar): ").strip()

            if not pergunta:
                continue

            if pergunta.lower() in ["sair", "exit", "quit"]:
                print("\n👋 Até logo!")
                break

            if pergunta.lower() in ["ajuda", "help", "exemplos"]:
                exibir_exemplos()
                continue

            resposta = processar_pergunta(df, pergunta)
            print(f"\n✅ {resposta}")

        except KeyboardInterrupt:
            print("\n\n👋 Até logo!")
            break
        except Exception as e:
            print(f"\n❌ Erro: {str(e)}")


def exibir_boas_vindas() -> None:
    """Exibe mensagem de boas-vindas."""
    print("\n" + "=" * 60)
    print("🚗 BOT DE ANÁLISE DE VIAGENS DO UBER")
    print("=" * 60)
    print("\nFaça perguntas sobre suas viagens em linguagem natural!")
    print("Digite 'ajuda' para ver exemplos ou 'sair' para encerrar.")


def exibir_exemplos() -> None:
    """Exibe exemplos de perguntas que o bot pode responder."""
    print("\n📋 Exemplos de perguntas:")
    print("  • Quantas viagens fiz?")
    print("  • Quanto gastei no total?")
    print("  • Qual foi a média de gastos por viagem?")
    print("  • Quantas viagens fiz para o Aeroporto?")
    print("  • Quanto gastei indo para o Centro?")
    print("  • Quantas viagens fiz de São Paulo para Campinas?")
    print("  • Quanto gastei em janeiro de 2024?")
    print("  • Quando foi minha primeira viagem?")
    print("  • Quando foi minha última viagem?")
