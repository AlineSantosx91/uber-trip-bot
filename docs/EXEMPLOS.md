# 📚 Exemplos de Funcionamento do Bot

Este documento mostra exemplos detalhados de como o bot processa perguntas e gera respostas.

## 🔄 Fluxo de Processamento

### Exemplo 1: Contagem Simples

**Pergunta do usuário:**
```
Quantas viagens fiz?
```

**Prompt enviado ao LLM:**
```
Analise a pergunta abaixo e retorne APENAS um JSON (sem markdown, sem explicações) com a seguinte estrutura:

{
  "tipo_agregacao": "count" | "sum" | "average",
  "data_inicio": "YYYY-MM-DD" ou null,
  "data_fim": "YYYY-MM-DD" ou null,
  "origem": "texto da origem" ou null,
  "destino": "texto do destino" ou null
}

Regras:
- tipo_agregacao: use "count" para contar viagens, "sum" para somar valores, "average" para calcular médias
- Datas devem estar no formato ISO (YYYY-MM-DD)
- Interprete expressões como "mês passado", "este ano", etc.
- origem e destino devem ser textos parciais que podem ser encontrados nos endereços
- Se a informação não estiver na pergunta, use null

Pergunta: Quantas viagens fiz?
```

**Query estruturada retornada pelo LLM:**
```json
{
  "tipo_agregacao": "count",
  "data_inicio": null,
  "data_fim": null,
  "origem": null,
  "destino": null
}
```

**Processamento:**
1. Sem filtros aplicados
2. Conta todas as viagens no DataFrame
3. Retorna o total

**Resposta formatada:**
```
Foram encontradas 10 viagens.
```

---

### Exemplo 2: Soma com Filtro de Destino

**Pergunta do usuário:**
```
Quanto gastei indo para o Aeroporto?
```

**Query estruturada retornada pelo LLM:**
```json
{
  "tipo_agregacao": "sum",
  "data_inicio": null,
  "data_fim": null,
  "origem": null,
  "destino": "Aeroporto"
}
```

**Processamento:**
1. Filtra viagens onde o destino contém "Aeroporto" (case-insensitive)
2. Soma os valores das viagens filtradas
3. Formata o resultado

**Resposta formatada:**
```
O total gasto foi de R$ 107.90 indo para 'Aeroporto'.
```

---

### Exemplo 3: Filtro por Origem e Destino

**Pergunta do usuário:**
```
Quantas viagens fiz da Avenida Paulista para o Centro?
```

**Query estruturada retornada pelo LLM:**
```json
{
  "tipo_agregacao": "count",
  "data_inicio": null,
  "data_fim": null,
  "origem": "Avenida Paulista",
  "destino": "Centro"
}
```

**Processamento:**
1. Filtra viagens onde origem contém "Avenida Paulista"
2. E destino contém "Centro"
3. Conta as viagens resultantes

**Resposta formatada:**
```
Foram encontradas 2 viagens partindo de 'Avenida Paulista', indo para 'Centro'.
```

---

### Exemplo 4: Filtro por Período

**Pergunta do usuário:**
```
Quanto gastei em janeiro de 2024?
```

**Query estruturada retornada pelo LLM:**
```json
{
  "tipo_agregacao": "sum",
  "data_inicio": "2024-01-01",
  "data_fim": "2024-01-31",
  "origem": null,
  "destino": null
}
```

**Processamento:**
1. Filtra viagens entre 2024-01-01 e 2024-01-31
2. Soma os valores das viagens filtradas
3. Formata o resultado com contexto do período

**Resposta formatada:**
```
O total gasto foi de R$ 92.50 entre 2024-01-01 e 2024-01-31.
```

---

### Exemplo 5: Média com Múltiplos Filtros

**Pergunta do usuário:**
```
Qual foi a média de gastos por viagem para o Aeroporto em fevereiro de 2024?
```

**Query estruturada retornada pelo LLM:**
```json
{
  "tipo_agregacao": "average",
  "data_inicio": "2024-02-01",
  "data_fim": "2024-02-29",
  "origem": null,
  "destino": "Aeroporto"
}
```

**Processamento:**
1. Filtra viagens entre 2024-02-01 e 2024-02-29
2. Filtra viagens onde destino contém "Aeroporto"
3. Calcula a média dos valores
4. Formata com todos os contextos

**Resposta formatada:**
```
A média de gastos foi de R$ 28.70 indo para 'Aeroporto', entre 2024-02-01 e 2024-02-29.
```

---

## 🎯 Tipos de Agregação

### Count (Contagem)
- **Usado para:** Contar número de viagens
- **Exemplos de perguntas:**
  - "Quantas viagens fiz?"
  - "Quantas vezes fui ao trabalho?"
  - "Quantas viagens fiz no último mês?"

### Sum (Soma)
- **Usado para:** Somar valores totais gastos
- **Exemplos de perguntas:**
  - "Quanto gastei no total?"
  - "Qual foi o total gasto indo para X?"
  - "Quanto gastei em março?"

### Average (Média)
- **Usado para:** Calcular média de gastos
- **Exemplos de perguntas:**
  - "Qual foi a média de gastos?"
  - "Quanto gasto em média por viagem?"
  - "Qual a média de gastos para o aeroporto?"

---

## 🔍 Lógica de Filtros

### Filtro de Data
- Usa operadores `>=` e `<=` com pandas
- Formato ISO: YYYY-MM-DD
- Interpreta linguagem natural (ex: "janeiro de 2024" → "2024-01-01" a "2024-01-31")

### Filtro de Origem/Destino
- Busca parcial (substring)
- Case-insensitive
- Usa `str.contains()` do pandas
- Exemplo: "Aeroporto" encontra "Aeroporto de Congonhas" e "Aeroporto de Guarulhos"

---

## 🧪 Testando o Bot

### 1. Usando os dados de exemplo

```bash
python main.py exemplo_dados.csv
```

### 2. Perguntas de teste recomendadas

Com o arquivo `exemplo_dados.csv`, tente:

1. `Quantas viagens fiz?` → Deve retornar 10
2. `Quanto gastei no total?` → Deve retornar R$ 217.50
3. `Quantas viagens fiz para o Aeroporto?` → Deve retornar 4
4. `Quanto gastei em janeiro de 2024?` → Deve retornar R$ 92.50
5. `Qual foi a média de gastos?` → Deve retornar R$ 21.75

---

## 🐛 Comportamento em Casos Especiais

### Quando não há viagens correspondentes
```
Pergunta: "Quanto gastei indo para Paris?"
Resposta: "O total gasto foi de R$ 0.00 indo para 'Paris'."
```

### Quando a pergunta é ambígua
O LLM tenta interpretar da melhor forma possível. Se falhar, uma exceção será lançada.

### Quando o campo não existe nos dados
Filtros de origem/destino são aplicados apenas se as colunas existirem no DataFrame.

---

## 💡 Dicas para Melhores Resultados

1. **Seja específico:** "Quanto gastei em janeiro?" em vez de "Quanto gastei no início do ano?"
2. **Use nomes parciais:** "Aeroporto" encontra tanto Congonhas quanto Guarulhos
3. **Datas explícitas:** "01/01/2024 a 31/01/2024" é mais preciso que "mês passado"
4. **Uma pergunta por vez:** Evite perguntas compostas como "Quanto gastei em janeiro e quantas viagens fiz?"
