# 🎨 Decisões de Design e Arquitetura

Este documento explica as decisões de design tomadas no desenvolvimento do bot, seguindo as **Diretrizes Orla Code Standards**.

## 📐 Princípios Aplicados

### 1. KISS (Keep It Simple, Stupid)

**Decisão:** Código direto e simples, sem abstrações desnecessárias.

**Aplicações práticas:**
- Funções simples em vez de classes complexas quando não há estado a gerenciar
- Módulos organizados por funcionalidade, não por padrões de design
- Sem uso de frameworks pesados (Flask, FastAPI) para uma CLI simples
- Processamento sequencial claro: pergunta → interpretação → análise → resposta

**Exemplo:**
```python
# ✅ Simples e direto
def aplicar_agregacao(df: pd.DataFrame, tipo_agregacao: str) -> float:
    if tipo_agregacao == "count":
        return float(len(df))
    elif tipo_agregacao == "sum":
        return float(df["valor"].sum())
    # ...

# ❌ Overengineering (evitado)
class AggregationStrategy(ABC):
    @abstractmethod
    def execute(self, df: pd.DataFrame) -> float:
        pass

class CountStrategy(AggregationStrategy):
    # ... múltiplas classes desnecessárias
```

---

### 2. YAGNI (You Aren't Gonna Need It)

**Decisão:** Implementar apenas o necessário agora, sem antecipar necessidades futuras.

**O que NÃO foi implementado (propositalmente):**
- ❌ Suporte a múltiplos usuários (apenas uso pessoal)
- ❌ Interface web (CLI é suficiente)
- ❌ Banco de dados (pandas em memória é suficiente)
- ❌ Cache de queries (não há evidência de necessidade)
- ❌ Sistema de plugins (não há requisito de extensibilidade)
- ❌ Suporte a múltiplos idiomas (apenas português)
- ❌ Geração de gráficos (não foi solicitado)
- ❌ Exportação de resultados (não há demanda)

**O que FOI implementado:**
- ✅ Carregamento de CSV/JSON (requisito claro)
- ✅ Interpretação via LLM (requisito claro)
- ✅ Análises determinísticas (requisito claro)
- ✅ Interface CLI (requisito claro)

---

### 3. DRY (Don't Repeat Yourself)

**Decisão:** Aplicar DRY apenas quando há duplicação real de conhecimento.

**Aplicações práticas:**
- ✅ Validação de dados centralizada em uma função
- ✅ Normalização de colunas em função específica
- ✅ Formatação de resposta em função reutilizável
- ✅ Prompt do LLM em função separada

**Duplicação aceita:**
- ✅ Validação de argumentos em cada função (contextos diferentes)
- ✅ Mensagens de erro específicas (cada erro tem contexto próprio)
- ✅ Imports em cada módulo (clareza sobre dependências)

**Exemplo de DRY aplicado corretamente:**
```python
# ✅ Mapeamento de colunas centralizado
mapeamento_colunas = {
    "Request Time": "data",
    "Date": "data",
    # ... outras variações
}

# Usado uma única vez, mas facilita manutenção
```

---

### 4. SOLID - Single Responsibility Principle

**Decisão:** Cada módulo tem uma responsabilidade única e bem definida.

**Módulos e suas responsabilidades:**

1. **`data_loader.py`**
   - Responsabilidade: Carregar e normalizar dados
   - Não faz: Interpretação, análise, interface

2. **`query_interpreter.py`**
   - Responsabilidade: Interpretar perguntas via LLM
   - Não faz: Análise de dados, carregamento, interface

3. **`analytics_engine.py`**
   - Responsabilidade: Executar análises sobre dados
   - Não faz: Interpretação, carregamento, interface

4. **`chat_interface.py`**
   - Responsabilidade: Interface CLI
   - Não faz: Análise, interpretação, carregamento

5. **`main.py`**
   - Responsabilidade: Orquestração e ponto de entrada
   - Não faz: Implementação de lógicas específicas

---

### 5. Outros Princípios SOLID

**Open/Closed (aplicado com moderação):**
- Módulos podem ser estendidos (novas agregações, novos formatos)
- Mas não há abstrações excessivas para permitir isso

**Liskov Substitution:**
- Não aplicável - não há herança no projeto

**Interface Segregation:**
- Funções com interfaces mínimas e específicas
- Parâmetros apenas quando necessários

**Dependency Inversion:**
- `main.py` depende de funções, não de implementações específicas
- Mas não há interfaces abstratas (YAGNI)

---

## 🏛️ Arquitetura

### Por que não usar Classes?

**Decisão:** Usar funções puras quando não há estado a gerenciar.

**Justificativa:**
- O bot não mantém estado entre requisições
- Cada pergunta é processada independentemente
- Classes adicionariam complexidade sem benefício real
- Funções puras são mais fáceis de testar e entender

**Quando classes seriam apropriadas:**
- Se houvesse cache de dados
- Se houvesse configuração complexa compartilhada
- Se houvesse múltiplas implementações de um mesmo conceito

---

