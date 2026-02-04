# 🚗 Bot de Análise de Viagens do Uber

Bot pessoal de IA em Python que responde perguntas sobre o histórico de viagens do Uber usando dados exportados oficialmente.

## 📋 Requisitos

- Python 3.8 ou superior
- Chave de API da OpenAI
- Arquivo de dados exportado do Uber (CSV ou JSON)

## 🚀 Instalação

1. Clone ou baixe este repositório

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale o projeto em modo editável (e as dependências):
```bash
pip install -e .
```
Ou apenas as dependências: `pip install -r requirements.txt`

4. Configure a API da OpenAI:
```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione sua chave da OpenAI:
```
OPENAI_API_KEY=sk-sua-chave-aqui
```

## 📊 Como obter seus dados do Uber

1. Acesse https://myprivacy.uber.com/privacy/exploreyourdata
2. Faça login na sua conta Uber
3. Clique em "Baixar seus dados"
4. Aguarde o email com o link de download
5. Baixe e extraia o arquivo
6. Localize o arquivo de viagens (geralmente `trips.csv` ou similar)

## 💻 Como usar

Execute o bot passando o caminho do arquivo de dados:

```bash
python -m uber_trip_bot caminho/para/trips.csv
```

Ou execute sem argumentos e informe o caminho quando solicitado:

```bash
python -m uber_trip_bot
```

Para testar sem API da OpenAI (usa interpretação simulada):

```bash
python -m tests.main_test data/dados_teste.csv
```

## 💬 Exemplos de perguntas

O bot entende perguntas em linguagem natural como:

- **Contagem:**
  - "Quantas viagens fiz?"
  - "Quantas viagens fiz para o Aeroporto?"
  - "Quantas viagens fiz de São Paulo para Campinas?"

- **Valores:**
  - "Quanto gastei no total?"
  - "Quanto gastei indo para o Centro?"
  - "Qual foi o total gasto indo para o destino Paulista?"

- **Médias:**
  - "Qual foi a média de gastos por viagem?"
  - "Qual a média de gastos indo para o trabalho?"

- **Com períodos:**
  - "Quanto gastei em janeiro de 2024?"
  - "Quantas viagens fiz em 2023?"
  - "Quanto gastei entre 01/01/2024 e 31/03/2024?"

## 🏗️ Arquitetura

O projeto é organizado em pacote Python com pastas separadas:

```
uber_trip_bot/                    # raiz do repositório
├── uber_trip_bot/                 # pacote principal
│   ├── __init__.py
│   ├── __main__.py               # python -m uber_trip_bot
│   ├── main.py                   # orquestração
│   ├── data_loader.py            # carregamento e normalização
│   ├── query_interpreter.py      # interpretação via LLM
│   ├── query_interpreter_mock.py # mock para testes sem API
│   ├── analytics_engine.py       # análises com pandas
│   └── chat_interface.py         # interface CLI
├── tests/                        # testes
│   ├── test_exemplo.py
│   └── main_test.py              # bot em modo teste (sem OpenAI)
├── docs/                         # documentação
│   ├── DESIGN.md
│   ├── ESTRUTURA.md
│   ├── EXEMPLOS.md
│   └── ...
├── data/                         # dados de exemplo (opcional)
├── requirements.txt
├── pyproject.toml
└── README.md
```

### Fluxo de processamento

1. **Carregamento**: `data_loader` lê e normaliza os dados do Uber
2. **Interpretação**: `query_interpreter` envia a pergunta ao LLM e recebe um JSON estruturado
3. **Análise**: `analytics_engine` executa filtros e agregações usando pandas
4. **Resposta**: A resposta é formatada e exibida ao usuário

### Exemplo de query estruturada

Quando você pergunta: *"Quanto gastei indo para o Aeroporto em janeiro de 2024?"*

O LLM retorna:
```json
{
  "tipo_agregacao": "sum",
  "data_inicio": "2024-01-01",
  "data_fim": "2024-01-31",
  "origem": null,
  "destino": "Aeroporto"
}
```

O analytics engine então:
1. Filtra viagens entre 01/01/2024 e 31/01/2024
2. Filtra viagens cujo destino contenha "Aeroporto"
3. Soma os valores das viagens filtradas
4. Retorna: "O total gasto foi de R$ 250.50 indo para 'Aeroporto', entre 2024-01-01 e 2024-01-31."

## 🔒 Privacidade

Este é um projeto **privado e local**:
- Não envia seus dados do Uber para nenhum servidor (exceto a pergunta para a OpenAI)
- Não armazena histórico de conversas
- Os dados ficam apenas na sua máquina
- Recomenda-se adicionar `*.csv` e `*.json` no `.gitignore`

## 🛠️ Personalização

### Adicionar novos tipos de análise

Edite `uber_trip_bot/analytics_engine.py` e adicione novos tipos de agregação em `aplicar_agregacao()`.

### Usar outro modelo de LLM

Edite `uber_trip_bot/query_interpreter.py` e modifique o parâmetro `model` na chamada da OpenAI, ou adapte para usar outro provider (Anthropic, local, etc.).

### Alterar formato de resposta

Edite a função `formatar_resposta()` em `uber_trip_bot/analytics_engine.py`.

## 🐛 Resolução de problemas

### "OPENAI_API_KEY não configurada"
- Certifique-se de ter criado o arquivo `.env` com sua chave da API

### "Arquivo não encontrado"
- Verifique se o caminho do arquivo está correto
- Use caminho absoluto se houver dúvidas

### "Campos obrigatórios faltando"
- Verifique se o arquivo exportado do Uber está correto
- O arquivo deve conter ao menos colunas de data e valor

### "Resposta do LLM não está em formato JSON válido"
- Tente reformular a pergunta de forma mais clara
- Verifique sua conexão com a API da OpenAI

## 📝 Licença

Este é um projeto pessoal de uso privado, não comercial.

## 🤝 Contribuições

Este é um projeto pessoal, mas sugestões são bem-vindas!

## 📧 Suporte

Para dúvidas ou problemas, abra uma issue no repositório.
