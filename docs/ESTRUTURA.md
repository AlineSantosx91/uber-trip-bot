# 📂 Estrutura do Projeto

```
uber_trip_bot/                    # raiz do repositório
│
├── uber_trip_bot/               # 🐍 PACOTE PRINCIPAL
│   ├── __init__.py
│   ├── __main__.py               # python -m uber_trip_bot
│   ├── main.py                   # Ponto de entrada / orquestração
│   ├── data_loader.py            # Carregamento e normalização de dados
│   ├── query_interpreter.py      # Interpretação de perguntas via LLM
│   ├── query_interpreter_mock.py # Mock para testes sem API
│   ├── analytics_engine.py       # Motor de análise com pandas
│   └── chat_interface.py         # Interface CLI interativa
│
├── tests/                        # 🧪 TESTES
│   ├── __init__.py
│   ├── test_exemplo.py           # Testes unitários (padrão BDD)
│   └── main_test.py              # Bot em modo teste (sem OpenAI)
│
├── docs/                         # 📋 DOCUMENTAÇÃO
│   ├── DESIGN.md                 # Decisões de arquitetura
│   ├── ESTRUTURA.md               # Este arquivo
│   ├── EXEMPLOS.md               # Exemplos de uso detalhados
│   ├── EXPLICACAO_MOCK.md        # Explicação do mock
│   └── CONTRIBUTING.md           # Guia de contribuição
│
├── data/                         # Dados de exemplo (opcional)
│   ├── .gitkeep
│   └── dados_teste.csv
│
├── README.md                     # Documentação principal
├── requirements.txt             # Dependências Python
├── pyproject.toml                # Metadados e build
├── .env.example                  # Exemplo de variáveis de ambiente
└── .gitignore                    # Arquivos ignorados pelo Git
```

## 🔄 Fluxo de Dados

```
┌─────────────────┐
│   Usuário       │
│  (Terminal)     │
└────────┬────────┘
         │
         │ Pergunta em linguagem natural
         ▼
┌─────────────────────────────────────┐
│  main.py                            │
│  • Carrega variáveis de ambiente    │
│  • Inicializa aplicação             │
│  • Orquestra módulos                │
└────────┬────────────────────────────┘
         │
         ├──────────────────────────────────┐
         │                                  │
         ▼                                  ▼
┌──────────────────┐           ┌──────────────────────┐
│  data_loader.py  │           │  chat_interface.py   │
│  • Lê CSV/JSON   │           │  • Loop de chat      │
│  • Normaliza     │           │  • Exibe mensagens   │
│  • Valida        │           │  • Captura input     │
└──────┬───────────┘           └──────────┬───────────┘
       │                                  │
       │ DataFrame                        │ Pergunta
       │                                  │
       └──────────────┬───────────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │  query_interpreter.py    │
         │  • Monta prompt          │
         │  • Chama OpenAI          │
         │  • Valida JSON           │
         └────────┬─────────────────┘
                  │
                  │ Query estruturada (JSON)
                  ▼
         ┌───────────────────────────┐
         │  analytics_engine.py      │
         │  • Aplica filtros         │
         │  • Executa agregação      │
         │  • Formata resposta       │
         └────────┬──────────────────┘
                  │
                  │ Resposta formatada
                  ▼
         ┌────────────────────┐
         │   chat_interface    │
         │   (exibe resposta)  │
         └────────┬────────────┘
                  │
                  ▼
         ┌─────────────────┐
         │    Usuário      │
         │   (Terminal)    │
         └─────────────────┘
```

## 🎯 Responsabilidades dos Módulos

### main.py
**Responsabilidade:** Orquestração e inicialização
- Carrega variáveis de ambiente
- Solicita arquivo de dados
- Conecta os módulos
- Trata erros no nível superior

**Não faz:**
- Lógica de negócio
- Processamento de dados
- Interpretação de perguntas

---

### data_loader.py
**Responsabilidade:** Carregamento e normalização de dados
- Lê arquivos CSV/JSON
- Normaliza nomes de colunas
- Converte tipos de dados
- Valida campos obrigatórios

**Não faz:**
- Análise de dados
- Interpretação de perguntas
- Interface com usuário

---

### query_interpreter.py
**Responsabilidade:** Interpretação de perguntas usando LLM
- Monta prompt estruturado para LLM
- Comunica com API da OpenAI
- Valida resposta JSON
- Retorna query estruturada

**Não faz:**
- Análise dos dados
- Execução de filtros/agregações
- Carregamento de dados

---

### analytics_engine.py
**Responsabilidade:** Análise determinística de dados
- Aplica filtros (data, origem, destino)
- Executa agregações (count, sum, average)
- Formata respostas textuais

**Não faz:**
- Interpretação de linguagem natural
- Carregamento de dados
- Interface com usuário

---

### chat_interface.py
**Responsabilidade:** Interface CLI interativa
- Loop de chat
- Captura de input do usuário
- Exibição de mensagens
- Tratamento de comandos especiais (ajuda, sair)

**Não faz:**
- Processamento de perguntas
- Análise de dados
- Interpretação via LLM