### Por que pandas em vez de SQL?

**Decisão:** Usar pandas para análise em memória.

**Justificativa:**
- Uso pessoal com volume pequeno de dados (< 10.000 viagens tipicamente)
- Não há necessidade de persistência
- Pandas é mais simples que configurar um banco de dados
- Análises são rápidas o suficiente em memória

---

### Por que OpenAI em vez de local?

**Decisão:** Usar OpenAI para interpretação de perguntas.

**Justificativa:**
- Simplicidade: não precisa configurar modelo local
- Qualidade: GPT-3.5 é suficiente para interpretação de perguntas
- Custo: uso pessoal tem custo muito baixo
- Pode ser facilmente trocado por outro provider

**Como trocar para modelo local:**
```python
# Substituir em query_interpreter.py
from openai import OpenAI

# Por exemplo, usar Ollama:
import requests

def interpretar_pergunta(pergunta: str) -> Dict[str, Any]:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama2", "prompt": criar_prompt_interpretacao(pergunta)}
    )
    # ...
```

---

## 📦 Estrutura de Dados

### Por que JSON para comunicação com LLM?

**Decisão:** LLM retorna JSON estruturado, não texto livre.

**Justificativa:**
- Separa interpretação (LLM) de análise (pandas)
- Garante que análises sejam determinísticas
- Facilita validação e testes
- Evita ambiguidade

**Fluxo:**
```
Pergunta (texto) → LLM → Query (JSON) → pandas → Resultado (número) → Resposta (texto)
```

---

## 🧪 Testabilidade

**Decisões que facilitam testes:**

1. **Funções puras:**
   - Mesma entrada sempre produz mesma saída
   - Sem efeitos colaterais

2. **Separação de responsabilidades:**
   - Cada função pode ser testada isoladamente

3. **Injeção de dependências implícita:**
   - `processar_pergunta()` recebe DataFrame
   - Facilita testes com dados mockados

**Exemplo de teste (não implementado, mas possível):**
```python
def test_aplicar_agregacao_count():
    df = pd.DataFrame({
        "data": ["2024-01-01", "2024-01-02"],
        "valor": [10, 20]
    })
    resultado = aplicar_agregacao(df, "count")
    assert resultado == 2.0
```

---

## 🔒 Segurança e Privacidade

**Decisões de segurança:**

1. **Variáveis de ambiente:**
   - API keys em `.env`, nunca no código
   - `.env` no `.gitignore`

2. **Dados locais:**
   - Arquivos CSV/JSON no `.gitignore`
   - Nenhum dado é enviado para servidores (exceto perguntas ao LLM)

3. **Validação de entrada:**
   - Validação de formato de arquivos
   - Validação de queries do LLM
   - Tratamento de erros

---

## 📝 Qualidade de Código

### Nomenclatura

**Seguindo diretrizes Orla:**
- ✅ Verbos para funções: `carregar_dados`, `aplicar_filtros`, `executar_query`
- ✅ Substantivos para variáveis: `df_filtrado`, `resultado`, `resposta`
- ✅ Nomes descritivos: `interpretar_pergunta` em vez de `parse`
- ✅ Sem abreviações desnecessárias: `data_loader` em vez de `dl`

### Comentários

**Seguindo diretrizes Orla:**
- ✅ Docstrings explicam "o quê" a função faz
- ✅ Comentários inline explicam "por quê", não "o quê"
- ✅ Código auto-explicativo quando possível

**Exemplo:**
```python
# ✅ Bom - explica o "por quê"
# O Uber pode exportar dados em diferentes formatos
# Esta função garante padronização
def normalizar_dados(df: pd.DataFrame) -> pd.DataFrame:
    # ...

# ❌ Ruim - explica o "o quê" (óbvio)
# Esta função normaliza os dados
def normalizar_dados(df: pd.DataFrame) -> pd.DataFrame:
    # ...
```

---

## 🔄 Possíveis Evoluções Futuras

Quando houver **demanda real**, considere:

1. **Testes automatizados:**
   - Adicionar pytest
   - Testes para cada módulo

2. **Mais tipos de análise:**
   - Agrupamento por mês
   - Top N destinos mais frequentes
   - Análise de distância

3. **Suporte a outros providers:**
   - Anthropic, Cohere, Ollama local
   - Interface abstrata para LLM

4. **Histórico de conversas:**
   - Salvar perguntas e respostas
   - Apenas se houver necessidade real

5. **Interface web:**
   - Apenas se uso por não-técnicos for necessário

---

## ✅ Conclusão

Este projeto foi desenvolvido seguindo rigorosamente as **Diretrizes Orla Code Standards**:

- ✅ Simplicidade sobre complexidade (KISS)
- ✅ Código apenas para necessidades reais (YAGNI)
- ✅ Reuso consciente sem overengineering (DRY)
- ✅ Responsabilidade única (SOLID-S)
- ✅ Qualidade sobre velocidade
- ✅ Código legível e manutenível

O resultado é um código limpo, direto, fácil de entender e manter, sem abstrações desnecessárias.