---

## 📚 Documentação

### README.md
- Visão geral do projeto
- Instruções de instalação
- Exemplos de uso
- Como obter dados do Uber

### DESIGN.md
- Princípios aplicados (KISS, YAGNI, DRY, SOLID)
- Justificativas de decisões
- Exemplos de código
- O que NÃO foi implementado e por quê

### EXEMPLOS.md
- Exemplos detalhados de perguntas
- Queries estruturadas
- Fluxo de processamento
- Dicas de uso

### CONTRIBUTING.md
- Guia para adicionar funcionalidades
- Padrões de código
- O que evitar (anti-padrões)
- Checklist de qualidade

### ESTRUTURA.md (este arquivo)
- Estrutura do projeto
- Fluxo de dados
- Responsabilidades dos módulos

---

## 🔒 Segurança

### Arquivos sensíveis no .gitignore
```
.env              # Variáveis de ambiente (API keys)
*.csv             # Dados pessoais
*.json            # Dados pessoais
data/             # Diretório de dados
```

### Configuração via variáveis de ambiente
```
OPENAI_API_KEY    # Chave da API da OpenAI
```

---

## 🧪 Testes

### test_exemplo.py
Arquivo de referência para futuros testes seguindo:
- Padrão BDD: "Dado...Quando...Então"
- Estrutura AAA: Arrange, Act, Assert
- Um comportamento por teste
- Nomenclatura descritiva

---

## 📦 Dependências Externas

```
pandas           # Análise e manipulação de dados
openai           # Interpretação de perguntas via LLM
python-dotenv    # Carregamento de variáveis de ambiente
```

**Justificativa de cada dependência:**
- `pandas`: Essencial para análise de dados tabulares
- `openai`: Necessário para interpretação de linguagem natural
- `python-dotenv`: Padrão para gestão de configurações

**Dependências intencionalmente NÃO incluídas:**
- ❌ Framework web (não é necessário)
- ❌ ORM (dados em memória)
- ❌ Logger complexo (uso pessoal)
- ❌ Testing framework (não há demanda ainda)

---

## 🚀 Como Executar

1. **Instalação:**
```bash
cd uber_trip_bot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env com sua API key
```

2. **Testar com dados de exemplo:**
```bash
python main.py exemplo_dados.csv
```

3. **Usar com seus dados:**
```bash
python main.py caminho/para/seus/dados.csv
```

---

## 🔄 Ciclo de Vida de uma Pergunta

1. **Usuário digita:** "Quanto gastei em janeiro?"
2. **chat_interface:** Captura a pergunta
3. **main:** Processa via `processar_pergunta()`
4. **query_interpreter:** Envia ao LLM
5. **LLM retorna:**
```json
{
  "tipo_agregacao": "sum",
  "data_inicio": "2024-01-01",
  "data_fim": "2024-01-31",
  "origem": null,
  "destino": null
}
```
6. **analytics_engine:** Filtra dados entre as datas
7. **analytics_engine:** Soma os valores
8. **analytics_engine:** Formata: "O total gasto foi de R$ 92.50 entre 2024-01-01 e 2024-01-31."
9. **chat_interface:** Exibe a resposta
10. **Usuário:** Vê o resultado

---

## ✨ Destaques de Qualidade

### Seguindo Orla Code Standards

✅ **Simplicidade (KISS)**
- Código direto sem abstrações desnecessárias
- Funções puras em vez de classes complexas

✅ **YAGNI**
- Apenas funcionalidades com demanda real
- Sem código antecipado "por precaução"

✅ **DRY consciente**
- Reuso apenas de duplicação real
- Sem overengineering

✅ **Responsabilidade única (SOLID)**
- Cada módulo tem propósito claro
- Fácil de entender e manter

✅ **Nomenclatura descritiva**
- Verbos para funções
- Nomes auto-explicativos

✅ **Documentação clara**
- README completo
- Docstrings em todas as funções
- Comentários explicam "por quê"

---

## 📊 Métricas

- **Linhas de código (Python):** ~600 linhas
- **Linhas de documentação:** ~1500 linhas
- **Número de módulos:** 5
- **Dependências externas:** 3
- **Tamanho total:** ~60 KB
- **Complexidade ciclomática:** Baixa
- **Cobertura de documentação:** 100%

---

## 🎓 Aprendizados e Princípios

Este projeto é um exemplo prático de como seguir os **Orla Code Standards**:

1. **Código simples é melhor que código "elegante"**
2. **Adicione apenas o que é necessário agora**
3. **Responsabilidades claras facilitam manutenção**
4. **Documentação é tão importante quanto código**
5. **Qualidade sobre velocidade**

---

Para mais detalhes, consulte os arquivos de documentação específicos:
- [README.md](./README.md) - Guia de uso
- [DESIGN.md](./DESIGN.md) - Decisões de arquitetura
- [EXEMPLOS.md](./EXEMPLOS.md) - Exemplos práticos
- [CONTRIBUTING.md](./CONTRIBUTING.md) - Guia de contribuição
